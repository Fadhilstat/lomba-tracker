"""Turn the crawler output into the file the website reads.

Input : data/crawl.json, data/manual.json, data/organizers.json, data/estimates.json, data/overrides.json
Output: site/data/lomba.json (one record per line)
Standard library only.
"""
import json
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

import rules

ROOT = Path(__file__).resolve().parent.parent
LABEL = {
    "data science": "Data science", "statistics": "Statistika", "data analysis": "Analisis data",
    "infographic": "Infografis", "poster": "Poster", "science paper": "Karya tulis ilmiah",
    "essay": "Esai", "business plan": "Business plan", "business case": "Business case",
    "hackathon": "Hackathon", "science olympiad": "Olimpiade sains",
}
ORDER = list(LABEL)
# Body text mentions these words too often, so the title has to prove them.
TITLE_PROOF = {
    "data science": r"data science|data mining|datathon|data slayer|lomba data|data analysis",
    "data analysis": r"data analysis|analisis data|lomba data|data slayer",
    "statistics": r"statisti",
}
INSTITUTION_AGE = re.compile(r"\b(dies natalis|harlah|hari lahir|milad|hut|ulang tahun|anniversary)\b", re.I)
NEVER_LINK = re.compile(
    r"twib|twb\.nz|sightengine|wa\.me|whatsapp|t\.me/|youtu|kabarlomba|kabarkomba|ajanglomba|halokampus|amazonaws", re.I)
SOCIAL = re.compile(r"instagram\.com|tiktok\.com|facebook\.com", re.I)
GUIDE = re.compile(r"drive\.google\.com|docs\.google\.com/document|canva|panduan|guide|booklet|juknis|juklak|\.pdf", re.I)
WRONG_STEP = re.compile(r"pengumpulan|unggah|submission|submit|kumpul|logo|sma\b|smp\b|surat|template|format|grup|group", re.I)
SIGNUP = re.compile(r"forms\.gle|docs\.google\.com/forms|daftar|regis|regform|formulir", re.I)
NAMES = {"kabarlomba.com": "KabarLomba", "ajanglomba.com": "Ajang Lomba", "halokampus.net": "HaloKampus"}


def plain(text):
    """House rule: no em or en dashes anywhere on the site."""
    text = re.sub(r"\s*[\u2012\u2013\u2014]\s*", " - ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def short_title(title):
    """Drop the listing site's sales text and keep the contest name."""
    t = plain(title)
    t = re.sub(r"^\[[^\]]*\]\s*|\s*\[[^\]]*\]$", "", t)
    t = re.split(r"[,:]\s*(?:total\s+|gratis\W+)?(?:hadiah|htm|biaya|pendaftaran abstrak|abstrak gratis|peluang|tingkat nasional|medali)\b",
                 t, flags=re.I)[0]
    t = re.sub(r"\s*(?:-\s*)?total hadiah.*$|\s*(?:-|dengan|dan|perebutkan)?\s*\bhadiah\b.*$|\s+berhadiah\b.*$", "", t, flags=re.I)
    t = re.sub(r"\s+(?:terbuka|pendaftaran|resmi dibuka)$|\s+dibuka(?=,)|,?\s*deadline\b.*$|:\s*(?:terbuka|tersedia)\b.*$", "", t, flags=re.I)
    t = re.sub(r"\s+gratis!?(?=\s|$|:|,)|,\s*gratis\b", "", t, flags=re.I)
    t = re.sub(r",?\s+(?:untuk|bagi)\s+(?:siswa|pelajar|mahasiswa|umum|sma)\b.*$", "", t, flags=re.I)
    return t.strip(" ,:-") or plain(title)


def link_score(url):
    if not url or NEVER_LINK.search(url) or "." not in urlparse(url).netloc:
        return -9
    if SOCIAL.search(url):
        return 1
    if WRONG_STEP.search(url):
        return 0
    if GUIDE.search(url):
        return 2
    return 5 if SIGNUP.search(url) else 4


def best_link(urls):
    urls = [u for u in urls if u]
    if not urls:
        return None, None
    # max() keeps the first of equals, and the crawler lists its own best guess first.
    url = max(urls, key=link_score)
    score = link_score(url)
    if score < 1:
        return None, None
    kind = {1: "sosial", 2: "panduan"}.get(score, "daftar")
    return url, kind


def categories(raw, title):
    cats = set(raw)
    for cat, proof in TITLE_PROOF.items():
        if cat in cats and not re.search(proof, title, re.I):
            cats.discard(cat)
    if "poster" in cats and re.search("infografis|infographic", title, re.I) and not re.search("poster", title, re.I):
        cats.discard("poster")
    if re.search(r"\besai\b|\bessay\b", title, re.I):
        cats.add("essay")
        if not re.search(r"ilmiah|lkti|\bkti\b|karya tulis|paper|artikel|scientific", title, re.I):
            cats.discard("science paper")
    if re.search(r"onmipa|olimpiade", title, re.I):
        cats.add("science olympiad")
        cats.discard("science paper")
    return [c for c in ORDER if c in (cats or raw)]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", plain(text).lower()).strip("-")[:70].strip("-")


def tanggal(iso, english=False):
    months = ("January February March April May June July August September October November December" if english else
              "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember").split()
    return f"{int(iso[8:])} {months[int(iso[5:7]) - 1]} {iso[:4]}"


MONTHS = {m: i % 12 + 1 for i, m in enumerate(
    "jan feb mar apr mei jun jul agu sep okt nov des jan feb mar apr may jun jul aug sep oct nov dec".split())}
RANGE = re.compile(r"(\d{1,2})(?:\s+([a-z]{3,9}))?(?:\s+(20\d\d))?\s*(?:-|hingga|sampai(?: dengan)?)\s*(\d{1,2})\s+([a-z]{3,9})\b", re.I)


def opening(evidence, deadline):
    """First day of the registration wave that ends on the deadline, when the source writes it as a range.

    Waves that follow each other without a real gap count as one, so a contest that is open now is not shown as upcoming."""
    if not deadline:
        return None
    waves = [(int(d), MONTHS.get((m or m2)[:3].lower()), y, int(d2), MONTHS.get(m2[:3].lower()))
             for d, m, y, d2, m2 in RANGE.findall(plain(evidence))]
    end, first = date.fromisoformat(deadline), None
    for d, start, y, d2, last in reversed(waves):
        gap = 2 if first else 0  # the first match must end exactly on the deadline
        until = next((x for x in (end - timedelta(days=n) for n in range(gap + 1)) if (x.month, x.day) == (last, d2)), None)
        if not until or not start:
            continue
        try:
            begin = date(int(y) if y else until.year - (start > last), start, d)
        except ValueError:
            continue
        if begin <= until:
            first = end = begin
    return first.isoformat() if first else None


def record(title, cats, month, deadline, status, evidence, urls, source, official, note=None, check=False, organizer=None, note_en=None, fee=None):
    url, kind = best_link(urls)
    host = urlparse(source).netloc.replace("www.", "")
    return {
        "id": slug(f"{title} {month or 'cek'}"), "judul": title, "penyelenggara": organizer, "kategori": [LABEL[c] for c in cats],
        "bulan": month, "mulai": opening(evidence, deadline), "tenggat": deadline, "status": status, "bukti": plain(evidence).lstrip("•*|- ")[:160] or None,
        "link": url, "jenis_link": kind, "sumber": source, "nama_sumber": NAMES.get(host, host),
        "resmi": bool(official), "cek": check, "biaya": fee, "catatan": note, "catatan_en": note_en,
    }


def replaced(estimate, listed, common_words):
    """The new edition is announced: a dated contest near that month shares a rare word with the estimate."""
    month = lambda m: int(m[:4]) * 12 + int(m[5:])
    rare = {t for t in rules.distinctive_tokens(estimate["judul"]) if len(t) >= 4 and common_words[t] <= 4}
    return any(r["bulan"] and abs(month(r["bulan"]) - month(estimate["bulan"])) <= 4
               and rare & rules.distinctive_tokens(r["judul"]) and set(r["kategori"]) & set(estimate["kategori"])
               for r in listed)


def next_edition(estimate, listed, common_words, this_month):
    """An estimate whose month has passed moves to the same month next year. After two years without an announced edition it is dropped."""
    r, missed = estimate, 0
    while True:
        announced = replaced(r, listed, common_words)
        if r["bulan"] >= this_month:
            return None if announced else r
        missed = 0 if announced else missed + 1
        if missed == 2:
            return None
        month = f"{int(r['bulan'][:4]) + 1}{r['bulan'][4:]}"
        r = {**r, "bulan": month, "id": slug(f"{r['judul']} {month}")}


def by_hand(entries, listed):
    """Contests the owner adds in data/manual.json. Skipped once the weekly crawl finds the same contest."""
    keys = {v.lower(): k for k, v in LABEL.items()}
    known = {r["link"] for r in listed if r["link"]} | {(plain(r["judul"]).lower(), r["tenggat"]) for r in listed}
    out = []
    for n, e in enumerate(entries, 1):
        name = e.get("judul") or f"entry {n}"
        missing = [k for k in ("judul", "tenggat", "kategori", "link") if not e.get(k)]
        if missing:
            sys.exit(f"data/manual.json, {name}: fill in {', '.join(missing)}")
        try:
            date.fromisoformat(e["tenggat"])
        except ValueError:
            sys.exit(f"data/manual.json, {name}: write tenggat as 2027-01-31, not {e['tenggat']}")
        wrong = [c for c in e["kategori"] if c.lower() not in keys]
        if wrong:
            sys.exit(f"data/manual.json, {name}: unknown kategori {wrong}. Use {', '.join(LABEL.values())}")
        if e.get("biaya") not in (None, "gratis", "berbayar"):
            sys.exit(f"data/manual.json, {name}: biaya is gratis or berbayar, not {e['biaya']}")
        if e["link"] in known or (plain(e["judul"]).lower(), e["tenggat"]) in known:
            continue
        cats = [c for c in ORDER if c in {keys[x.lower()] for x in e["kategori"]}]
        r = record(plain(e["judul"]), cats, e["tenggat"][:7], e["tenggat"], "tercatat", e.get("bukti") or "", [e["link"]],
                   e.get("sumber") or e["link"], e.get("resmi", False), e.get("catatan"), organizer=e.get("penyelenggara"), note_en=e.get("catatan_en"), fee=e.get("biaya"))
        out.append({**r, "manual": True})
    return out


def build(crawl, organizers, estimates, overrides, manual=()):
    out = []
    drop = overrides["drop"]
    fix = overrides["fix"]
    for x in crawl["deduped_crawled"]:
        src = x["source_url"]
        if src in drop:
            continue
        f = fix.get(src, {})
        title = f.get("title") or short_title(x["title"])
        deadline = f.get("deadline", x["registration_deadline"])
        cats = f.get("categories") or categories(x["categories"], x["title"])
        other = None if "deadline" in f else x.get("other_deadline")
        note = f.get("note") or (f"Sumber memuat dua tenggat, yaitu {tanggal(deadline)} dan {tanggal(other)}. Cek situs panitia." if other else None)
        note_en = f.get("note_en") or (f"The source gives two deadlines, {tanggal(deadline, True)} and {tanggal(other, True)}. Check the organizer's site." if other else None)
        if not cats:
            continue
        urls = [f["link"]] if f.get("link") else [x["registration_url"], *(x["all_ext"] or [])]
        out.append(record(title, cats, deadline[:7] if deadline else None, deadline, "tercatat" if deadline else "cek",
                          f.get("evidence", x["deadline_evidence"]), urls, src, x["verified_on_official_site"],
                          note, f.get("check", False) or bool(other) or not deadline, f.get("organizer") or x.get("organizer"), note_en, f.get("fee", x.get("fee"))))
    out += by_hand(manual, out)
    listed = list(out)
    words = Counter(t for r in listed for t in rules.distinctive_tokens(r["judul"]))
    for o in organizers["organizers"]:
        month = o.get("estimated_next_month")
        if month and month > overrides["last_month"]:
            continue
        f = fix.get(o["id"], {})
        contest_period = o.get("period_type") == "contest period"
        note = "Masa lomba, bukan masa pendaftaran." if contest_period else None
        note_en = "This is the contest period, not the registration period." if contest_period else None
        out.append(record(f.get("title") or plain(o["name"]), f.get("categories") or [c for c in ORDER if c in o["categories"]],
                          month, None, "perkiraan" if month else "cek", o.get("source_edition"), [f.get("link", o.get("official_url"))],
                          o.get("evidence_url") or o["official_url"], False, f.get("note") or note, not month,
                          f.get("organizer") or plain(o.get("organizer")), f.get("note_en") or note_en))
    for e in estimates["archive_estimates"]:
        if e["source_url"] in overrides["drop_estimates"] or INSTITUTION_AGE.search(e["title"]):
            continue
        title = re.sub(r"\s*\b20\d\d(?:-20\d\d)?\b", "", short_title(e["title"])).strip()
        out.append(record(title, categories(e["categories"], e["title"]), e["calendar_month"], None, "perkiraan",
                          re.sub(r"^based on last edition \((.*)\)$", r"\1", e["deadline_evidence"]), [],
                          e["source_url"], False))
    guesses = [next_edition(r, listed, words, crawl["updated"][:7]) if r["bulan"] else r for r in out[len(listed):]]
    out = listed + [r for r in guesses if r]
    seen = {}
    for r in out:
        n = seen[r["id"]] = seen.get(r["id"], 0) + 1
        if n > 1:
            r["id"] += f"-{n}"
    return sorted(out, key=lambda r: (r["bulan"] or "9999", r["tenggat"] or "9999", r["judul"]))


def check(rows):
    """Refuse to publish a broken file. The old website then stays online."""
    errors = []
    for r in rows:
        w = r["id"]
        if r["status"] == "tercatat" and (not r["tenggat"] or r["bulan"] != r["tenggat"][:7] or not (r["bukti"] or r.get("manual"))):
            errors.append(f"{w}: listed contest needs a deadline, matching month and evidence")
        if r["status"] == "perkiraan" and (r["tenggat"] or not r["bulan"]):
            errors.append(f"{w}: estimate must have a month and no exact day")
        if r["status"] == "cek" and (r["tenggat"] or r["bulan"]):
            errors.append(f"{w}: unknown date must stay empty")
        if bool(r["catatan"]) != bool(r["catatan_en"]):
            errors.append(f"{w}: a note needs both Indonesian and English text")
        if r["biaya"] not in (None, "gratis", "berbayar"):
            errors.append(f"{w}: fee is gratis, berbayar or empty")
        if r["mulai"] and r["mulai"] > (r["tenggat"] or ""):
            errors.append(f"{w}: opens after it closes")
        if not r["kategori"] or not r["sumber"].startswith("http"):
            errors.append(f"{w}: category or source missing")
        if re.search("[\u2013\u2014]", json.dumps(r, ensure_ascii=False)):
            errors.append(f"{w}: long dash found")
        if r["link"] and link_score(r["link"]) < 1:
            errors.append(f"{w}: bad link {r['link']}")
    if len({r["id"] for r in rows}) != len(rows):
        errors.append("duplicate id")
    return errors


def main():
    load = lambda n: json.loads((ROOT / "data" / n).read_text("utf-8"))
    crawl = load("crawl.json")
    rows = build(crawl, load("organizers.json"), load("estimates.json"), load("overrides.json"), load("manual.json"))
    errors = check(rows)
    target = ROOT / "site/data/lomba.json"
    if target.exists():
        old = len(json.loads(target.read_text("utf-8"))["lomba"])
        if len(rows) < old * 0.8:
            errors.append(f"only {len(rows)} contests, was {old}: a source probably failed")
    if errors:
        sys.exit("NOT PUBLISHED\n" + "\n".join(errors))
    lines = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows)
    target.write_text('{"diperbarui":"%s","lomba":[\n%s\n]}\n' % (crawl["updated"], lines), "utf-8")
    print(f"{len(rows)} contests written")


if __name__ == "__main__":
    main()
