"""Build one page per contest, its calendar file and the sitemap. Runs after normalize.py; the result is not committed.

Usage: python scripts/pages.py            (local preview)
       python scripts/pages.py --publish  (also stamps style and script addresses, so browsers never mix old and new files)
"""
import base64
import hashlib
import json
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from string import Template

from normalize import tanggal

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
URL = "https://lomba.fadhilrusydi.com"
TODAY = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")  # Jakarta
MONTH = lambda m: tanggal(m + "-01").split(" ", 1)[1]


def group(r, today=TODAY):
    if r["status"] == "perkiraan":
        return "akan-datang"
    if r["tenggat"] < today:
        return "selesai"
    return "akan-datang" if r["mulai"] and r["mulai"] > today else "berlangsung"


def t(text, tag="span"):
    """Indonesian text that the page can switch to English."""
    return f"<{tag} data-t>{escape(text)}</{tag}>"


def on(template, day, tag="span"):
    """A sentence with a date. The page rewrites it in the visitor's language."""
    return f'<{tag} data-f="{escape(template)}" data-v="{day}">{escape(template.replace("{0}", tanggal(day)))}</{tag}>'


def link_label(r, g):
    if not r["link"]:
        return "Lihat info"
    return {"panduan": "Buka panduan", "sosial": "Buka akun panitia"}.get(r["jenis_link"]) or ("Buka situs" if g == "selesai" or r["status"] == "perkiraan" else "Daftar")


def calendar(r, stamp):
    """An all-day event on the last day, with reminders at 09.00 three days and one day before."""
    day = date.fromisoformat(r["tenggat"])
    text = lambda s: re.sub(r"([\\;,])", r"\\\1", s).replace("\n", "\\n")
    page = f"{URL}/lomba/{r['id']}/"
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Lomba Tracker//ID", "METHOD:PUBLISH", "BEGIN:VEVENT", f"UID:{r['id']}@lomba.fadhilrusydi.com",
             f"DTSTAMP:{stamp.replace('-', '')}T000000Z", f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
             "SUMMARY:" + text("Pendaftaran ditutup: " + r["judul"]), "DESCRIPTION:" + text(f"{r['link'] or r['sumber']}\n{page}"), f"URL:{page}", "TRANSP:TRANSPARENT"]
    for before in ("-P2DT15H", "-PT15H"):
        lines += ["BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + text(r["judul"]), "TRIGGER:" + before, "END:VALARM"]
    return "".join(fold(x) for x in [*lines, "END:VEVENT", "END:VCALENDAR"])


def fold(line):
    """Calendar files allow 75 bytes per line; longer lines continue after a space."""
    out, part = [], ""
    for ch in line:
        if len((part + ch).encode()) > (75 if not out else 74):
            out.append(part)
            part = ""
        part += ch
    return "\r\n ".join([*out, part]) + "\r\n"


def alike(r, rows, limit=4):
    pool = [x for x in rows if x["id"] != r["id"] and group(x) == "berlangsung" and set(x["kategori"]) & set(r["kategori"])]
    return sorted(pool, key=lambda x: (-len(set(x["kategori"]) & set(r["kategori"])), x["tenggat"]))[:limit]


def page(r, rows, template, parts):
    g, guess = group(r), r["status"] == "perkiraan"
    cats = ", ".join(t(c) for c in r["kategori"])
    fee = {"gratis": "Gratis", "berbayar": "Berbayar"}.get(r["biaya"], "Belum diketahui, cek situs panitia")
    facts = [("Kategori", cats), ("Penyelenggara", escape(r["penyelenggara"] or "")), ("Dibuka", on("{0}", r["mulai"]) if r["mulai"] else ""),
             ("Biaya", "" if guess or g == "selesai" and not r["biaya"] else t(fee)), ("Sumber", f'<a href="{escape(r["sumber"])}" target="_blank" rel="noopener">{escape(r["nama_sumber"])}</a>')]
    origin = ("Belum ada jadwal resmi untuk edisi berikutnya." if guess else "Tenggat sudah dicek di situs resmi panitia." if r["resmi"] else
              "Tenggat ini belum dicocokkan dengan situs resmi panitia.")
    notes = [t(origin, "p")]
    if r["catatan"]:
        notes.insert(0, f'<p data-id="{escape(r["catatan"])}" data-en="{escape(r["catatan_en"])}">{escape(r["catatan"])}</p>')
    if r["bukti"]:
        notes.append(f'<p>{t("Tertulis di sumber" if not guess else "Edisi terakhir")}: <q>{escape(r["bukti"])}</q></p>')
    closes = "Perkiraan bulan pendaftaran" if guess else ""
    title = escape(r["judul"])
    description = (f"Perkiraan pendaftaran {MONTH(r['bulan'])}." if guess else f"Pendaftaran {'sudah ' if g == 'selesai' else ''}ditutup {tanggal(r['tenggat'])}.") + \
        f" Kategori {', '.join(r['kategori'])}." + (f" Penyelenggara {r['penyelenggara']}." if r["penyelenggara"] else "")
    near = alike(r, rows)
    similar = "" if not near else f'<section class="mirip" id="mirip"><h2 data-t>Lomba lain yang masih buka</h2><ul>' + "".join(
        f'<li data-tutup="{x["tenggat"]}"><a href="/lomba/{x["id"]}/"><b>{escape(x["judul"])}</b>{on("Ditutup {0}", x["tenggat"])}</a></li>' for x in near) + "</ul></section>"
    label = link_label(r, g)
    return Template(template).substitute(
        title=title, description=escape(description), site=URL, url=f"{URL}/lomba/{r['id']}/", group=g, **parts,
        robots="" if g != "selesai" and not guess else '\n<meta name="robots" content="noindex,follow">',
        action=f'<a class="btn" href="{escape(r["link"] or r["sumber"])}" target="_blank" rel="noopener" data-t>{label}</a><button type="button" class="go" id="salin" data-t>Salin tautan</button>',
        facts="".join(f"<div>{t(k, 'dt')}<dd>{v}</dd></div>" for k, v in facts if v), notes="".join(notes), similar=similar,
        status=escape(MONTH(r["bulan"])) if guess else tanggal(r["tenggat"]), dates=t(closes) if guess else t("Batas akhir pendaftaran"),
        record=json.dumps({k: r[k] for k in ("id", "judul", "bulan", "mulai", "tenggat", "status", "link", "sumber")}, ensure_ascii=False).replace("<", "\\u003c"))


def guard(html):
    """Tell the browser to run only our own scripts. GitHub Pages cannot send headers, so the rule sits in the page."""
    inline = re.findall(r"<script>(.*?)</script>", html, re.S)
    allowed = " ".join(sorted({f"'sha256-{base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()}'" for s in inline}))
    rule = (f"default-src 'none'; script-src 'self' {allowed}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'")
    return html.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{rule}">', 1)


def stamp_assets():
    """gaya/dasar.css becomes gaya/dasar.css?v=1a2b3c4d."""
    marks = {p.relative_to(SITE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()[:8] for d in ("gaya", "js") for p in (SITE / d).iterdir()}
    for f in [SITE / "index.html", SITE / "404.html", *(SITE / "lomba").glob("*/index.html")]:
        f.write_text(guard(re.sub(r'((?:href|src)="/?)((?:gaya|js)/[\w.]+)"', lambda m: f'{m[1]}{m[2]}?v={marks[m[2]]}"', f.read_text("utf-8"))), "utf-8")


def load():
    """The published contests, the page template, and the menu pieces shared with the home page."""
    data = json.loads((SITE / "data/lomba.json").read_text("utf-8"))
    home, template = (SITE / "index.html").read_text("utf-8"), (ROOT / "scripts/lomba.html").read_text("utf-8")
    parts = {"logo": re.search(r'<svg class="logo".*?</svg>', home)[0], "tools": re.search(r'<div class="alat">.*?</div>', home)[0], "icon": re.search(r'<link rel="icon"[^>]*>', home)[0]}
    return data, [r for r in data["lomba"] if r["bulan"]], template, parts


def main():
    data, rows, template, parts = load()
    out = SITE / "lomba"
    shutil.rmtree(out, ignore_errors=True)
    listed = []
    for r in rows:
        folder = out / r["id"]
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(page(r, rows, template, parts), "utf-8")
        if r["tenggat"] and r["tenggat"] >= TODAY:
            (folder / "tenggat.ics").write_bytes(calendar(r, data["diperbarui"]).encode())
            listed.append(r["id"])
    urls = "".join(f"<url><loc>{u}</loc><lastmod>{data['diperbarui']}</lastmod></url>\n" for u in [URL + "/", *(f"{URL}/lomba/{i}/" for i in listed)])
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', "utf-8")
    if "--publish" in sys.argv:
        stamp_assets()
    print(f"{len(rows)} contest pages, {len(listed)} calendar files and sitemap entries")


if __name__ == "__main__":
    main()
