"""Run with: python -m unittest discover tests"""
import copy
import html
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import normalize as n  # noqa: E402
import pages  # noqa: E402
import rules  # noqa: E402
import update as u  # noqa: E402

LOAD = lambda f: json.loads((ROOT / "data" / f).read_text("utf-8"))


def deadline(lines, published="2026-10-20T00:00:00+07:00", source="ajanglomba.com"):
    return rules.extract_deadlines_v7(lines, published, source)[0]


def contest(title, month_day, url, links, source="ajanglomba.com", cats=("poster",), evidence=""):
    return u.new_record(source, title, url, links, "2026-12-01", list(cats), month_day, evidence)


class Deadlines(unittest.TestCase):
    """Mistakes found while auditing the data."""

    def test_last_wave_wins(self):
        self.assertEqual(deadline(["Timeline", "Pendaftaran Gelombang 1: 9 - 23 Desember 2026", "Pendaftaran Gelombang 2: 24 Desember 2026 - 7 Januari 2027"]), "2027-01-07")

    def test_work_submission_is_not_registration(self):
        self.assertEqual(deadline(["Timeline", "Pendaftaran Batch 2: 28 Desember 2026 - 31 Januari 2027", "Pengumpulan Karya Batch 2: 15 Januari - 14 Februari 2027"]), "2027-01-31")

    def test_reregistration_is_ignored(self):
        self.assertEqual(deadline(["Timeline", "Pendaftaran: 1 - 15 Oktober 2026", "Pendaftaran Ulang Finalis: 20 Oktober 2026"]), "2026-10-15")

    def test_wrong_year_is_not_guessed(self):
        self.assertIsNone(deadline(["Timeline", "Pendaftaran: 17 Juni - 30 Agustus 2024"], "2026-07-01T00:00:00+07:00"))

    def test_no_date(self):
        self.assertIsNone(deadline(["Lomba poster untuk mahasiswa", "Jadwal ada di poster"]))


    def test_earlier_date_wins_when_the_source_disagrees_with_itself(self):
        post = {"source": "kabarlomba.com", "published": "2026-12-20T00:00:00+07:00", "lines": ["Deadline: 13 Januari 2027"]}
        self.assertEqual(u.second_opinion(post, "2027-02-25", "Batch 3 (18 - 25 Feb 2027)"), ("2027-01-13", "2027-02-25"))
        self.assertEqual(u.second_opinion(post, "2027-01-20", "Diperpanjang sampai 20 Januari"), ("2027-01-20", "2027-01-13"))
        self.assertEqual(u.second_opinion(post, "2027-01-13", ""), ("2027-01-13", None))


class Fees(unittest.TestCase):
    """Wording copied from real announcements."""
    def test_free(self):
        for lines in (["Pendaftaran tidak dipungut biaya (GRATIS)."], ["Biaya Pendaftaran", "Gratis."], ["dapat mengikuti kompetisi ini tanpa membayar biaya registrasi."],
                      ["Lomba gratis, tanpa biaya apa pun", "Juara 1: Uang pembinaan Rp2.500.000", "bermeterai Rp10.000"]):
            self.assertEqual(rules.registration_fee("Lomba", lines), "gratis", lines)

    def test_paid(self):
        for lines in (["Biaya Pendaftaran", "Gelombang 2: Rp 85.000"], ["Lakukan pembayaran biaya pendaftaran sesuai gelombang"], ["Kompetisi ini bersifat", "berbayar"],
                      ["Bayar biaya registrasi melalui QRIS", "mendapatkan fasilitas tanpa biaya tambahan"]):
            self.assertEqual(rules.registration_fee("Lomba", lines), "berbayar", lines)

    def test_unclear_stays_empty(self):
        for lines in (["Hadiah Juara 1: Rp1.000.000"], ["Pengiriman abstrak tidak dipungut biaya atau GRATIS.", "yang lolos wajib membayar uang partisipasi sebesar Rp150.000"],
                      ["Lomba Poster: Gratis.", "Biaya Pendaftaran Lomba KTI: Rp20.000"], ["Biaya pendaftaran:", "Tidak disebut"]):
            self.assertIsNone(rules.registration_fee("Lomba", lines), lines)

    def test_sites_that_disagree_leave_it_empty(self):
        self.assertEqual([u.agreed_fee(*x) for x in (("gratis", "gratis"), (None, "gratis"), ("gratis", None), ("gratis", "berbayar"))], ["gratis"] * 3 + [None])


class Levels(unittest.TestCase):
    def test_high_school_only_is_rejected(self):
        self.assertIsNotNone(u.reject_reason("Lomba Poster Tingkat SMA 2026", ["SMA"], "Khusus siswa SMA sederajat.")[2])

    def test_university_is_kept(self):
        self.assertIsNone(u.reject_reason("Lomba Poster Nasional 2026", ["Lomba Mahasiswa"], "Terbuka untuk mahasiswa aktif D3, D4, S1.")[2])

    def test_student_essay_is_kept(self):
        self.assertIn("essay", u.reject_reason("Lomba Esai Nasional 2026", [], "Terbuka untuk mahasiswa aktif.")[0])


class Merging(unittest.TestCase):
    def test_same_form_on_two_sites_is_one_contest(self):
        state = [contest("Lomba Infografis INVISCO 2026", "2027-01-07", "https://a/1", ["https://forms.gle/x1"])]
        new = contest("Infografis INVISCO BEM FISIP", "2027-01-07", "https://b/1", ["https://forms.gle/x1"], "kabarlomba.com")
        self.assertEqual((u.merge(state, [new]), len(state)), (0, 1))

    def test_next_year_is_a_new_contest(self):
        state = [contest("Lomba Poster ADAF 2026", "2026-05-25", "https://a/1", ["https://linktr.ee/adaf"])]
        self.assertEqual(u.merge(state, [contest("Lomba Poster ADAF 2027", "2027-05-25", "https://a/2", ["https://linktr.ee/adaf"])]), 1)

    def test_extension_moves_the_deadline(self):
        state = [contest("Lomba Poster X", "2026-12-20", "https://a/1", [])]
        u.merge(state, [contest("Lomba Poster X", "2027-01-05", "https://a/1", [])])
        self.assertEqual((state[0]["registration_deadline"], state[0]["calendar_month"]), ("2027-01-05", "2027-01"))

    def test_extension_from_another_site_is_not_undone(self):
        state = [contest("Lomba PHC", "2026-10-10", "https://a/1", [])]
        state[0]["sources"].append("kabarlomba.com")
        u.merge(state, [contest("Lomba PHC", "2026-10-04", "https://a/1", [])])
        self.assertEqual(state[0]["registration_deadline"], "2026-10-10")

    def test_official_date_is_not_overwritten(self):
        state = [contest("ANAVA DataVers", "2026-12-31", "https://a/1", [])]
        state[0]["verified_on_official_site"] = True
        u.merge(state, [contest("ANAVA DataVers", "2026-12-20", "https://a/1", [])])
        self.assertEqual(state[0]["registration_deadline"], "2026-12-31")


class HaloKampus(unittest.TestCase):
    PAGE = """<title>x</title><main><p>Tim 2 sampai 4 siswa SMA/SMK atau mahasiswa D3/D4/S1</p><h1>Tech League 2026/27</h1>
      <span>Diselenggarakan oleh</span><b>GDGoC IPB</b><a href="https://league.gdgocipb.com/">Daftar</a>
      <dt>Tenggat</dt><dd><span>4 Jan 2027</span><span>, </span><span>23.59</span></dd>
      <p>Tiga kategori: Software Development dan Business Plan.</p><h2>Peluang serupa</h2><p>Hackathon lain 9 Des 2026</p></main>"""

    def test_page(self):
        r = u.halokampus_page("https://www.halokampus.net/lomba/tech-league", self.PAGE)
        self.assertEqual((r["registration_deadline"], r["organizer"], r["registration_url"], r["categories"]),
                         ("2027-01-04", "GDGoC IPB", "https://league.gdgocipb.com/", ["business plan"]))


    def test_high_school_page_is_rejected(self):
        page = self.PAGE.replace("siswa SMA/SMK atau mahasiswa D3/D4/S1", "siswa SMA").replace("Tiga kategori", "Bukan untuk mahasiswa. Tiga kategori")
        self.assertIsNone(u.halokampus_page("https://www.halokampus.net/lomba/x", page))


class Cleaning(unittest.TestCase):
    def test_titles(self):
        for raw, want in {
            "[Gratis] Lomba Poster Nasional 2026": "Lomba Poster Nasional 2026",
            "LKTIN VIII 2026 Universitas Riau, Hadiah Uang Pembinaan": "LKTIN VIII 2026 Universitas Riau",
            "Lomba Infografis SCOFEST 2026 Gratis untuk Mahasiswa D3/D4/S1, Hadiah Uang Tunai": "Lomba Infografis SCOFEST 2026",
        }.items():
            self.assertEqual(n.short_title(raw), want)

    def test_signup_form_beats_twibbon_and_guidebook(self):
        links = ["https://bit.ly/TwibbonX", "https://drive.google.com/file/d/1", "https://forms.gle/abc"]
        self.assertEqual(n.best_link(links), ("https://forms.gle/abc", "daftar"))
        self.assertEqual(n.best_link(["https://www.twibbonize.com/x"]), (None, None))

    def test_data_category_needs_proof_in_title(self):
        self.assertEqual(n.categories(["data science"], "Lomba Esai dengan subtema Deep Learning"), ["essay"])


class Opening(unittest.TestCase):
    def test_opening_day_of_a_later_wave(self):
        self.assertEqual(n.opening("Pendaftaran Gelombang 2: 6 Januari - 22 Januari 2027", "2027-01-22"), "2027-01-06")
        self.assertEqual(n.opening("Pendaftaran Gelombang II: 5 - 24 Januari 2027", "2027-01-24"), "2027-01-05")
        self.assertEqual(n.opening("Pendaftaran Peserta: 10 Desember 2026-5 Januari 2027", "2027-01-05"), "2026-12-10")
        self.assertEqual(n.opening("Batch 2: 22 Desember - 2 Januari 2027", "2027-01-02"), "2026-12-22")

    def test_waves_that_follow_each_other_count_as_one(self):
        two = "Batch 1: 21 Desember - 30 Desember 2026, Batch 2: 1 Januari - 15 Januari 2027"
        self.assertEqual(n.opening(two, "2027-01-15"), "2026-12-21")
        self.assertEqual(n.opening("2 Agustus - 31 Desember 2026, lalu 1 - 25 Januari 2027", "2027-01-25"), "2026-08-02")
        apart = "Batch 1: 1 - 10 Desember 2026, Batch 2: 1 - 15 Januari 2027"
        self.assertEqual(n.opening(apart, "2027-01-15"), "2027-01-01")

    def test_no_range_means_no_opening_day(self):
        self.assertIsNone(n.opening("Tenggat 20 Jan 2027", "2027-01-20"))
        self.assertIsNone(n.opening("Pendaftaran: 1 - 5 Maret 2026", "2026-04-05"))


class Estimates(unittest.TestCase):
    def build(self, extra=()):
        crawl = LOAD("crawl.json")
        crawl["deduped_crawled"] = copy.deepcopy(crawl["deduped_crawled"]) + list(extra)
        crawl["updated"] = "2026-12-28"  # a fixed day, so this test gives the same answer in later years
        return n.build(crawl, LOAD("organizers.json"), LOAD("estimates.json"), LOAD("overrides.json"))

    def test_anniversary_is_not_an_edition(self):
        self.assertFalse([r for r in self.build() if r["status"] == "perkiraan" and n.INSTITUTION_AGE.search(r["judul"])])

    def test_announced_edition_replaces_its_estimate(self):
        has = lambda rows: [r["judul"] for r in rows if r["status"] == "perkiraan" and "ADAF" in r["judul"]]
        self.assertTrue(has(self.build()))
        self.assertFalse(has(self.build([contest("Lomba Poster Nasional ADAF #12 2027", "2027-05-20", "https://a/9", [], evidence="Pendaftaran sampai 20 Mei 2027")])))


class ByHand(unittest.TestCase):
    entry = {"judul": "Lomba Data Coba 2027", "tenggat": "2027-01-31", "kategori": ["Data science"], "link": "https://contoh.ac.id/daftar"}

    def build(self, *entries):
        return n.build(LOAD("crawl.json"), LOAD("organizers.json"), LOAD("estimates.json"), LOAD("overrides.json"), entries)

    def test_added_contest_is_published(self):
        rows = self.build(self.entry)
        self.assertEqual([r["bulan"] for r in rows if r.get("manual")], ["2027-01"])
        self.assertEqual(n.check(rows), [])

    def test_contest_found_by_the_crawl_is_not_doubled(self):
        found = next(r for r in self.build() if r["status"] == "tercatat" and r["link"])
        self.assertFalse([r for r in self.build({**self.entry, "link": found["link"]}) if r.get("manual")])

    def test_mistakes_are_explained(self):
        for wrong in ({"tenggat": "31 Januari 2027"}, {"kategori": ["Lari"]}, {"link": ""}):
            with self.assertRaisesRegex(SystemExit, "Lomba Data Coba"):
                self.build({**self.entry, **wrong})


class Guard(unittest.TestCase):
    """The published pages let the browser run only our own scripts."""

    def test_every_inline_script_is_allowed_and_nothing_else(self):
        for name in ("site/index.html", "site/404.html", "scripts/lomba.html"):
            html = pages.guard((ROOT / name).read_text("utf-8"))
            rule = re.search(r'Content-Security-Policy" content="([^"]+)"', html)[1]
            script = re.search(r"script-src ([^;]+)", rule)[1]
            inline = set(re.findall(r"<script>(.*?)</script>", html, re.S))
            self.assertEqual(len(re.findall("'sha256-", script)), len(inline), name)
            self.assertNotIn("unsafe", script)
            self.assertLess(html.index("Content-Security-Policy"), html.index("<script"), name)
            self.assertNotRegex(html, r"<[^>]+\son(click|error|load)=", name)

    def test_workflow_tools_are_pinned(self):
        flow = (ROOT / ".github/workflows/lomba.yml").read_text("utf-8")
        for used in re.findall(r"uses: (\S+)", flow):
            self.assertRegex(used, r"@[0-9a-f]{40}$")
        for line in (ROOT / "requirements.txt").read_text("utf-8").split():
            self.assertRegex(line, r"^[\w-]+==[\d.]+$")


class LeftAlone(unittest.TestCase):
    """The site must stay right when nobody touches it for months."""
    guess = {"id": "lomba-gemastik-2027-03", "judul": "Lomba GEMASTIK", "kategori": ["Data science"], "bulan": "2027-03"}

    def move(self, today, *months):
        listed = [{"judul": "GEMASTIK resmi", "kategori": ["Data science"], "bulan": m} for m in months]
        r = n.next_edition(self.guess, listed, Counter(), today)
        return r and (r["bulan"], r["id"])

    def test_an_estimate_moves_on_when_its_month_has_passed(self):
        self.assertEqual(self.move("2027-03"), ("2027-03", "lomba-gemastik-2027-03"))
        self.assertEqual(self.move("2027-04"), ("2028-03", "lomba-gemastik-2028-03"))
        self.assertIsNone(self.move("2028-04"), "two years without an edition")

    def test_an_announced_edition_hides_its_estimate_until_next_year(self):
        self.assertIsNone(self.move("2027-03", "2027-03"))
        self.assertEqual(self.move("2027-04", "2027-03")[0], "2028-03")
        self.assertEqual(self.move("2029-01", "2027-03", "2028-03")[0], "2029-03")

    def test_no_estimate_lies_in_the_past(self):
        for day in ("2027-01-04", "2027-06-28", "2028-02-28", "2029-12-31"):
            rows = n.build({**LOAD("crawl.json"), "updated": day}, LOAD("organizers.json"), LOAD("estimates.json"), LOAD("overrides.json"), LOAD("manual.json"))
            self.assertEqual([r["judul"] for r in rows if r["status"] == "perkiraan" and r["bulan"] < day[:7]], [], day)
            self.assertEqual(n.check(rows), [], day)


class Pages(unittest.TestCase):
    row = {"id": "a-2027-01", "judul": 'Lomba "A", B; <b>C</b>', "penyelenggara": None, "kategori": ["Esai"], "bulan": "2027-01", "mulai": None, "tenggat": "2027-01-31", "status": "tercatat",
           "bukti": "Ditutup 31 Januari", "link": "https://x.id/daftar?a=1&b=2", "jenis_link": "daftar", "sumber": "https://x.id", "nama_sumber": "x.id", "resmi": True, "cek": False, "biaya": "gratis", "catatan": None, "catatan_en": None}

    def test_calendar_file(self):
        text = pages.calendar(self.row, "2026-12-25")
        self.assertTrue(all(len(x.encode()) <= 75 for x in text.split("\r\n")))
        whole = text.replace("\r\n ", "")
        self.assertIn("DTSTART;VALUE=DATE:20270131\r\nDTEND;VALUE=DATE:20270201\r\n", whole)
        self.assertIn('SUMMARY:Pendaftaran ditutup: Lomba "A"\\, B\\; <b>C</b>\r\n', whole)

    def test_page_escapes_text_from_other_sites(self):
        _, rows, template, parts = pages.load()
        page = pages.page({**self.row, "judul": "</script><img src=x onerror=alert(1)>$title"}, rows, template, parts)
        self.assertNotIn("<img src=x", page)
        self.assertEqual(page.count("</script>"), 5)

    def test_closed_and_estimated_contests_stay_out_of_search(self):
        _, rows, template, parts = pages.load()
        self.assertIn("noindex", pages.page({**self.row, "tenggat": "2025-01-31"}, rows, template, parts))
        self.assertNotIn("noindex", pages.page({**self.row, "tenggat": "2099-01-31"}, rows, template, parts))


class English(unittest.TestCase):
    home = (ROOT / "site/index.html").read_text("utf-8")
    page = home + "".join(p.read_text("utf-8") for p in sorted((ROOT / "site/js").glob("*.js")) if p.name != "en.js")
    en = json.loads(re.search(r"const EN=(\{.*\});", (ROOT / "site/js/en.js").read_text("utf-8"), re.S).group(1))

    def test_every_text_has_an_english_version(self):
        body = self.home[self.home.index("<body>"):self.home.index("<noscript>")]
        used = set(re.findall(r"T\('((?:[^'\\\\])+)'", self.page)) | set(re.findall(r" data-t>([^<]+)<", body))
        used |= {t for t in re.findall(r' (?:aria-label|placeholder|alt)="([^"$]+)"', body)}
        used |= set(re.findall(r"'([^']+)'", re.search(r"KATEGORI=\[(.*?)\]", self.page).group(1))) | {"Semua", "Jalankan pita", "Coba kapan saja", "Coba semua bidang", "Gratis", "Berbayar"}
        data, rows, template, parts = pages.load()
        # made-up contests, so the check does not depend on what happens to be open today
        fees = [{**Pages.row, "id": f"x{i}", "tenggat": day, "mulai": opens, "biaya": f, "resmi": o, "status": kind} for i, (day, opens, f, o, kind) in enumerate(
            (day, opens, f, o, kind) for day in ("2020-01-31", "2099-01-31") for opens in (None, "2098-01-01") for f in ("gratis", "berbayar", None) for o in (True, False) for kind in ("tercatat", "perkiraan"))]
        built = "".join(pages.page(r, rows + fees, template, parts) for r in rows + fees) + (ROOT / "site/404.html").read_text("utf-8")
        used |= {html.unescape(x) for x in re.findall(r" data-t>([^<]+)<", built) + re.findall(r' data-f="([^"]+)"', built)} - {"{0}"}
        self.assertEqual(sorted(used - set(self.en)), [])
        self.assertEqual(sorted(set(self.en) - used), [], "unused English text")

    def test_placeholders_match(self):
        slots = lambda t: set(re.findall(r"\{\d\}", t))
        for original, english in self.en.items():
            for form in english.split("|"):
                self.assertEqual(slots(original), slots(form), original)


class Published(unittest.TestCase):
    def test_no_phone_numbers_in_public_files(self):
        phone = re.compile(r"wa\.me|wa\.link|whatsapp|(?<![\d/])(?:\+?62|0)[ -]?8\d{2}[ -]?\d{3,4}[ -]?\d{3,5}(?!\d)", re.I)
        for path in [*(ROOT / "data").glob("*.json"), ROOT / "site/data/lomba.json"]:
            self.assertEqual(phone.findall(path.read_text("utf-8")), [], path.name)

    def test_site_file_is_valid(self):
        self.assertEqual(n.check(json.loads((ROOT / "site/data/lomba.json").read_text("utf-8"))["lomba"]), [])


if __name__ == "__main__":
    unittest.main()
