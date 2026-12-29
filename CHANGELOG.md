# Changelog

## 0.1.0 — 2026-12-29

First release. Pilot #6 of the Rust to Blood series: a Blood
port of the Rust crate whatlang 0.18.0 (MIT, Serhii Potapov;
derivative of Franc by Titus Wormer).

- `detect`, `detect_lang`, `detect_script` returning
  `Option<Info>` with language, script, confidence and
  `is_reliable()` (confidence > 0.9).
- `Detector` with allowlist/denylist filtering, including
  upstream's single-language-script filter quirk.
- All 70 languages (`Lang` with ISO 639-3 `code()`, native
  `name()`, `eng_name()`, `from_code`, `all`) and all
  25 scripts (`Script` with `name()`, `from_name`, `all`,
  `langs()`).
- Script counting, Mandarin/Japanese kana-share split, and
  combined alphabet + Cavnar–Trenkle trigram scoring with
  51 generated 300-trigram profiles
  (`tools/generate_tables.py`).
- Bangla in Bengali script detects as Bengali with
  confidence 1.0; romanized Bangla behaviour documented
  honestly in the README (it is not detected as Bangla,
  matching upstream).
- Verified against the Rust crate on a 109-text corpus:
  109/109 agreement on language, script and reliability.
- 23 tests, runnable routing example, `caps: []`, Blood
  0.0.26.
