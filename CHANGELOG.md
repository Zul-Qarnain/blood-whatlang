# Changelog

## 0.1.1 — 2026-12-29

### Fixed

- CI: commit the empty `package.lock` (`Lock { deps: [] }`)
  so `blood pkg fetch` succeeds for this zero-dependency
  package instead of failing with `manifest missing:
  package.lock`.
- `Detector.with_allowlist([])` now matches Rust: an empty
  allowlist allows nothing for multi-language scripts
  (`.None`), instead of behaving like `Detector.new()`.
  `Detector` gained an `allowlist_set` field to preserve
  Rust's `Option` distinction. Single-language scripts
  still answer (documented upstream quirk).
- Docs: remove the false star-gate claim from README,
  CONTRIBUTING and SKILL.md (no such check exists; starring
  is not required to merge) and fix SKILL.md's stale
  install instructions.

### Added

- `detect_reliable` / `Detector.detect_reliable`
  convenience helpers: `.None` unless confidence > 0.9,
  for routing code that must not act on a guess.
- Tests for the empty-allowlist semantics and
  reliable-only detection (25 tests total).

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
