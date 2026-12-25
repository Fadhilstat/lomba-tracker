"""Weekly crawl. Reads the three listing sites and updates data/crawl.json.

No AI and no API key. A source that fails is skipped and its old contests stay.
Usage: python scripts/update.py
"""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

import rules

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data/crawl.json"
NOW = datetime.now(timezone(timedelta(hours=7)))  # Jakarta
WINDOW_DAYS = 75
PAUSE = 3
AGENT = "LombaTracker/1.0 (+https://github.com/%s)" % os.environ.get("GITHUB_REPOSITORY", "lomba-tracker")
GENERIC = ("instagram.com", "tiktok.com", "youtube.com", "drive.google.com")
OFFICIAL_FIRST = {"halokampus.net": 2, "kabarlomba.com": 3, "ajanglomba.com": 4}  # anything else is an official site: 1


def get(url):
    time.sleep(PAUSE)
    r = requests.get(url, headers={"User-Agent": AGENT}, timeout=(10, 30))
    r.raise_for_status()
    return r


def allowed(site, url):
    """Read robots.txt on every run, so a new ban is respected automatically."""
    r = requests.get(site + "/robots.txt", headers={"User-Agent": AGENT}, timeout=(10, 30))
    if r.status_code == 404:
        return True
    r.raise_for_status()
    robots = RobotFileParser()
    robots.parse(r.text.splitlines())
    return robots.can_fetch(AGENT, url)


def blog_posts(domain):
    since = (NOW - timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT00:00:00+07:00")
    start, posts = 1, []
    while True:
        url = (f"https://www.{domain}/feeds/posts/default?alt=json&max-results=150"
               f"&start-index={start}&published-min={quote(since)}")
        if start == 1 and not allowed(f"https://www.{domain}", url):
            raise PermissionError("robots.txt no longer allows the feed")
        feed = get(url).json()["feed"]
        entries = feed.get("entry", [])
        posts += [blog_post(domain, e) for e in entries]
        start += len(entries)
        if not entries or start > int(feed["openSearch$totalResults"]["$t"]):
            return posts


def blog_post(domain, e):
    html = e.get("content", e.get("summary", {})).get("$t", "")
    soup = BeautifulSoup(html, "html.parser")
    links = [a["href"].strip() for a in soup.find_all("a", href=True)]
    links = [h for h in links if h.startswith("http") and domain not in h and "blogger.googleusercontent.com" not in h]
    squash = lambda s: re.sub(r"\s+", " ", s).strip()
    return {
        "source": domain, "title": e["title"]["$t"].strip(), "published": e["published"]["$t"],
        "url": next((l["href"] for l in e["link"] if l.get("rel") == "alternate"), ""),
        "labels": [c["term"] for c in e.get("category", []) if c.get("term")],
        "ext_links": list(dict.fromkeys(links))[:15],
        "text": squash(soup.get_text("\n", strip=True)),
        "lines": [squash(ln) for ln in soup.get_text("\n").splitlines() if ln.strip()],
    }


def reject_reason(title, labels, text):
    """Return (categories, school_only, reason). reason is None when the contest fits the site."""
    if rules.is_non_contest_article(title, labels):
        return [], False, "non_contest_article"
    cats = rules.classify_categories(title, labels, text)
    if re.search(r"\besai\b|\bessay\b", title, re.I) and "essay" not in cats:
        cats.append("essay")
    student, school_only, why = rules.check_university_eligible(title, labels, text)
    if not cats:
        return cats, school_only, "out_of_category"
    return cats, school_only, None if student else why


def blog_records(posts):
    kept, school = [], []
    for p in posts:
        links = rules.clean_ext_links(p["ext_links"])
        cats, school_only, reason = reject_reason(p["title"], p["labels"], p["text"])
        if school_only:
            school.append({"source": p["source"], "cats": set(cats), "urls": shared_links(links),
                           "tokens": rules.distinctive_tokens(p["title"])})
        if reason:
            continue
        deadline, month, _, status, evidence = rules.extract_deadlines_v7(p["lines"], p["published"], p["source"])
        deadline, other = second_opinion(p, deadline, evidence)
        kept.append(new_record(p["source"], p["title"], p["url"], links, p["published"][:10], cats, deadline, evidence,
                               fee=rules.registration_fee(p["title"], p["lines"])))
        kept[-1]["other_deadline"] = other
    return [r for r in kept if not school_only_elsewhere(r, school)]


def second_opinion(post, deadline, evidence):
    """KabarLomba prints its own "Deadline:" line. If it disagrees, use the earlier date and keep the other."""
    m = re.search(rf"deadline\s*:\s*(\d{{1,2}}\s+(?:{rules.MONTH_PAT})\.?\s*(?:202\d)?)", " ".join(post["lines"][:10]), re.I)
    if post["source"] != "kabarlomba.com" or not deadline or not m:
        return deadline, None
    found = rules.parse_dates_from_text(m[1], int(post["published"][:4]), int(post["published"][5:7]))
    header = "%04d-%02d-%02d" % max(found) if found else deadline
    if header == deadline:
        return deadline, None
    if header > deadline or re.search("extend|perpanjang|last call", evidence or "", re.I):
        return deadline, header
    return header, deadline


def school_only_elsewhere(rec, school):
    """Another site says the same form is for high school only."""
    for s in school:
        same_form = [u for u in shared_links(rec["all_ext"]) & s["urls"] if "/" in u]
        if s["source"] != rec["source"] and same_form and set(rec["categories"]) & s["cats"]:
            if rules.distinctive_tokens(rec["title"]) & s["tokens"] or not re.search(r"\bmahasiswa\b", rec["title"], re.I):
                return True
    return False


def new_record(source, title, url, links, published, cats, deadline, evidence, organizer=None, fee=None):
    return {
        "source": source, "sources": [source], "title": rules.clean_dashes(title), "source_url": url,
        "registration_url": links[0] if links else None, "all_ext": links[:6], "published": published,
        "categories": cats, "registration_deadline": deadline, "submission_deadline": None,
        "calendar_month": deadline[:7] if deadline else None, "date_status": "listed" if deadline else "unknown",
        "verified_on_official_site": False, "deadline_evidence": evidence, "organizer": organizer, "fee": fee,
    }


def halokampus_records(known):
    site = "https://www.halokampus.net"
    if not allowed(site, site + "/lomba/x"):
        raise PermissionError("robots.txt no longer allows contest pages")
    urls = re.findall(r"<loc>\s*(https://www\.halokampus\.net/lomba/[^<\s]+)\s*</loc>", get(site + "/sitemap.xml").text)
    if not urls:
        raise ValueError("no contest pages in the sitemap")
    today = NOW.strftime("%Y-%m-%d")
    out = []
    for url in dict.fromkeys(urls):
        if (known.get(url) or "9999") < today:
            continue  # already stored and closed
        rec = halokampus_page(url, get(url).text)
        if rec:
            out.append(rec)
    return out


def halokampus_page(url, html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1").get_text(" ", strip=True)
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in soup.get_text("\n").splitlines() if ln.strip()]
    end = next((i for i, ln in enumerate(lines) if ln in ("Ada yang keliru?", "Peluang serupa")), len(lines))
    lines = lines[:end]
    text = ". ".join(lines)
    cats, _, reason = reject_reason(title, [], text)
    # The line above the title names the audience, for example "Tim 2 sampai 4 mahasiswa D3/D4/S1".
    above = " ".join(lines[max(0, lines.index(title) - 2):lines.index(title)]) if title in lines else ""
    if not cats or reason == "non_contest_article" or not re.search(r"mahasiswa|\bD[34]\b|\bS[12]\b|undergraduate", above, re.I):
        return None
    after = lambda label: lines[lines.index(label) + 1] if label in lines[:-1] else None
    deadline = None
    m = re.match(r"(\d{1,2}) (\w{3,9}) (20\d\d)$", after("Tenggat") or "")
    if m and m[2].lower() in rules.MONTHS:
        deadline = f"{m[3]}-{rules.MONTHS[m[2].lower()]:02d}-{int(m[1]):02d}"
    links = [a["href"] for a in soup.find_all("a", href=True) if a["href"].startswith("http") and "halokampus" not in a["href"]]
    return new_record("halokampus.net", title, url, list(dict.fromkeys(links)), NOW.strftime("%Y-%m-%d"), cats, deadline,
                      "Tenggat " + m[0] if deadline else None, after("Diselenggarakan oleh"), rules.registration_fee("", ["Biaya pendaftaran:", after("Biaya") or ""]))


def shared_links(links):
    return {rules.norm_url(u) for u in links or [] if u and not any(g in u.lower() for g in GENERIC)}


def months_apart(a, b):
    if not a["calendar_month"] or not b["calendar_month"]:
        return 0
    n = lambda r: int(r["calendar_month"][:4]) * 12 + int(r["calendar_month"][5:])
    return abs(n(a) - n(b))


def same_contest(rec, state):
    """Find the same contest. Next year's edition is a different contest, so months must be close."""
    tokens, links, cats = rules.distinctive_tokens(rec["title"]), shared_links(rec["all_ext"]), set(rec["categories"])
    for ex in state:
        if months_apart(rec, ex) > 3:
            continue
        if rec["source"] == ex["source"]:
            if SequenceMatcher(None, rec["title"].lower(), ex["title"].lower()).ratio() >= 0.92:
                return ex
        elif links & shared_links(ex["all_ext"]) and cats & set(ex["categories"]):
            return ex
    for ex in state:
        if rec["source"] == ex["source"] or not cats & set(ex["categories"]) or months_apart(rec, ex) > 1:
            continue
        other = rules.distinctive_tokens(ex["title"])
        common = tokens & other
        one_strong = len(common) == 1 and len(next(iter(common))) >= 5 and (len(tokens) <= 2 or len(other) <= 2)
        if len(common) >= 2 or (one_strong and len(common) / len(tokens | other) >= 0.45):
            return ex
    return None


def set_deadline(ex, rec):
    for k in ("registration_deadline", "calendar_month", "date_status", "deadline_evidence", "other_deadline"):
        ex[k] = rec.get(k)


def agreed_fee(a, b):
    """Two sites that contradict each other leave the label empty."""
    return a if a == b or not b else b if not a else None


def merge(state, new):
    rank = lambda r: OFFICIAL_FIRST.get(r["source"], 1)
    added = 0
    for rec in sorted(new, key=lambda r: (rank(r), r["date_status"] != "listed")):
        ex = next((e for e in state if e["source_url"] == rec["source_url"]), None)
        if ex:  # same page again: only its date and fee can have changed
            ex["fee"] = rec["fee"]
            later = (rec["registration_deadline"] or "") > (ex["registration_deadline"] or "")
            # Another site may already have reported an extension, so then the date only moves forward.
            if rec["registration_deadline"] and not ex["verified_on_official_site"] and (later or len(ex["sources"]) == 1):
                set_deadline(ex, rec)
            continue
        ex = same_contest(rec, state)
        if not ex:
            state.append(rec)
            added += 1
            continue
        if rec["source"] not in ex["sources"]:
            ex["sources"].append(rec["source"])
        ex["fee"] = agreed_fee(ex.get("fee"), rec["fee"])
        extended = re.search("extend|perpanjang", str(rec["deadline_evidence"]), re.I)
        later = (rec["registration_deadline"] or "") > (ex["registration_deadline"] or "")
        if not ex["registration_deadline"] and rec["registration_deadline"] or (later and extended and rank(ex) >= 3):
            set_deadline(ex, rec)
    return added


def without_contacts(state):
    """The repository is public, so organizers' WhatsApp numbers are never saved."""
    private = re.compile(r"wa\.me|wa\.link|whatsapp", re.I)
    for r in state:
        r["all_ext"] = [u for u in r["all_ext"] or [] if not private.search(u)]
        if private.search(r["registration_url"] or ""):
            r["registration_url"] = r["all_ext"][0] if r["all_ext"] else None
    return state


def main():
    data = json.loads(STATE.read_text("utf-8"))
    state = data["deduped_crawled"]
    known = {r["source_url"]: r["registration_deadline"] for r in state}
    jobs = {
        "kabarlomba.com": lambda: blog_posts("kabarlomba.com"),
        "ajanglomba.com": lambda: blog_posts("ajanglomba.com"),
        "halokampus.net": lambda: halokampus_records(known),
    }
    posts, records, failed = [], [], []
    for name, job in jobs.items():
        try:
            got = job()
        except Exception as e:  # one broken site must not stop the others
            failed.append(name)
            print(f"::warning::{name} skipped: {type(e).__name__}: {e}")
            continue
        if not got and name != "halokampus.net":  # an empty feed for 75 days means the site changed, not that nothing was posted
            failed.append(name)
            print(f"::warning::{name} returned no posts")
            continue
        print(f"{name}: read {len(got)}")
        (records if name == "halokampus.net" else posts).extend(got)
    if len(failed) == len(jobs):
        sys.exit("All sources failed. Nothing was changed.")
    added = merge(state, blog_records(posts) + records)
    without_contacts(state)
    data["updated"] = NOW.strftime("%Y-%m-%d")
    data["failed_sources"] = failed
    STATE.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", "utf-8")
    if os.environ.get("GITHUB_OUTPUT"):  # read by the alert job in .github/workflows/lomba.yml
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"skipped={' '.join(failed)}\n")
    print(f"{added} new contests, {len(state)} in total")


if __name__ == "__main__":
    main()
