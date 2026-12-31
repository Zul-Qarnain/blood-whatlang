# whatlang for Blood

[![CI](https://github.com/Zul-Qarnain/blood-whatlang/actions/workflows/ci.yml/badge.svg)](https://github.com/Zul-Qarnain/blood-whatlang/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blood 0.0.26](https://img.shields.io/badge/Blood-0.0.26-orange.svg)](https://blood.supply)
[![BloodPkg](https://bloodpkg.org/badge/zul-qarnain/blood-whatlang.svg)](https://bloodpkg.org/pkg/zul-qarnain/blood-whatlang/)

Fast, lightweight language identification for the
[Blood](https://blood.supply) programming language: give it a
piece of text, get back the language, the script, and a
confidence score. It detects **70 languages** across
**25 scripts**, needs no host capabilities (`caps: []`), and
makes no network calls.

This is a Blood port of the Rust crate
[whatlang](https://github.com/greyblake/whatlang-rs) 0.18.0
(MIT, by Serhii Potapov), itself a derivative of
[Franc](https://github.com/wooorm/franc) by Titus Wormer.
The algorithm and profile data follow the Rust crate:
script counting first, then Cavnar–Trenkle trigram rank
distance plus an alphabet score for scripts shared by several
languages. On a deterministic 109-text corpus (every supported
language, plus short, empty, mixed-script and romanized-Bangla
cases) this package agreed with the Rust crate on language,
script and reliability for **109/109 texts**, with confidence
matching to within 5×10⁻⁷.

> ⚠️ Blood is pre-alpha and its package ecosystem is young.
> This package pins Blood `0.0.26` and declares no
> capabilities. Expect the toolchain, not this API, to move.

## Install

```sh
blood pkg add github:Zul-Qarnain/blood-whatlang@v0.1.1 --name whatlang
blood pkg lock
```

Or from the [blood.supply registry](https://blood.supply/registry/#/zul-qarnain/whatlang):

```sh
blood pkg add zul-qarnain/whatlang
blood pkg lock
```

No caps or grants lines are needed: this package asks for nothing.

## Quick start

```blood
namespace myapp

pub fn main() {
    match whatlang.detect("আমি বাংলায় গান গাই এবং ঢাকায় থাকি।") {
        .Some(info) => {
            // info.lang       == whatlang.Lang.Ben
            // info.script     == whatlang.Script.Bengali
            // info.confidence == 1.0
            // info.is_reliable() == true
            let _ = dbg("${info.lang.eng_name()} (${info.lang.code()})")
        },
        .None => { let _ = dbg("no language detected") },
    }
}
```

Route customer messages by language:

```blood
match whatlang.detect(message) {
    .Some(info) => {
        if info.lang == whatlang.Lang.Ben {
            // reply in Bangla
        } else if info.lang == whatlang.Lang.Eng {
            // reply in English
        }
    },
    .None => { /* ask the customer */ },
}
```

Restrict answers to the languages your team speaks:

```blood
let detector = whatlang.Detector.with_allowlist(
    [whatlang.Lang.Ben, whatlang.Lang.Eng])
let lang = detector.detect_lang("There is no reason not to learn Esperanto.")
// lang == .Some(whatlang.Lang.Eng)
```

Run the bundled example (fake messages, Bangla/English
routing, full API tour):

```sh
blood run whatlang.examples.detect_messages.main
```

## API

| Function | Returns | Notes |
| --- | --- | --- |
| `whatlang.detect(text)` | `Option<Info>` | Language, script, confidence. |
| `whatlang.detect_reliable(text)` | `Option<Info>` | `.None` unless confidence > 0.9 (convenience, not in Rust). |
| `detector.detect_reliable(text)` | `Option<Info>` | Filtered, reliable-only. |
| `whatlang.detect_lang(text)` | `Option<Lang>` | Language only. |
| `whatlang.detect_script(text)` | `Option<Script>` | Script only. |
| `whatlang.Detector.new()` | `Detector` | No filtering. |
| `whatlang.Detector.with_allowlist(langs)` | `Detector` | Only these languages. |
| `whatlang.Detector.with_denylist(langs)` | `Detector` | Never these languages. |
| `detector.detect(text)` | `Option<Info>` | Filtered detection. |
| `detector.detect_lang(text)` | `Option<Lang>` | Filtered language only. |
| `detector.detect_script(text)` | `Option<Script>` | Script is never filtered. |
| `info.is_reliable()` | `bool` | `confidence > 0.9`, as in Rust. |
| `lang.code()` | `str` | ISO 639-3 code, e.g. `"ben"`. |
| `lang.name()` | `str` | Native name, e.g. `"বাংলা"`. |
| `lang.eng_name()` | `str` | English name, e.g. `"Bengali"`. |
| `whatlang.Lang.from_code(code)` | `Option<Lang>` | Case-insensitive. |
| `whatlang.Lang.all()` | `Vec<Lang>` | All 70 languages. |
| `script.name()` | `str` | E.g. `"Bengali"`. |
| `whatlang.Script.from_name(name)` | `Option<Script>` | Case/space-insensitive. |
| `whatlang.Script.all()` | `Vec<Script>` | All 25 scripts. |
| `script.langs()` | `Vec<Lang>` | Languages written in the script. |

`Info` is a plain struct with public fields `lang`, `script`
and `confidence` (0.0–1.0). Empty, numbers-only,
punctuation-only or emoji-only text returns `.None`.

### Languages (70)

Esperanto `epo`, English `eng`, Russian `rus`, Mandarin
Chinese `cmn`, Spanish `spa`, Portuguese `por`, Italian
`ita`, Bengali `ben`, French `fra`, German `deu`, Ukrainian
`ukr`, Japanese `jpn`, Arabic `ara`, Hindi `hin`, Turkish
`tur`, Hebrew `heb`, Yiddish `yid`, Polish `pol`, Amharic
`amh`, Javanese `jav`, Korean `kor`, Bokmål `nob`, Danish
`dan`, Swedish `swe`, Finnish `fin`, Dutch `nld`, Hungarian
`hun`, Czech `ces`, Greek `ell`, Bulgarian `bul`, Belarusian
`bel`, Marathi `mar`, Kannada `kan`, Romanian `ron`,
Slovene `slv`, Croatian `hrv`, Serbian `srp`, Macedonian
`mkd`, Lithuanian `lit`, Latvian `lav`, Estonian `est`,
Tamil `tam`, Vietnamese `vie`, Urdu `urd`, Gujarati `guj`,
Uzbek `uzb`, Punjabi `pan`, Azerbaijani `aze`, Indonesian
`ind`, Telugu `tel`, Persian `pes`, Malayalam `mal`, Oriya
`ori`, Burmese `mya`, Sinhala `sin`, Nepali `nep`, Khmer
`khm`, Turkmen `tuk`, Akan `aka`, Zulu `zul`, Shona `sna`,
Afrikaans `afr`, Latin `lat`, Slovak `slk`, Catalan `cat`,
Tagalog `tgl`, Armenian `hye`, Welsh `cym`, plus Georgian
`kat` and Thai `tha`.

### Scripts (25)

Arabic, Armenian, Bengali, Cyrillic, Devanagari, Ethiopic,
Georgian, Greek, Gujarati, Gurmukhi, Hangul, Hebrew,
Hiragana, Kannada, Katakana, Khmer, Latin, Malayalam,
Mandarin, Myanmar, Oriya, Sinhala, Tamil, Telugu, Thai.

## Bangla, honestly

Bangla written in Bengali script is detected perfectly:
Bengali script maps to exactly one language, so even a
single word (`ঢাকা`) returns `Lang.Ben` with confidence 1.0.

**Romanized Bangla** (Bangla in Latin letters, e.g.
`ami tomake bhalobashi, tumi kemon acho?`) is **not**
detected as Bangla — upstream whatlang has no romanized
profile, and this port faithfully reproduces that. Measured
behaviour: one sample sentence came back as Uzbek with
confidence 1.0, another as Zulu with low confidence, a short
shopping message as Italian with confidence 0.01. If your
users write romanized Bangla, do not route on this package
alone; ask, or add your own keyword check first.

## Honest limits

- **Short text is unreliable.** `hello` detects as Danish,
  `hi` as Zulu, `a` as Hungarian — all with low confidence,
  exactly as in Rust. Always check `info.is_reliable()` (or
  your own confidence threshold) before acting, especially
  under a sentence.
- **Empty allowlist allows nothing.** As in Rust (where the
  allowlist is an `Option`), `Detector.with_allowlist([])`
  returns `.None` for multi-language scripts, unlike
  `Detector.new()`. Single-language scripts still answer
  (next bullet).
- **Filtering quirks are upstream's.** A text whose script
  has a single language (Bengali, Hangul, Greek, …) answers
  that language even if you denied it or allowlisted others.
  Multi-language scripts and Mandarin/Japanese do respect
  the filter; filtering out every candidate returns `.None`.
  Mandarin denied answers Japanese even if Japanese is also
  denied.
- **Exact score ties** are unspecified upstream (unstable
  sorts). This port breaks ties deterministically by the
  script's language order, so a tied text could in principle
  differ from a given Rust build. No tie appeared in the
  109-text corpus.
- **Lowercasing** covers Latin, Cyrillic, Greek, Armenian,
  Georgian and fullwidth letters (including Turkish `İ`),
  which covers every multi-language script. Exotic
  case-foldings outside those ranges are not folded; they do
  not affect any supported language's profile.
- **Not ported:** the Rust crate's optional `serde`,
  `enum-map` and `arbitrary` integrations and its dev-only
  method/options API. The detection API is complete.
- A heavier alternative exists: `lingua-blood` (a Blood port
  of lingua-rs, 76 languages) is already on GitHub. whatlang
  is the small, fast option — 51 trigram profiles, no
  capability needs — and this package exists so Blood has
  both choices, like Rust does.

## How it works

1. Count characters per script using the same Unicode ranges
   as the Rust crate; the majority script wins. No letters
   means `.None`.
2. Single-language scripts answer directly with confidence
   1.0. Mandarin text is split from Japanese by the kana
   share, exactly as upstream.
3. For Latin (37 languages), Cyrillic (6), Arabic (3),
   Devanagari (3) and Hebrew (2), each candidate language is
   scored by combining an alphabet score with a trigram
   rank-distance score against its 300-trigram profile
   (Cavnar & Trenkle), then confidence is derived from the
   top two scores.

The profile, alphabet and metadata tables in
`src/tables.blood` are generated from the whatlang 0.18.0
crate by `tools/generate_tables.py`; do not edit them by
hand.

## Develop

```sh
blood check    # type/capability check
blood lint     # 0 findings
blood test     # 25 tests
blood run whatlang.examples.detect_messages.main
python3 tools/generate_tables.py   # regenerate src/tables.blood
```

## Contributing

Issues and pull requests are welcome. Starring the
repository is appreciated and helps discovery, but it is
not required to contribute or merge. Please keep English
docs and comments, clearly fake example data, the full
check suite above green, and behaviour matched against the
Rust crate (say in the PR which Rust vectors you ran). See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE). This package is a port of
whatlang (MIT, Serhii Potapov), a derivative of Franc (MIT,
Titus Wormer); see [NOTICE](NOTICE) for attribution.
