# CONFIDE PII

[![Builder checks](https://github.com/glebis/confide-pii/actions/workflows/ci.yml/badge.svg)](https://github.com/glebis/confide-pii/actions/workflows/ci.yml)

A local dictionary builder for the standalone English, Russian and Ukrainian CONFIDE scanner. The planned scanner finds sensitive spans in text and can propose a masked draft for human review.

**This checkout builds selected dictionaries only.** It does not install the detector. The original v5.9 scanner embeds multiple data sources in one file. The [source review](docs/source-decisions.md) explains why the builder excludes Faker and the nickname CSV. The [release checklist](docs/release.md) identifies what is missing. No scanner, models, prebuilt lexicons or private examples are bundled.

## Build local dictionaries

Use Python 3.9+ with POSIX sort and a writable temporary workspace on macOS or Linux. The builder uses the standard library plus a checksum-pinned Python reader loaded directly from a wheel during the Russian build. Installing the project can require build tools. Only the explicit fetch step downloads dictionary inputs. Read the [terms and credits](src/confide_pii_build/NOTICES.md) before fetching.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
work=$(mktemp -d)
confide-pii-build fetch "$work/cache"
confide-pii-build tables "$work/cache" "$work/tables"
```

Use a new output directory for each build. The offline step checks every input before conversion. It writes separate English, Russian, Ukrainian, UniMorph, НЭН, Stopwords ISO, Mimesis and Census data, notices and checksums. Keep the original cache for source access. Never commit generated files or upload them to CI. See [how reproducibility is checked](docs/build.md).

```sh
confide-pii-build release-check
```

Exit status 2 currently means distribution is blocked. The command lists the missing decisions. Installing the builder cannot bypass them.

## Using a separately supplied review wheel

These commands require the exact private scanner candidate, which is absent here. Use a separate virtual environment. Check the wheel against the supplier's SHA-256 before installation.

```sh
python3 -m venv .scanner
.scanner/bin/python -m pip install --no-index --no-deps ./confide_pii-5.9.0rc1-py3-none-any.whl
printf 'My name is Rose.\n' | .scanner/bin/confide-pii
printf 'My name is Rose.\n' | .scanner/bin/confide-pii --wide --redact
```

Bare CLI input is a single UTF-8 document on standard input. The output is JSON spans with start, end, kind and rule. Offsets are zero-based Python Unicode code points with an exclusive end. Wide mode adds lower-evidence names. The tested masked-draft route is `--wide --redact`. The second command prints `My name is [PERSON].`

```python
from confide_pii.confide import detect, redact

text = "My name is Rose."
spans = detect(text)
draft = redact(text, wide=True)
```

**Read the complete draft alongside the original before sharing.** Names, contacts, indirect clues and other sensitive details can remain visible. Ordinary words may be masked. Transcription omissions cannot be recovered. Protect input, output, terminal history and logs. No anonymity or regulatory compliance is guaranteed. See [name benchmarks and limitations](docs/benchmarks.md).

## Other CONFIDE projects

- [CONFIDE Desktop for Mac](https://confide-app.salient.community/) offers side-by-side review. See [release notes and checksums](https://github.com/glebis/confide/releases/tag/v0.1.0).
- [CONFIDE-Bench](https://confide.salient.community/) measures de-identification on synthetic material. The [public source repository](https://github.com/glebis/confide) includes the evaluation tools.
- [The CONFIDE toolkit](https://confide.salient.community/toolkit) covers the local anonymizer, companion skills and CONFIDE-Red.

## License

[MIT](LICENSE) covers the original code in this repository. Upstream data and adapted tables retain separate terms. See [third-party notices](THIRD_PARTY_NOTICES.md). Данные: НЭН — сервис «Имена», [n-e-n.ru/imena](https://n-e-n.ru/imena/).

## More from Gleb

- [Gleb Kalinin](https://glebkalinin.com/) writes about creativity and technology.
- [pos](https://github.com/glebis/pos) organizes terminal work across cmux and tmux.
- [Claude skills](https://github.com/glebis/claude-skills) collects reusable workflows.
