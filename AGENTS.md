# Agent rules: Lomba Tracker
Read first: README.md, TASKS.md, DECISIONS.md.
- Run `python scripts/normalize.py` and `python -m unittest discover tests` before every commit.
- Add one contest in data/manual.json (format in README.md).
- Fix one contest in data/overrides.json. Fix a pattern in scripts/ and add a test for it.
- Do not scrape drivendata.org, informasilomba.com, luarkampus.id or Instagram.
- Do not store raw pages, posters, article text or phone numbers.
- Ask the owner before adding a source, a token, a domain or a paid service.
- After changing the page, run `python tests/tampilan.py`. New text needs an English version in site/en.js.
- Use the tokens in DESIGN.md. Do not write loose colours or spacing.
- Never use em dashes or en dashes in anything visitors read.
