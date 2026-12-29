#!/usr/bin/env python3
"""Regenerate src/tables.blood from the Rust whatlang 0.18.0 crate.

The language/script metadata, alphabet strings and trigram
profiles in this package are derived from the whatlang 0.18.0
crate (MIT, Copyright (c) Sergey Potapov; itself a derivative of
Franc by Titus Wormer, MIT — see ../NOTICE). This script:

1. Downloads the whatlang 0.18.0 .crate file from crates.io
   (or uses --crate-dir for an already-extracted copy).
2. Parses src/lang.rs (70 languages: variant, ISO 639-3 code,
   native name, English name), src/scripts/script.rs
   (25 scripts), src/alphabets/{latin,cyrillic}.rs (per-language
   alphabet strings) and src/trigrams/profiles.rs (51 language
   profiles of 300 trigrams each, grouped by script).
3. Writes src/tables.blood with those tables plus generated
   Lang/Script index conversion functions.

No Rust code is compiled or run; the crate sources are parsed as
text. Requires python3 and network access unless --crate-dir is
given. Run from the package root:

    python3 tools/generate_tables.py
    python3 tools/generate_tables.py --crate-dir /path/to/whatlang-0.18.0
"""

import argparse
import io
import pathlib
import re
import sys
import tarfile
import tempfile
import urllib.request

CRATE_VERSION = "0.18.0"
CRATE_URL = (
    "https://crates.io/api/v1/crates/whatlang/"
    f"{CRATE_VERSION}/download"
)

# Multi-language script groups, in the order profiles.rs lists
# them. whatlang.blood uses these group ids.
GROUPS = ["Latin", "Cyrillic", "Arabic", "Devanagari", "Hebrew"]


def blood_str(s: str) -> str:
    """Quote a string as a Blood string literal."""
    out = s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$")
    return f'"{out}"'


def parse_langs(crate: pathlib.Path):
    text = (crate / "src" / "lang.rs").read_text(encoding="utf-8")
    variants = re.findall(
        r"/// (.+?) \((.+?)\)\n\s+(\w+) = (\d+),", text)
    code_fn = re.search(r"fn lang_to_code\(lang: Lang\).*?\n\}\n",
                        text, re.S).group(0)
    codes = dict(re.findall(r'Lang::(\w+) => "(\w+)",', code_fn))
    langs = []
    for native, english, variant, index in variants:
        langs.append({
            "variant": variant,
            "index": int(index),
            "native": native,
            "english": english,
            "code": codes[variant],
        })
    langs.sort(key=lambda item: item["index"])
    if len(langs) != 70 or [x["index"] for x in langs] != list(range(70)):
        raise SystemExit(f"expected 70 languages, got {len(langs)}")
    return langs


def parse_scripts(crate: pathlib.Path):
    text = (crate / "src" / "scripts" / "script.rs").read_text(
        encoding="utf-8")
    values = re.search(r"const VALUES: \[Script; 25\] = \[(.*?)\];",
                       text, re.S).group(1)
    order = re.findall(r"Script::(\w+),", values)
    name_fn = re.search(r"pub fn name\(&self\).*?\n    \}\n", text, re.S)
    names = dict(re.findall(r'Script::(\w+) => "(\w+)",',
                            name_fn.group(0)))
    scripts = [{"variant": v, "name": names[v]} for v in order]
    if len(scripts) != 25:
        raise SystemExit(f"expected 25 scripts, got {len(scripts)}")
    return scripts


def parse_profiles(crate: pathlib.Path, lang_index):
    text = (crate / "src" / "trigrams" / "profiles.rs").read_text(
        encoding="utf-8")
    profiles = []
    group = None
    current = None
    for line in text.splitlines():
        header = re.match(r"/// Languages for script (\w+)", line)
        if header:
            group = GROUPS.index(header.group(1))
            continue
        start = re.match(r"\s*Lang::(\w+),", line)
        if start and "Trigram" not in line:
            current = {"variant": start.group(1), "group": group,
                       "trigrams": []}
            profiles.append(current)
            continue
        if "Trigram(" in line and current is not None:
            parts = re.findall(r"'((?:\\.|[^']))'", line)
            if len(parts) != 3:
                raise SystemExit(f"bad trigram line: {line!r}")
            chars = []
            for part in parts:
                if part.startswith("\\u{"):
                    chars.append(chr(int(part[3:-1], 16)))
                elif part == "\\'":
                    chars.append("'")
                elif part == "\\\\":
                    chars.append("\\")
                else:
                    chars.append(part)
            current["trigrams"].append("".join(chars))
    if len(profiles) != 51:
        raise SystemExit(f"expected 51 profiles, got {len(profiles)}")
    for profile in profiles:
        if len(profile["trigrams"]) != 300:
            raise SystemExit(
                f"{profile['variant']}: "
                f"{len(profile['trigrams'])} trigrams, expected 300")
        profile["lang_index"] = lang_index[profile["variant"]]
    return profiles


def parse_alphabets(crate: pathlib.Path, lang_index):
    alphabets = []
    for filename, list_name in [("latin.rs", "LATIN_ALPHABETS"),
                                ("cyrillic.rs", "CYRILLIC_ALPHABETS")]:
        text = (crate / "src" / "alphabets" / filename).read_text(
            encoding="utf-8")
        consts = {}
        for name, body in re.findall(
                r'const (\w+): &str =\s*((?:"[^"]*"\s*)+);', text):
            consts[name] = "".join(re.findall(r'"([^"]*)"', body))
        listing = re.search(
            rf"const {list_name}: &\[\(Lang, &str\)\] = &\[(.*?)\];",
            text, re.S).group(1)
        for variant, const_name in re.findall(
                r"\(Lang::(\w+), (\w+)\)", listing):
            alphabets.append({
                "variant": variant,
                "lang_index": lang_index[variant],
                "alphabet": consts[const_name],
            })
    if len(alphabets) != 43:
        raise SystemExit(f"expected 43 alphabets, got {len(alphabets)}")
    return alphabets


def emit_str_array(lines, name, values, per_line=1):
    lines.append(f"priv const {name}: [str; {len(values)}] = [")
    for i in range(0, len(values), per_line):
        chunk = values[i:i + per_line]
        lines.append("    " + ", ".join(blood_str(v) for v in chunk) + ",")
    lines.append("]")
    lines.append("")


def emit_u64_array(lines, name, values):
    lines.append(f"priv const {name}: [u64; {len(values)}] = [")
    row = "    "
    for value in values:
        item = f"{value}, "
        if len(row) + len(item) > 118:
            lines.append(row.rstrip())
            row = "    "
        row += item
    if row.strip():
        lines.append(row.rstrip())
    lines.append("]")
    lines.append("")


def generate(crate: pathlib.Path) -> str:
    langs = parse_langs(crate)
    scripts = parse_scripts(crate)
    lang_index = {x["variant"]: x["index"] for x in langs}
    profiles = parse_profiles(crate, lang_index)
    alphabets = parse_alphabets(crate, lang_index)

    lines = [
        "namespace whatlang",
        "",
        "// GENERATED by tools/generate_tables.py — do not edit by hand.",
        "//",
        "// Language/script metadata, alphabet strings and trigram",
        "// profiles derived from the Rust whatlang 0.18.0 crate",
        "// (MIT, Copyright (c) Sergey Potapov; a derivative of Franc",
        "// by Titus Wormer, MIT). See NOTICE. The generator parses",
        "// the crate sources as text; no Rust code is run.",
        "//",
        "// PROFILE_CHUNKS holds each language profile as 10 chunks",
        "// of 90 codepoints: 30 trigrams per chunk, 300 trigrams",
        "// per profile, most frequent first. PROFILE_GROUP is the",
        "// multi-language script group: 0 Latin, 1 Cyrillic,",
        "// 2 Arabic, 3 Devanagari, 4 Hebrew.",
        "",
    ]

    emit_str_array(lines, "LANG_CODES", [x["code"] for x in langs], 10)
    emit_str_array(lines, "LANG_NAMES", [x["native"] for x in langs], 4)
    emit_str_array(lines, "LANG_ENG_NAMES",
                   [x["english"] for x in langs], 6)
    emit_str_array(lines, "SCRIPT_NAMES", [x["name"] for x in scripts], 8)

    emit_u64_array(lines, "PROFILE_LANG_INDEX",
                   [p["lang_index"] for p in profiles])
    emit_u64_array(lines, "PROFILE_GROUP", [p["group"] for p in profiles])

    chunks = []
    for profile in profiles:
        joined = "".join(profile["trigrams"])
        if len(joined) != 900:
            raise SystemExit("profile is not 900 codepoints")
        chunks.extend(joined[i:i + 90] for i in range(0, 900, 90))
    lines.append(
        f"// {len(profiles)} profiles x 10 chunks x 30 trigrams.")
    emit_str_array(lines, "PROFILE_CHUNKS", chunks)

    emit_u64_array(lines, "ALPHABET_LANG_INDEX",
                   [a["lang_index"] for a in alphabets])
    emit_str_array(lines, "ALPHABETS",
                   [a["alphabet"] for a in alphabets])

    lines.append("priv fn lang_from_index(index: u64) -> Lang {")
    lines.append("    match index {")
    for lang in langs:
        lines.append(f"        {lang['index']} => Lang.{lang['variant']},")
    lines.append("        _ => Lang.Eng,")
    lines.append("    }")
    lines.append("}")
    lines.append("")
    lines.append("priv fn lang_index(lang: Lang) -> u64 {")
    lines.append("    match lang {")
    for lang in langs:
        lines.append(f"        Lang.{lang['variant']} => {lang['index']},")
    lines.append("    }")
    lines.append("}")
    lines.append("")
    lines.append("priv fn script_from_index(index: u64) -> Script {")
    lines.append("    match index {")
    for i, script in enumerate(scripts):
        lines.append(f"        {i} => Script.{script['variant']},")
    lines.append("        _ => Script.Latin,")
    lines.append("    }")
    lines.append("}")
    lines.append("")
    lines.append("priv fn script_index(script: Script) -> u64 {")
    lines.append("    match script {")
    for i, script in enumerate(scripts):
        lines.append(f"        Script.{script['variant']} => {i},")
    lines.append("    }")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crate-dir", type=pathlib.Path, default=None,
                        help="extracted whatlang crate directory")
    parser.add_argument(
        "--output", type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent
        / "src" / "tables.blood")
    args = parser.parse_args()

    if args.crate_dir is not None:
        text = generate(args.crate_dir)
    else:
        req = urllib.request.Request(
            CRATE_URL,
            headers={"User-Agent": "blood-whatlang table generator"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
        with tempfile.TemporaryDirectory(prefix="whatlang-crate-") as tmp:
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
                tar.extractall(tmp, filter="data")
            crate_dir = next(pathlib.Path(tmp).glob("whatlang-*"))
            text = generate(crate_dir)

    args.output.write_text(text, encoding="utf-8")
    print(f"wrote {args.output} ({len(text.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
