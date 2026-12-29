# Contributing to whatlang for Blood

Thanks for helping grow the Blood ecosystem. This package is
part of the Rust to Blood series: faithful Blood ports of
well-known Rust crates, one at a time.

## Star first

Please **star this repository before opening a pull
request**. The star gate blocks merging PRs from accounts
that have not starred — your PR will sit unmergeable until
you do. Starring is also how this series measures which
ports the community actually wants.

## Ground rules

- **Match the Rust crate.** Behaviour, edge cases and quirks
  follow whatlang 0.18.0. If you change detection results,
  say in the PR which Rust vectors or corpus texts you ran
  and how agreement moved. A deliberate divergence needs a
  documented reason in the README's honest-limits section.
- **English only** in code, comments, docs, tests and
  examples. Sample texts in other languages are welcome as
  test data.
- **Fake data only.** Example messages, names and numbers
  must be clearly invented. Never commit a real phone
  number, address, or customer text.
- **Generated tables stay generated.** `src/tables.blood`
  comes from `tools/generate_tables.py`; change the
  generator, regenerate, and commit both.
- **Keep the pin.** Blood `0.0.26`, `caps: []`. A toolchain
  bump is its own PR with the full suite green.
- **Attribution stays.** whatlang (Serhii Potapov) and Franc
  (Titus Wormer) are credited in NOTICE and the README;
  keep it that way.

## Before you push

```sh
blood check
blood lint     # must be 0 findings
blood test     # all tests pass
blood run whatlang.examples.detect_messages.main
```

Add a test for every behaviour change, and a CHANGELOG entry
under an Unreleased heading.

## Scope

One package, one crate. New language profiles, a different
algorithm, or romanized-Bangla support are interesting ideas
but change what this package is; open an issue first so we
can decide together instead of surprising reviewers.
