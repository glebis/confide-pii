# <img src="docs/mark.svg" width="36" height="36" alt=""> CONFIDE PII Wide

**Experimental preview · 0.2.0a1**  ·  Python 3.9+  ·  macOS and Linux  ·  [MIT code](LICENSE)  ·  [Data terms](THIRD_PARTY_NOTICES.md)

**Find likely personal information in a transcript and make a masked draft for human review.** CONFIDE runs locally on English, Russian and Ukrainian text. It can also show the character ranges and rules behind each proposed mask.

[CONFIDE Desktop](https://confide-app.salient.community/) · [CONFIDE-Bench](https://confide.salient.community/) · [Toolkit](https://confide.salient.community/toolkit)

By [Gleb Kalinin](https://glebkalinin.com/) · [Work with me](https://glebkalinin.com/#consulting) · [Buy me a coffee](https://ko-fi.com/kalinin)

[Results](#what-the-tests-show) · [Reproduce](evals/README.md) · [Install with an agent](#install-with-an-agent) · [Manual setup](#manual-setup) · [Report a problem](#help-and-feedback)

**Fictional input**

```text
My name is Rose. Please email rose@example.invalid.
```

**Review draft**

```text
My name is [PERSON]. Please email [EMAIL].
```

> [!WARNING]
> Names and other identifiers can remain visible. Compare the entire draft, including unmasked text, with the original before sharing. CONFIDE cannot guarantee anonymization.

## Why transcripts are hard to mask

An email address has a recognizable shape. A name can look exactly like an ordinary word. In “Rose called me,” Rose probably refers to a person. In “the price rose,” the same letters describe a change. Transcription can remove the capital letter and punctuation that help distinguish the two. A speaker may introduce someone by their full name, switch to a nickname, or use a different grammatical form later. Masking the introduction still leaves the person identifiable if a later mention slips through.

CONFIDE uses dictionaries, spelling patterns and grammatical context to propose masks across a conversation. **Wide mode** also flags mentions with weaker evidence, giving the reviewer more to check. That choice can hide ordinary words as well as names. The scanner runs offline after a one-time dictionary setup. It sends no transcript to a remote model.

## What the tests show

We tested the preview on 12,960 short fictional conversations. Half contained labeled names. We counted a conversation as fully covered only if the scanner masked every non-space character of every labeled name. The other half were controls with no target names. Any mask counted as an alert on a control.

| Language | Conversations with every name covered | Controls with an alert |
|---|---:|---:|
| English | 2,020 / 2,160 | 77 / 2,160 |
| Russian | 2,040 / 2,160 | 260 / 2,160 |
| Ukrainian | 2,059 / 2,160 | 67 / 2,160 |
| **Combined** | **6,119 / 6,480 (94.43%)** | **404 / 6,480 (6.23%)** |

**361 conversations still had at least part of a name exposed.** Russian accounted for 260 of the 404 control alerts. The preview matched v5.9’s wide mask boundaries and types on this set, though its reason labels changed on 95 calls.

A separate stress test focused on nicknames, repeated mentions and Russian and Ukrainian patronymics. The preview fully covered **28 of 30** positive conversations, compared with **29 of 30** for v5.9. It missed both mentions of one English nickname. That difference matters when a single surviving reference can identify someone.

These tests reuse templates and measure synthetic names only. They cannot tell you how often the tool catches other PII in real conversations or whether someone can be identified from context. A text scanner cannot recover words omitted by speech recognition. See the [acceptance report](docs/acceptance.md) for the full results and limitations.

**[Reproduce the results](evals/README.md)** with the seeded generator, scorer and 60 separate stress cases. The evaluation companion runs offline against the released wheel. It includes fictional examples only.

## Install with an agent

Copy this into Codex, Claude Code or another coding agent. It needs only the [GitHub release](https://github.com/glebis/confide-pii/releases/tag/v0.2.0a1) or a trusted source checkout. There is no PyPI release.

```text
Install glebis/confide-pii v0.2.0a1 in a new directory and fresh Python venv.
Follow the README. Verify the release wheel with SHA256SUMS or build from
the pinned source and check the wheel against docs/acceptance.md. Install
with --no-index --no-deps. Stop on errors. No global pip or overwrites.
Run confide-pii-build fetch ./wide-cache once. Then stay offline.
Run confide-pii-build tables ./wide-cache ./wide-data.
Use fictional text only. Pipe “My name is Rose.” to confide-pii-wide
--data ./wide-data and verify “My name is [PERSON].” Report absolute paths,
command, hash, smoke result and review limits including the missed nickname.
```

### Data sources (downloaded by the builder)

The builder handles the whole list. Neither you nor your agent needs to find or download individual files. `fetch` downloads and verifies the pinned inputs once. `tables` builds the local dictionaries offline.

- LibreOffice Ukrainian Hunspell spelling dictionary
- Princeton WordNet 3.0 for English
- OpenCorpora Russian dictionary via `pymorphy3-dicts-ru`
- UniMorph word forms for English, Russian and Ukrainian
- НЭН «Имена» names and short forms
- Stopwords ISO for English, Russian and Ukrainian
- Mimesis 18.0.0 given names and surnames
- U.S. Census Bureau 2020 first and last name lists
- DAWG2-Python 0.9.0, a build-only reader for the Russian dictionary

This preview excludes Faker and the CAAGRI-derived Nicknames collection. See the [source manifest](src/confide_pii_build/sources.json) for pinned URLs and SHA-256 hashes and the [data notices](src/confide_pii_build/NOTICES.md) for credits, licenses and transformations.

## Manual setup

Use Python 3.9+ on macOS or Linux with POSIX sort. Allow at least 1 GB of temporary workspace. The wheel has no runtime dependencies. Keep downloaded originals and built tables local. Start in an empty directory and choose one installation route.

### Use the wheel

Download `confide_pii_wide-0.2.0a1-py3-none-any.whl` and `SHA256SUMS` from [v0.2.0a1](https://github.com/glebis/confide-pii/releases/tag/v0.2.0a1). Verify the wheel before installation. Stop if verification fails. On Linux, use `sha256sum -c -` if `shasum` is unavailable.

```sh
set -eu
grep '  confide_pii_wide-0\.2\.0a1-py3-none-any\.whl$' SHA256SUMS | shasum -a 256 -c -
```

### Build from source

Use the extracted source ZIP or clone the [repository](https://github.com/glebis/confide-pii) at tag `v0.2.0a1` with `git clone --branch v0.2.0a1 --single-branch https://github.com/glebis/confide-pii.git source`. Start at the tagged source root. The current development README changes the wheel metadata, so use the exact tag for checksum verification. Use CPython 3.10 and a fresh source tree with standard 0644 file permissions to reproduce the wheel. This step installs build tools from a package index.

```sh
set -eu
python3.10 -m venv .build
.build/bin/python -m pip install build==1.1.1 setuptools==68.2.2 wheel==0.45.1
(umask 022 && SOURCE_DATE_EPOCH=1750000000 .build/bin/python -m build --wheel --no-isolation)
wheel=dist/confide_pii_wide-0.2.0a1-py3-none-any.whl
.build/bin/python tests/inspect_wheel.py "$wheel"
.build/bin/python - "$wheel" <<'PYTHON'
from pathlib import Path
import hashlib, re, sys
expected = re.search(r"Wheel SHA-256\s*`([a-f0-9]{64})`", Path("docs/acceptance.md").read_text())
if not expected or hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != expected[1]:
    raise SystemExit("Wheel checksum mismatch")
print("Verified wheel SHA-256")
PYTHON
cd dist
```

### Install and run

From the directory containing the verified wheel, create a separate runtime environment. Only the explicit `fetch` step contacts dictionary hosts. The offline conversion takes several minutes. If you used an earlier private build, create a fresh data directory for the updated notices.

```sh
python3 -m venv .wide
. .wide/bin/activate
python -m pip install --no-index --no-deps ./confide_pii_wide-0.2.0a1-py3-none-any.whl
confide-pii-build fetch ./wide-cache
confide-pii-build tables ./wide-cache ./wide-data
printf 'My name is Rose.\n' | confide-pii-wide --data ./wide-data
printf 'My name is Rose.\n' | confide-pii-wide --data ./wide-data --spans
```

Keep the sources for notices and reproducibility. For manual review, use fictional material first. Avoid sensitive shell history, logs, shared paths and captured output.

The first scan produces `My name is [PERSON].` on stdout. Warnings go to stderr. Input is one UTF-8 document on stdin. The optional JSON spans use half-open Unicode code-point offsets. Both routes are wide only. Missing or corrupt required data stops initialization. Once loaded, the in-memory snapshot is reused. There is no runtime network connection or telemetry.

```python
from confide_pii_wide import Review
review = Review("./wide-data")
draft = review.draft("My name is Rose.")
spans = review.spans("My name is Rose.")
```

## Scope and compatibility

This preview uses independently generated patronymic candidates and a contextual repeat rule. It omits two source collections whose reuse terms need further review. On the short benchmark, 103 PERSON labels changed their explanation across 62 English and 33 Russian calls. Treat reason strings such as `paired-roles` as diagnostics that can change between versions. Check [acceptance](docs/acceptance.md), [provenance](docs/preview.md) and [data notices](src/confide_pii_build/NOTICES.md). MIT applies to original code. Keep every license with local data.

Данные: НЭН — сервис «Имена», [n-e-n.ru/imena](https://n-e-n.ru/imena/).

## Help and feedback

[Open an issue](https://github.com/glebis/confide-pii/issues) with the version and a fictional example. Never post a real transcript or identifying details. Follow the [security policy](SECURITY.md) for sensitive reports. See [contributing](CONTRIBUTING.md) and the [changelog](CHANGELOG.md).

## More from CONFIDE

[CONFIDE on GitHub](https://github.com/glebis/confide) · [CONFIDE Desktop](https://confide-app.salient.community/) · [CONFIDE-Bench](https://confide.salient.community/) · [Toolkit](https://confide.salient.community/toolkit)
