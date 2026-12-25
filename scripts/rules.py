"""Rules that read a contest post: category, participant level and registration deadline.

Written by Antigravity and tuned on eight random samples of 60 posts (24 December 2026).
Kept unchanged on purpose. If you edit a rule, run the tests again.
"""
import re

MONTHS = {
    "januari": 1, "january": 1, "jan": 1,
    "februari": 2, "february": 2, "feb": 2, "pebruari": 2,
    "maret": 3, "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "mei": 5, "may": 5,
    "juni": 6, "june": 6, "jun": 6,
    "juli": 7, "july": 7, "jul": 7,
    "agustus": 8, "august": 8, "agu": 8, "agt": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "october": 10, "okt": 10, "oct": 10,
    "november": 11, "nov": 11, "nopember": 11,
    "desember": 12, "december": 12, "des": 12, "dec": 12,
}
MONTH_PAT = "|".join(sorted(MONTHS.keys(), key=len, reverse=True))
RANGE_SEP = r"(?:-|–|—|s\.?/?d\.?|sampai(?:\s+dengan)?|hingga|to)"

ORG_MAHASISWA_STRIP = re.compile(
    r"\b(?:himpunan|badan eksekutif|dewan perwakilan|keluarga|senat|pers|ikatan|kerohanian|organisasi|forum|unit kegiatan|lembaga|komunitas|bem|himasta|hima|hmj|hmps|ukm|dema|sema)\s+(?:[a-z]+\s+){0,2}mahasiswa\b",
    re.I,
)

def clean_dashes(s):
    if not s:
        return s
    return s.replace("\u2014", " - ").replace("\u2013", "-").replace("\u2012", "-")

def clean_ext_links(links):
    out = []
    for u in links:
        ul = u.lower()
        if any(bad in ul for bad in ["kabarlomba", "ajanglomba", "blogger.googleusercontent", "facebook.com/sharer", "twitter.com/intent", "whatsapp.com/send", "t.me/share"]):
            continue
        out.append(u)
    return out

def is_non_contest_article(title, labels):
    tl = title.lower()
    lbs = [l.lower() for l in labels]
    if any(x in tl for x in ["tips memilih", "cara mencuci", "facial wash", "skincare", "rekomendasi", "beasiswa", "magang", "internship", "lowongan"]):
        if not any(w in tl for w in ["lomba", "kompetisi", "competition", "hackathon", "datathon", "sayembara", "olimpiade", "challenge"]):
            return True
    if any(x in lbs for x in ["artikel", "tips", "blog"]) and not any(w in tl for w in ["lomba", "kompetisi", "competition", "hackathon", "datathon", "kti", "lkti", "poster", "infografis", "business", "paper"]):
        return True
    return False

SEO_STRIP = re.compile(
    r"(?:(?:bagi|buat|jika)\s+kamu\s+yang\s+(?:tertarik\s+mengikuti|sedang\s+mencari)[^.]{0,180}|temukan\s+juga\s+informasi[^.]{0,160}|relevan\s+bagi\s+(?:peserta|pencari)[^.]{0,140})",
    re.I,
)

ORG_NAME_STRIP = re.compile(
    r"(?:diselenggarakan\s+oleh|diadakan\s+oleh|dipersembahkan\s+oleh)\s+[^.]{0,140}",
    re.I,
)

def classify_categories(title, labels, text):
    tl = title.lower()
    target_title_kw = r"\b(?:lkti|lktin|kti|paper|poster|infografis|infographic|business\s+plan|business\s+case|hackathon|data\s+science|data\s+mining|data\s+analy|statistika|statistics|statistical|artikel\s+ilmiah|karya\s+tulis|esai\s+ilmiah|riset|research|young\s+scientist|case\s+study|bpc|ibpc|bmc)\b"
    is_non_target_only_title = bool(
        re.search(r"\b(?:lomba\s+debat|kompetisi\s+debat|debate\s+competition|lomba\s+videografi|lomba\s+fotografi|mascot\s+design|desain\s+maskot|desain\s+logo|lomba\s+logo|short\s+movie|film\s+pendek|lomba\s+puisi|lomba\s+cerpen|lomba\s+tari|lomba\s+menyanyi)\b", tl)
    ) and not bool(re.search(target_title_kw, tl))
    if is_non_target_only_title:
        return []

    body_clean = SEO_STRIP.sub(" ", text[:3500])
    body_clean = ORG_NAME_STRIP.sub(" ", body_clean).lower()
    head = tl + " " + body_clean
    lbs_lower = {l.strip().lower() for l in labels}
    cats = []

    if re.search(r"\b(?:data\s*science|sains\s*data|data\s*mining|machine\s*learning|deep\s*learning|datathon|data\s*slayer|datascape|datavers)\b", head) or re.search(r"\b(?:lomba|kompetisi|challenge)\s+big\s*data\b", head) or "data science" in lbs_lower:
        cats.append("data science")
    if re.search(r"\b(?:statistika|statistik|statistics|statistical)\b", tl) or re.search(
        r"\b(?:(?:lomba|kompetisi|olimpiade|esai|essay|infografis|poster|jambore|pekan\s+raya|national)\s+(?:nasional\s+)?(?:statistika|statistik|statistics|statistical)|(?:statistika|statistics|statistical)\s+(?:competition|olympiad|challenge|nasional|fair|event|literacy)|himasta|arsen|anava)\b",
        head,
    ):
        cats.append("statistics")
    if re.search(r"\b(?:data\s*analy(?:sis|tics)|analisis\s*data|analitik\s*data|business\s*intelligence|visualisasi\s*data)\b", head):
        cats.append("data analysis")
    if re.search(r"\b(?:infografis|infographic|infographics)\b", head) or bool(lbs_lower & {"infografis", "lomba infografis"}):
        cats.append("infographic")
    if re.search(r"\b(?:lomba\s+(?:desain\s+)?poster|kompetisi\s+(?:desain\s+)?poster|sayembara\s+(?:desain\s+)?poster|poster\s+(?:competition|challenge|ilmiah|publik|digital|edukasi|infografis|design|desain|kampanye|kesehatan|nasional|internasional|penelitian)|paper\s*(?:&|dan|and)\s*poster|desain\s+poster|cabang\s+poster|kategori\s+poster)\b", head) or "poster" in tl or bool(lbs_lower & {"desain poster", "lomba desain poster", "lomba poster"}):
        cats.append("poster")

    is_poster_only_title = ("poster" in tl and not any(w in tl for w in ["kti", "lkti", "paper", "ilmiah", "esai", "essay", "artikel", "riset"]) or ("poster ilmiah" in tl and not any(w in tl for w in ["kti", "lkti", "paper", "artikel"])))
    if not is_poster_only_title:
        if re.search(r"\b(?:lkti|lktin|kti|ktiq|karya\s+tulis\s+ilmiah|karya\s+ilmiah|artikel\s+ilmiah|scientific\s+paper|science\s+paper|paper\s+competition|paper\s*(?:&|dan|and)\s*poster|esai\s+ilmiah|essay\s+ilmiah|esai\s+riset|esai\s+statistika|academic\s+research\s+and\s+essay|call\s+for\s+papers?|mktiq|menulis\s+paper|lomba\s+paper|lomba\s+riset|kompetisi\s+riset|research\s+competition|research\s+paper|young\s+scientist|kepenulisan\s+ilmiah)\b", head) or "lkti" in lbs_lower:
            cats.append("science paper")
    if re.search(r"\b(?:hackathon|hackaton)\b", head) or "hackathon" in lbs_lower:
        cats.append("hackathon")
    if re.search(r"\b(?:business\s*plan|rencana\s*bisnis|rancangan\s*bisnis|proposal\s*bisnis|business\s*model\s*canvas|ibpc|bpc|bisnis\s*plan)\b", head) or bool(lbs_lower & {"business plan", "lomba bisnis plan", "business model canvas"}):
        cats.append("business plan")
    if re.search(r"\b(?:business\s*case|case\s*competition|case\s*study\s+competition|lomba\s+case\s+study|studi\s*kasus\s*bisnis)\b", head) or "business case" in lbs_lower:
        cats.append("business case")
    return cats

def check_university_eligible(title, labels, text):
    cleaned_text = ORG_MAHASISWA_STRIP.sub(" ", text)
    cleaned_title = ORG_MAHASISWA_STRIP.sub(" ", title)
    lbs_lower = [l.lower() for l in labels]

    has_title_mhs = bool(re.search(r"\b(?:mahasiswa|perguruan\s+tinggi|undergraduate|university\s+student|d3|d4|s1|s2)\b", cleaned_title, re.I))
    has_title_school = bool(re.search(r"\b(?:tingkat\s+(?:sd|smp|sma|smk|ma|pelajar|siswa)|untuk\s+(?:siswa|pelajar)(?:\s+(?:sd|smp|sma|smk|ma))?|khusus\s+(?:siswa|pelajar)|siswa\s+sma|pelajar\s+sma)\b", cleaned_title, re.I))

    if has_title_school and not has_title_mhs:
        return False, True, "school_only_title"

    has_label_mhs = any(l in ("lomba mahasiswa", "mahasiswa", "perguruan tinggi") for l in lbs_lower)
    has_label_sma = any(l in ("sma", "lomba sma", "pelajar", "smp", "sd") for l in lbs_lower)

    elig_sents = re.findall(r"[^.!?\n]{0,130}(?:peserta|terbuka\s+(?:untuk|bagi)|ditujukan\s+(?:untuk|bagi)|khusus|sasaran|jenjang|kategori\s+peserta|syarat\s+peserta|ketentuan\s+umum|persyaratan\s+peserta)[^.!?\n]{0,170}", cleaned_text, re.I)
    elig_blob = " ".join(elig_sents)
    has_elig_mhs = bool(re.search(r"\b(?:mahasiswa|perguruan\s+tinggi|d3|d4|d-3|d-4|s1|s-1|s2|s-2|s3|diploma|sarjana|pascasarjana|undergraduate|ktm|kartu\s+tanda\s+mahasiswa)\b", elig_blob, re.I))
    has_head_mhs = bool(re.search(r"\b(?:mahasiswa\s+aktif|untuk\s+mahasiswa|bagi\s+mahasiswa|tingkat\s+mahasiswa|kategori\s+mahasiswa|pelajar\s*(?:&|dan|,)\s*mahasiswa|siswa\s*(?:&|dan|,)\s*mahasiswa|jenjang\s+d3|jenjang\s+d4|jenjang\s+s1|d3/d4/s1|d3,\s*d4)\b", cleaned_text[:1500], re.I))

    if re.search(r"\b(?:peserta\s+(?:adalah|merupakan)\s+(?:siswa|pelajar)(?:\s+aktif)?\s+(?:sd|smp|sma|smk|ma)|khusus\s+(?:siswa|pelajar)\s+(?:sd|smp|sma|smk|ma)|hanya\s+(?:untuk|bagi)\s+(?:siswa|pelajar))\b", elig_blob, re.I) and not re.search(r"\bmahasiswa\b", elig_blob, re.I):
        return False, True, "school_only_elig"
    if has_label_sma and not has_label_mhs and not has_title_mhs and not has_elig_mhs and not has_head_mhs:
        return False, True, "school_only_label"

    if has_label_mhs or has_title_mhs or has_elig_mhs or has_head_mhs:
        return True, False, "university"
    return False, False, "not_university"

def parse_dates_from_text(chunk, pub_year, pub_month):
    dates = []
    masked = chunk
    # 1. Cross-month range: "17 Juni - 30 Agustus 2025" -> keep ONLY end date, mask full range so start date never gets re-parsed with default_year
    def _cap_cross(m):
        d2 = int(m.group(4))
        mo2 = MONTHS[m.group(5).lower()]
        yr2 = int(m.group(6)) if m.group(6) else (int(m.group(3)) if m.group(3) else None)
        if yr2 is None:
            yr2 = pub_year + 1 if (pub_month >= 9 and mo2 <= 4) else pub_year
        elif m.group(6) is None and m.group(3) is not None:
            mo1 = MONTHS[m.group(2).lower()]
            if mo1 >= 9 and mo2 <= 4:
                yr2 = int(m.group(3)) + 1
        if 1 <= d2 <= 31:
            dates.append((yr2, mo2, d2))
        return " " * len(m.group(0))
    masked = re.sub(
        rf"\b(\d{{1,2}})\s+({MONTH_PAT})\.?\s*(202\d)?\s*{RANGE_SEP}\s*(\d{{1,2}})\s+({MONTH_PAT})\.?\s*(202\d)?\b",
        _cap_cross, masked, flags=re.I
    )
    # 2. Same-month range: "1 - 15 Oktober 2026" -> keep ONLY end date, mask full range
    def _cap_same(m):
        d2 = int(m.group(2))
        mo = MONTHS[m.group(3).lower()]
        yr = int(m.group(4)) if m.group(4) else (pub_year + 1 if (pub_month >= 9 and mo <= 4) else pub_year)
        if 1 <= d2 <= 31:
            dates.append((yr, mo, d2))
        return " " * len(m.group(0))
    masked = re.sub(
        rf"\b(\d{{1,2}})\s*{RANGE_SEP}\s*(\d{{1,2}})\s+({MONTH_PAT})\.?\s*(202\d)?\b",
        _cap_same, masked, flags=re.I
    )
    # 3. Remaining standalone dates only (outside already-parsed ranges)
    for m in re.finditer(rf"\b(\d{{1,2}})\s+({MONTH_PAT})\.?\s*(202\d)?\b", masked, re.I):
        d = int(m.group(1))
        mo = MONTHS[m.group(2).lower()]
        yr = int(m.group(3)) if m.group(3) else (pub_year + 1 if (pub_month >= 9 and mo <= 4) else pub_year)
        if 1 <= d <= 31:
            dates.append((yr, mo, d))
    for m in re.finditer(rf"\b({MONTH_PAT})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(202\d)\b", masked, re.I):
        mo = MONTHS[m.group(1).lower()]
        d = int(m.group(2))
        yr = int(m.group(3))
        if 1 <= d <= 31:
            dates.append((yr, mo, d))
    if not dates:
        for m in re.finditer(rf"\b({MONTH_PAT})\.?\s*{RANGE_SEP}\s*({MONTH_PAT})\.?\s+(202\d)\b", chunk, re.I):
            mo2 = MONTHS[m.group(2).lower()]
            yr2 = int(m.group(3))
            dates.append((yr2, mo2, 0))
    return dates

POST_REG_EXCLUDE = re.compile(
    r"(?:full\s*paper|full\s+business\s+plan|full\s+proposal|naskah\s+lengkap|naskah\s+final|deadline\s+ppt|pengumpulan\s+ppt|pengumpulan\s+salindia|pengumpulan\s+deck|pitch\s+deck|registrasi\s+finalis|registrasi\s+ulang|pendaftaran\s+ulang|daftar\s+ulang|pelunasan|konfirmasi\s+finalis|setelah\s+penutupan\s+pendaftaran|pengumuman|penjurian|penilaian|voting|seleksi\s+(?:administrasi|berkas|karya|naskah|tahap|tim\s+redaksi|abstrak)|desk\s+screening|peer\s+review|pembagian\s+(?:studi\s+)?kasus|technical\s*meeting|\btm\b\s+\d|grand\s*final|babak\s*final|semifinal|presentasi|awarding|closing|coaching\s*clinic|puncak\s*acara|webinar|workshop|seminar|bazaar|revisi|pelaksanaan|penyisihan|internal\s+curation|kurasi|penyerahan\s+hadiah|verifikasi\s+karya|pembayaran\s+ulang|open\s+like|juara\s+favorit|panitia\s+akan\s+mengunggah)",
    re.I,
)

NON_TIMELINE_HEADING = re.compile(
    r"^(?:link\s+pendaftaran|tautan\s+pendaftaran|cara\s+(?:daftar|pendaftaran)|biaya\s+pendaftaran|syarat\s+(?:&|dan)?\s*pendaftaran|mekanisme\s+pendaftaran|prosedur\s+pendaftaran|formulir\s+pendaftaran|info(?:rmasi)?\s*(?:&|dan)?\s*pendaftaran|pendaftaran\s*(?:&|dan)\s*(?:guidebook|panduan|informasi|pembayaran|booklet|juknis)|ketentuan\s+pendaftaran|alur\s+pendaftaran|kontak\s*(?:&|dan)\s*(?:link\s+)?pendaftaran)",
    re.I,
)
INTRO_TIMELINE_HEADING = re.compile(r"^(?:berikut\s+(?:jadwal|timeline|linimasa|rincian|tahapan)|timeline\b|jadwal\b|linimasa\b|catat\s+tanggal)", re.I)

# Expanded wave keywords (added Late Bird, Late Reg, Last Call, Normal Wave/Reg/Batch/Bird, Final Call!)
REG_EXPLICIT = re.compile(
    r"(?:pendaftaran|registrasi|registration|open\s+call|close\s+abstrak|close\s+(?:pendaftaran|registrasi|registration)|early\s*bird|late\s*bird|late\s+reg(?:istration)?|last\s*call|final\s*call|normal\s*(?:price|wave|reg(?:istration)?|batch|bird)|regular|reguler|gelombang|\bgel\.?\s*\d|batch|extended|extend\b|perpanjangan|tutup\s+pendaftaran|penutupan\s+pendaftaran|batas\s+(?:akhir\s+)?(?:pendaftaran|registrasi)|deadline\s+(?:pendaftaran|registrasi))",
    re.I,
)

# Added "submit <artifact>" so "Perpanjangan Submit Poster" goes to submission, NEVER registration!
SUBMISSION_KW = re.compile(
    r"(?:pengumpulan\s+(?:karya|abstrak|naskah|full\s*paper|paper|berkas|proposal|video|esai|essay|makalah|poster|infografis|artikel)|pengiriman\s+(?:karya|naskah|abstrak|artikel|esai|paper|proposal)|penyampaian\s+(?:proposal|karya|naskah|abstrak|paper)|penerimaan\s+(?:naskah|karya|abstrak|proposal)|submit\s+(?:karya|poster|naskah|paper|abstrak|infografis|esai|essay|proposal|berkas)|batas\s+(?:akhir\s+)?(?:pengumpulan|pengiriman|penyampaian|penerimaan|submission|submisi|submit)|bata\s+akhir\s+pengumpulan|submission|submisi|unggah\s+karya|upload\s+karya|periode\s+(?:pengumpulan|pengiriman))",
    re.I,
)

COMBINED_REG_SUB = re.compile(
    r"(?:(?:pendaftaran|registrasi|registration|open\s+call)\s*(?:,?\s*pembayaran,?\s*)?(?:dan|&|sekaligus|serta|/)\s*(?:pengumpulan|pengiriman|penyampaian|submission|submisi|submit|unggah|penyisihan)|(?:pendaftaran|registrasi)\s+dan\s+submit|open\s+call\s*&\s*submission\s*/\s*registration|extended\s+registration\s*&\s*submission|pendaftaran\s*&\s*(?:abstrak|bmc))",
    re.I,
)

START_ONLY = re.compile(
    r"(?:pembukaan\s+pendaftaran|mulai\s+pada|dimulai\s+pada|dibuka\s+(?:mulai|pada|sejak)\s+(?:hari\s+|tanggal\s+)?(?:\w+,\s*)?\d|open\s+(?:registration|abstrak|full\s*paper|call|submission)\b)",
    re.I,
)

BARE_DATE_LINE = re.compile(
    rf"^\s*\(?\s*(?:(?:senin|selasa|rabu|kamis|jumat|sabtu|minggu),?\s*)?(?:\d{{1,2}}\s*(?:{MONTH_PAT})?\.?\s*(?:202\d)?\s*{RANGE_SEP}\s*)?\d{{1,2}}\s+(?:{MONTH_PAT})\.?\s*(?:202\d)?\*?(?:\s*(?:,?\s*pukul\s+[\d.:]+\s*(?:wib|wita|wit)?|\([^)]{{1,30}}\)))?\s*\)?\s*\(?\s*[:.]?\s*$",
    re.I,
)

FEE_MARKER = re.compile(r"(?:\brp\.?\s*\d|\bidr\s*\d|\busd\s*\d|\bhtm\b|\b\d{2,3}k\b|/\s*(?:tim|karya|peserta|orang|kelompok))", re.I)

def is_bare_date(ln):
    return bool(BARE_DATE_LINE.match(ln.strip()))

def normalize_clauses_v7(lines):
    collapsed = []
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if not ln:
            i += 1
            continue
        if re.fullmatch(r"[:\-–—•·|]+", ln):
            if collapsed and i + 1 < len(lines):
                collapsed[-1] = collapsed[-1].rstrip(":") + ": " + lines[i + 1].strip()
                i += 2
                continue
            i += 1
            continue
        if ln.startswith(":") and collapsed:
            collapsed[-1] = collapsed[-1].rstrip(":") + ": " + ln.lstrip(": ").strip()
            if len(collapsed) >= 2 and re.fullmatch(r"(?:pendaftaran|registrasi|pengumpulan|pengumuman|penilaian|pendaftaran\s+gelombang)", collapsed[-2].strip(), re.I):
                collapsed[-2] = collapsed[-2].strip() + " " + collapsed[-1]
                collapsed.pop()
            i += 1
            continue
        if collapsed and collapsed[-1].rstrip().endswith("&") and len(collapsed[-1]) <= 60 and len(ln) <= 60:
            collapsed[-1] = collapsed[-1].rstrip() + " " + ln
            i += 1
            continue
        if collapsed and re.search(r"(?:pendaftaran|registrasi)\s*(?:&|dan)\s*(?:pengumpulan|pengiriman|submission|submisi)$", collapsed[-1].strip(), re.I) and re.match(r"^(?:karya|poster|naskah|berkas|abstrak)\s*:", ln, re.I):
            collapsed[-1] = collapsed[-1].strip() + " " + ln
            i += 1
            continue
        if collapsed and re.fullmatch(r"(?:pendaftaran|registrasi|pendaftaran\s+gelombang)", collapsed[-1].strip(), re.I) and re.match(r"^(?:batch|gelombang|gel\.?|\d+\s*:)", ln, re.I):
            collapsed[-1] = collapsed[-1].strip() + " " + ln
            i += 1
            continue
        # Join split inline-link month & year tokens (e.g. 'Pendaftaran: 25 Mei - 10' + 'Agustus' + '2026')
        if collapsed and re.search(r"\b\d{1,2}\s*$", collapsed[-1]) and re.fullmatch(rf"(?:{MONTH_PAT})\.?(?:\s+202\d)?\.?", ln, re.I):
            collapsed[-1] = collapsed[-1].rstrip() + " " + ln
            i += 1
            continue
        if collapsed and re.search(rf"\b(?:{MONTH_PAT})\.?\s*$", collapsed[-1], re.I) and re.fullmatch(r"202\d[\.,:;]?", ln):
            collapsed[-1] = collapsed[-1].rstrip() + " " + ln
            i += 1
            continue
        collapsed.append(ln)
        i += 1

    paired = []
    consumed = set()
    n = len(collapsed)
    for i in range(n):
        if i in consumed:
            continue
        ln = collapsed[i]
        if is_bare_date(ln):
            prev_ln = collapsed[i - 1] if i - 1 >= 0 else ""
            next_ln = collapsed[i + 1] if i + 1 < n else ""

            prev_already_paired = (i - 1) in consumed or (paired and paired[-1][0] == i - 1 and paired[-1][3])
            prev_ok = (
                i - 1 >= 0
                and not prev_already_paired
                and not is_bare_date(prev_ln)
                and not re.search(rf"\b(?:{MONTH_PAT})\b", prev_ln, re.I)
                and not NON_TIMELINE_HEADING.search(prev_ln)
                and not INTRO_TIMELINE_HEADING.search(prev_ln)
                and not re.search(r"(?:berikut\s+|berdasarkan\s+|rincian\s+)", prev_ln, re.I)
                and len(prev_ln) <= 95
            )
            next_ok = (
                i + 1 < n
                and not is_bare_date(next_ln)
                and not re.search(rf"\b(?:{MONTH_PAT})\b", next_ln, re.I)
                and not NON_TIMELINE_HEADING.search(next_ln)
                and len(next_ln) <= 95
            )

            # Special case: bare date wrapped in parentheses ending in ':' right after a short wave label (INVISCO: 'Gelombang 2' + '(24 Des 2026 - 7 Jan 2027*):')
            if ln.strip().startswith("(") and prev_ok and len(prev_ln) <= 35 and REG_EXPLICIT.search(prev_ln):
                if paired and paired[-1][0] == i - 1:
                    paired[-1] = (i, prev_ln.rstrip(":") + ": " + ln, True, True)
                else:
                    paired.append((i, prev_ln.rstrip(":") + ": " + ln, True, True))
                consumed.add(i - 1)
                consumed.add(i)
                continue

            # KabarLomba date-first format: bare date ITSELF ends with ':' ('27 Okt-18 Nov 2026:' + 'Pendaftaran dan pengumpulan abstrak.') -> ALWAYS pair forward!
            if ln.rstrip().endswith(":") and next_ok:
                paired.append((i, ln.rstrip(":") + ": " + next_ln, True, True))
                consumed.add(i)
                consumed.add(i + 1)
                continue

            # Label-first with colon ('Pendaftaran:' + '3 Nov - 6 Des 2025' or 'Late Bird:' + '26-30 November 2026.')
            if prev_ok and prev_ln.rstrip().endswith(":"):
                if paired and paired[-1][0] == i - 1:
                    paired[-1] = (i, prev_ln.rstrip(":") + ": " + ln, True, True)
                else:
                    paired.append((i, prev_ln.rstrip(":") + ": " + ln, True, True))
                consumed.add(i - 1)
                consumed.add(i)
                continue

            # Label-first without colon ('Pendaftaran Gel 3' + '21-31 Maret 2026', 'Pengumuman Finalis' + '21 Des 2026')
            if prev_ok and (
                REG_EXPLICIT.search(prev_ln)
                or SUBMISSION_KW.search(prev_ln)
                or POST_REG_EXCLUDE.search(prev_ln)
                or re.search(r"(?:final|opening|closing|pengumuman|awarding|seleksi|penilaian|penjurian|presentasi|technical|pendaftaran|registrasi|pengumpulan|babak|tahap)", prev_ln, re.I)
            ):
                if paired and paired[-1][0] == i - 1:
                    paired[-1] = (i, prev_ln.rstrip(":") + ": " + ln, True, True)
                else:
                    paired.append((i, prev_ln.rstrip(":") + ": " + ln, True, True))
                consumed.add(i - 1)
                consumed.add(i)
                continue

            # Date-first without colon ('11 Maret - 22 April' + 'Registrasi & Pengumpulan Abstrak')
            if next_ok and (REG_EXPLICIT.search(next_ln) or SUBMISSION_KW.search(next_ln) or POST_REG_EXCLUDE.search(next_ln)):
                paired.append((i, ln.rstrip(":") + ": " + next_ln, True, True))
                consumed.add(i)
                consumed.add(i + 1)
                continue

            paired.append((i, ln, True, True))
            consumed.add(i)
        else:
            has_dt = bool(re.search(rf"\b(?:{MONTH_PAT})\b", ln, re.I))
            paired.append((i, ln, len(ln) <= 140, has_dt))

    clauses = []
    for idx, text, is_short_line, _ in paired:
        parts = re.split(r"\s*·\s*|\s*;\s*|(?<!\bs\.d)(?<!\bvol)(?<!\bno)(?<!\bdr)(?<!\bst)\.\s+", text, flags=re.I)
        for p in parts:
            p = p.strip()
            if not p:
                continue
            subparts = re.split(r",?\s+(?:sedangkan|sementara\s+itu|lalu\s+karya|kemudian\s+pengumpulan|dengan\s+batas\s+pengumpulan|dilanjutkan\s+(?:dengan\s+)?(?:penilaian|penjurian|seleksi|pengumuman))\b", p, flags=re.I)
            for sp in subparts:
                sp = sp.strip(" ,.")
                if sp:
                    clauses.append((idx, sp, is_short_line and len(sp) <= 155))
    return clauses

NON_TARGET_BRANCH_HEADING = re.compile(
    r"^(?:(?:[A-F1-9][\.\)]\s*)?(?:lomba|cabang|kategori|jadwal|timeline)?\s*(?:fotografi|photography|video|videografi|short\s+movie|film\s+pendek|panahan|hias\s+kue|speech|pidato|debat|debate|olimpiade\s+akuntansi\s+siswa|puisi|cerpen|kaligrafi|mtq|mhq|mttq|menyanyi|band|mobile\s+legends|e-?sports|futsal|offline\s*\(panahan))",
    re.I,
)
TARGET_BRANCH_HEADING = re.compile(
    r"(?:data\s*science|data\s*mining|data\s*analy|statistik|infografis|infographic|poster|kti|lkti|paper|artikel\s+ilmiah|esai\s+ilmiah|hackathon|business\s*plan|rencana\s*bisnis|bmc|business\s*case|case\s*study|mahasiswa|online\s*\(poster)",
    re.I,
)
SCHOOL_ONLY_SECTION_HEADING = re.compile(
    r"^(?:(?:[A-F1-9][\.\)]\s*)?(?:kategori|tingkat|khusus|cabang|jadwal|timeline|lomba)?\s*(?:siswa|pelajar|sma|smk|ma|smp|sd)(?:\s*/\s*(?:sma|smk|ma|smp|sederajat)){0,3})\b",
    re.I,
)

def extract_deadlines_v7(lines, pub_iso, source):
    pub_year = int(pub_iso[:4])
    pub_month = int(pub_iso[5:7])
    pub_ord = pub_year * 12 + pub_month

    header_dl = None
    if source == "kabarlomba.com" and lines:
        top8 = " ".join(lines[:8])
        m_hd = re.search(rf"deadline\s*:\s*(\d{{1,2}}\s+(?:{MONTH_PAT})\.?\s*(?:202\d)?)", top8, re.I)
        if m_hd:
            ds = parse_dates_from_text(m_hd.group(1), pub_year, pub_month)
            valid = [d for d in ds if 2025 <= d[0] <= 2028 and -3 <= (d[0]*12+d[1] - pub_ord) <= 15]
            if valid:
                header_dl = (max(valid), clean_dashes(m_hd.group(0)))

    # Detect named sub-branches that are explicitly school-only vs university-eligible in the post's Ketentuan section
    # (general fix for multi-branch events like CEW 12th where N-CELCIUS & LKTIN are SMA-only while CHEMOGRAFIS is Mahasiswa/Umum)
    GENERIC_HDR = re.compile(r"^(?:syarat|ketentuan|persyaratan|timeline|jadwal|biaya|hadiah|tema|subtema|link|kontak|kategori|cabang|peserta|pendaftaran|pengumpulan|mekanisme|penilaian|ketentuan\s+umum|ketentuan\s+lomba|ketentuan\s+peserta)", re.I)
    school_only_branches = set()
    uni_branches = set()
    for k, raw_ln in enumerate(lines):
        s_ln = raw_ln.strip(" :.-•")
        if not (3 <= len(s_ln) <= 55):
            continue
        if re.search(rf"\b(?:{MONTH_PAT})\b", s_ln, re.I) or GENERIC_HDR.search(s_ln):
            continue
        lookahead = " ".join(lines[k+1:k+5])
        has_school = bool(re.search(r"\b(?:siswa|pelajar)(?:/i)?\s+(?:aktif\s+)?(?:sma|smk|ma|smp|sd)\b", lookahead, re.I))
        has_uni = bool(re.search(r"\b(?:mahasiswa|perguruan\s+tinggi|d3|d4|s1|umum)\b", ORG_MAHASISWA_STRIP.sub(" ", lookahead), re.I))
        norm_h = re.sub(r"^(?:[A-F1-9][\.\)]\s*)", "", s_ln).strip().lower()
        # also extract short uppercase/brand token before '(' or '-' if present
        tokens = {norm_h}
        m_par = re.match(r"^([a-z0-9\- ]{3,30})\s*[\(\-–:]", norm_h)
        if m_par:
            tokens.add(m_par.group(1).strip())
        if has_uni:
            uni_branches.update(tokens)
        elif has_school:
            school_only_branches.update(tokens)
    school_only_branches -= uni_branches

    clauses = normalize_clauses_v7(lines)
    short_reg_cands = []    # Non-fee structured timeline registration lines (highest priority!)
    fee_reg_cands = []      # Biaya Pendaftaran fee lines with dates (only fallback — never overrides Timeline!)
    prose_reg_cands = []
    sub_cands = []
    fallback_sub_cands = []

    in_non_target_branch = False
    in_school_only_section = False
    in_reg_sub_heading = False

    for idx, blk, is_short in clauses:
        if len(blk) <= 65 and not re.search(rf"\b(?:{MONTH_PAT})\b", blk, re.I):
            if re.fullmatch(r"(?:pendaftaran(?:\s+(?:dan|&)\s+pengumpulan(?:\s+karya)?)?|registrasi(?:\s+(?:dan|&)\s+pengumpulan)?)", blk.strip(" :."), re.I):
                in_reg_sub_heading = True
                continue
            elif POST_REG_EXCLUDE.search(blk) or re.search(r"^(?:link|kontak|biaya|hadiah)", blk, re.I):
                in_reg_sub_heading = False

        # Track multi-level school-only sections & named SMA-only branches (fixes MTIC 2027 & CEW 12th!)
        if len(blk) <= 85 and not re.search(rf"\b(?:{MONTH_PAT})\b", blk, re.I):
            blk_norm = re.sub(r"^(?:[A-F1-9][\.\)]\s*)", "", blk.strip(" :.-•")).strip().lower()
            is_named_school_branch = bool(blk_norm and any(blk_norm == b or blk_norm.startswith(b + " ") or blk_norm.startswith(b + "(") for b in school_only_branches))
            is_named_uni_branch = bool(blk_norm and any(blk_norm == b or blk_norm.startswith(b + " ") or blk_norm.startswith(b + "(") for b in uni_branches))
            if (SCHOOL_ONLY_SECTION_HEADING.search(blk) or is_named_school_branch) and not re.search(r"\b(?:mahasiswa|umum|perguruan\s+tinggi)\b", blk, re.I):
                in_school_only_section = True
                continue
            elif is_named_uni_branch or re.search(r"\b(?:mahasiswa|umum|perguruan\s+tinggi)\b", blk, re.I) or re.search(r"^(?:syarat|ketentuan\s+umum|persyaratan|hadiah|link\s+pendaftaran|mekanisme|biaya\s+pendaftaran|timeline|jadwal)", blk, re.I):
                in_school_only_section = False

        if len(blk) <= 90:
            if TARGET_BRANCH_HEADING.search(blk):
                in_non_target_branch = False
            elif NON_TARGET_BRANCH_HEADING.search(blk):
                in_non_target_branch = True
            elif re.search(r"^(?:timeline|jadwal|linimasa|link\s+pendaftaran|hadiah|ketentuan\s+umum|persyaratan)", blk, re.I) and not NON_TARGET_BRANCH_HEADING.search(blk):
                in_non_target_branch = False

        if in_non_target_branch or in_school_only_section:
            continue
        if NON_TIMELINE_HEADING.search(blk):
            continue
        if re.search(r"(?:usia|berusia|umur)\s+\d", blk, re.I):
            continue
        if re.search(r"(?:kategori|khusus|tingkat)\s+(?:siswa|pelajar|sma|smk|smp|sd)", blk, re.I) and not re.search(r"\b(?:mahasiswa|umum)\b", blk, re.I):
            continue
        if re.search(r"jadwal\s+yang\s+berbeda|jadwal\s+terpisah|perbedaan\s+jadwal", blk, re.I):
            continue
        # Skip single timeline rows explicitly belonging ONLY to a non-target branch (e.g. HSN PCINU 'Pendaftaran dan pengumpulan karya kaligrafi: 7-24 Okt' vs 'desain grafis: 25 Okt')
        if re.search(r"\b(?:kaligrafi|fotografi|videografi|short\s+movie|film\s+pendek|panahan|hias\s+kue|solo\s+song|futsal|badminton|mobile\s+legends|puisi|cerpen)\b", blk, re.I) and not re.search(r"\b(?:poster|desain\s+grafis|infografis|infographic|lkti|kti|paper|esai|essay|business|hackathon|data|statistik|artikel\s+ilmiah)\b", blk, re.I):
            continue

        ds = parse_dates_from_text(blk, pub_year, pub_month)
        valid = [d for d in ds if 2025 <= d[0] <= 2028 and -3 <= (d[0]*12+d[1] - pub_ord) <= 15]
        if not valid:
            continue
        best_d = max(valid)
        ev = clean_dashes(blk[:180])

        is_post = bool(POST_REG_EXCLUDE.search(blk))
        is_comb = bool(COMBINED_REG_SUB.search(blk))
        is_reg = bool(REG_EXPLICIT.search(blk))
        is_sub = bool(SUBMISSION_KW.search(blk))
        is_fee = bool(FEE_MARKER.search(blk))

        if in_reg_sub_heading and not is_post and TARGET_BRANCH_HEADING.search(blk):
            short_reg_cands.append((best_d, "Pendaftaran & Pengumpulan - " + ev))
            continue
        if is_post:
            in_reg_sub_heading = False

        if (is_sub or is_comb) and not re.search(r"(?:pengumuman|penjurian|presentasi|awarding|finalis|open\s+like|juara\s+favorit|panitia\s+akan\s+mengunggah|verifikasi)", blk, re.I):
            sub_cands.append((best_d, ev))

        if is_sub and not is_comb and not re.search(r"\b(?:pendaftaran|registrasi|registration|open\s+call)\b", blk, re.I):
            if not is_post:
                fallback_sub_cands.append((best_d, ev))
            continue

        if is_post and not is_comb:
            continue

        has_range = bool(re.search(rf"\d\s*{RANGE_SEP}\s*\d|\d\s+(?:{MONTH_PAT})\.?\s*(?:202\d)?\s*{RANGE_SEP}\s*\d", blk, re.I))
        if START_ONLY.search(blk) and not has_range and not re.search(r"(?:tutup|penutupan|close|batas|akhir|deadline|hingga|sampai)", blk, re.I):
            continue

        if is_reg or is_comb:
            if re.search(r"pengumpulan\s+(?:karya|full\s*paper|naskah|berkas|video|esai|makalah)\s+(?:untuk\s+)?(?:batch|gelombang)", blk, re.I) and not is_comb:
                fallback_sub_cands.append((best_d, ev))
                continue
            if is_fee:
                fee_reg_cands.append((best_d, ev))
            elif is_short:
                short_reg_cands.append((best_d, ev))
            else:
                prose_reg_cands.append((best_d, ev))
        elif re.search(r"(?:periode\s+(?:lomba|kompetisi)|deadline\s*:|tenggat\s*:)", blk, re.I) and not is_post:
            fallback_sub_cands.append((best_d, ev))

    chosen_reg = None
    if short_reg_cands:
        chosen_reg = max(short_reg_cands, key=lambda x: x[0])
        if prose_reg_cands:
            best_prose = max(prose_reg_cands, key=lambda x: x[0])
            if best_prose[0] > chosen_reg[0] and re.search(r"(?:gelombang\s*(?:2|3|4|ii|iii|iv)|batch\s*(?:2|3|4|ii|iii|iv)|late\s*bird|extended|extend\b|perpanjangan|diperpanjang)", best_prose[1], re.I):
                chosen_reg = best_prose
    elif fee_reg_cands:
        chosen_reg = max(fee_reg_cands, key=lambda x: x[0])
    elif prose_reg_cands:
        chosen_reg = max(prose_reg_cands, key=lambda x: x[0])
    elif header_dl:
        chosen_reg = header_dl
    elif fallback_sub_cands:
        chosen_reg = max(fallback_sub_cands, key=lambda x: x[0])

    chosen_sub = max(sub_cands, key=lambda x: x[0]) if sub_cands else None
    sub_iso = None
    if chosen_sub and chosen_sub[0][2] > 0:
        sub_iso = f"{chosen_sub[0][0]:04d}-{chosen_sub[0][1]:02d}-{chosen_sub[0][2]:02d}"

    if not chosen_reg:
        return None, None, sub_iso, "unknown", None

    (yr, mo, dy), ev = chosen_reg
    ym = f"{yr:04d}-{mo:02d}"
    reg_iso = f"{yr:04d}-{mo:02d}-{dy:02d}" if dy > 0 else None
    if sub_iso == reg_iso:
        sub_iso = None
    return reg_iso, ym, sub_iso, "listed", ev

STOPWORDS = {
    "lomba", "kompetisi", "competition", "nasional", "internasional", "international", "mahasiswa",
    "pelajar", "siswa", "umum", "gratis", "hadiah", "uang", "tunai", "pembinaan", "juta", "ribu",
    "total", "tingkat", "untuk", "dan", "di", "tahun", "karya", "tulis", "ilmiah", "lkti", "lktin",
    "kti", "poster", "infografis", "infographic", "desain", "design", "esai", "essay", "business",
    "plan", "case", "hackathon", "data", "science", "artikel", "paper", "digital", "publik", "edukasi",
    "student", "national", "contest", "challenge", "2025", "2026", "2027", "raih", "piala", "sertifikat",
    "menulis", "penulisan", "sayembara", "inovasi", "kreatif", "kreativitas", "proposal", "opini",
    "bisnis", "statistika", "sains", "ke", "vol", "biaya", "mulai", "dengan", "tema", "bidang",
    "canvas", "model", "call", "for", "papers", "fair", "sma", "smk", "smp", "sd",
}

def distinctive_tokens(title):
    toks = re.findall(r"[a-z0-9]+", title.lower())
    return {t for t in toks if len(t) >= 3 and t not in STOPWORDS and not t.isdigit()}

def norm_url(u):
    if not u:
        return ""
    u = u.lower().strip().rstrip("/")
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u



# The fee label. A wrong "gratis" costs a student money, so anything unclear stays empty.
FREE = re.compile(r"(?:tidak|tanpa)(?: di\s?pungut| dikenakan| memungut| membayar| ada)? biaya(?! layanan| tambahan)|(?:pendaftaran|registrasi|kompetisi|lomba|biaya|kegiatan ini)(?: [\w#&.,-]+){0,8}? ?[:(/ ]*gratis\b"
                  r"|100% ?gratis|gratis(?: atau|,)? tanpa|free registration|registration is free|no (?:entry|registration) fee", re.I)
FREE_FIRST_STEP = re.compile(r"abstrak[^.!?]{0,90}?(?:gratis|dipungut biaya)|gratis[^.!?]{0,30}?abstrak", re.I)
PRICE = r"(?:(?:rp|idr)\.? ?[1-9]\d{0,2}[.,]?\d{3}(?![.,]?\d)|\b[1-9]\d{1,2} ?k\b|(?:us|s)?\$ ?[1-9])"
PAID = re.compile(r"(?:biaya|htm|investasi|\bfee|tarif)\b[^.!?]{0,160}?" + PRICE + r"|biaya (?:pendaftaran|registrasi)\b.{0,320}?" + PRICE +
                  r"|(?:kompetisi|lomba|pendaftaran|bersifat|kegiatan)(?: ini)?[ /]{1,3}berbayar\b|(?<!tanpa )(?<!tidak )\b(?:membayar|bayar|melunasi|pembayaran|pelunasan)(?: uang)?(?: biaya)? (?:pendaftaran|registrasi|partisipasi)", re.I)
NOT_A_FEE = re.compile(r"m[ae]terai\D{0,20}(?:rp\.? ?)?10[.]?000|(?:hadiah|pembinaan|juara|tunai|beasiswa|prize)(?:(?!biaya|htm|tarif)[^!?]){0,70}?(?:rp|idr|\$)\.? ?[\d.,]+(?: ?juta)?", re.I)


def registration_fee(title, lines):
    """gratis, berbayar, or None when the page does not say it clearly or says both."""
    text = NOT_A_FEE.sub(" ", re.sub(r"\s+", " ", " ".join(lines)))
    paid = bool(PAID.search(text))
    free = bool(FREE.search(text) or re.search(r"\bgratis\b", title, re.I))
    if FREE_FIRST_STEP.search(text):
        return None
    return None if free == paid else "gratis" if free else "berbayar"
