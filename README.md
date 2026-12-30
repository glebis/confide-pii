# CONFIDE PII Wide · 0.2.0a1 private preview

CONFIDE PII Wide is a local Python tool for people who need to review English, Russian or Ukrainian transcripts before sharing them. It reads a text transcript and proposes a draft with likely personal information (PII) replaced by labels. You can also ask for the exact character ranges and the rules that flagged them.

For example, here is a fictional line and the draft this preview produces.

```text
My name is Rose. Please email rose@example.invalid.
My name is [PERSON]. Please email [EMAIL].
```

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

**361 conversations still had at least one name exposed.** Russian accounted for 260 of the 404 control alerts. The preview matched v5.9’s wide mask boundaries and types on this set, though its reason labels changed on 95 calls.

A separate stress test focused on nicknames, repeated mentions and Russian and Ukrainian patronymics. The preview fully covered **28 of 30** positive conversations, compared with **29 of 30** for v5.9. It missed both mentions of one English nickname. That difference matters when a single surviving reference can identify someone.

These tests reuse templates and measure synthetic names only. They cannot tell you how often the tool catches other PII in real conversations or whether someone can be identified from context. A text scanner cannot recover words omitted by speech recognition. See the [acceptance report](docs/acceptance.md) for the full results and limitations.

**Local review draft only.** Compare the entire draft with the original. Check both the masks and all unmasked text before sharing. CONFIDE can miss PII and cannot guarantee anonymization. This preview is private. Do not distribute it.

## Install with an agent

Copy this prompt into Codex, Claude Code or another coding agent. Supply the private review ZIP or use an account with access to [the private preview branch](https://github.com/glebis/confide-pii/tree/preview/wide-0.2.0a1). There is no public PyPI release.

```text
Install CONFIDE PII Wide 0.2.0a1 in a new directory and fresh Python venv.
Verify my private ZIP with SHA256SUMS or clone preview/wide-0.2.0a1 from
https://github.com/glebis/confide-pii.git and follow “Build from source”
using the build commit in the branch-tip docs/acceptance.md. Check the wheel
SHA-256 against that report before installing with --no-index --no-deps.
Stop on errors. Never overwrite files, use global pip or process real PII.

Run confide-pii-build fetch ./wide-cache once. Then stay offline.
Run confide-pii-build tables ./wide-cache ./wide-data.
Pipe “My name is Rose.” to confide-pii-wide --data ./wide-data and verify
“My name is [PERSON].” Report absolute paths, command, hash, smoke result
and review limits including the missed nickname.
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

### Build from source

Use a fresh macOS or Linux workspace. After authenticating to GitHub, clone with `git clone --single-branch --branch preview/wide-0.2.0a1 https://github.com/glebis/confide-pii.git source`. In `source`, copy the **build commit** and **wheel SHA-256** from the [branch-tip acceptance report](https://github.com/glebis/confide-pii/blob/preview/wide-0.2.0a1/docs/acceptance.md) before checking out the pinned revision. Set `BUILD_COMMIT` and `WHEEL_SHA256` to those values. Use CPython 3.10 for the reproducible build. The build tools are the only packages installed from a package index.

```sh
set -eu
git checkout --detach "${BUILD_COMMIT:?missing build commit}"
test "$(git rev-parse HEAD)" = "$BUILD_COMMIT"
python3.10 -m venv .build
.build/bin/python -m pip install build==1.1.1 setuptools==68.2.2 wheel==0.45.1
SOURCE_DATE_EPOCH=1750000000 .build/bin/python -m build --wheel --no-isolation
wheel=dist/confide_pii_wide-0.2.0a1-py3-none-any.whl
.build/bin/python tests/inspect_wheel.py "$wheel"
printf '%s  %s\n' "${WHEEL_SHA256:?missing wheel hash}" "$wheel" | shasum -a 256 -c -
cd dist
```

Continue with the same isolated runtime steps below from `dist`. For the ZIP route, start in the extracted directory and verify with `shasum -a 256 -c SHA256SUMS`. Use only a trusted private copy. Match the wheel hash to the included acceptance report. Stop on any failure.

## Local installation

Use Python 3.9+ on macOS or Linux with POSIX sort. Allow at least 1 GB of temporary workspace. The private wheel has no runtime dependencies. Keep the wheel, downloaded originals and built tables local. Use a new environment and a new destination for the generated data.

```sh
python3 -m venv .wide
. .wide/bin/activate
python -m pip install --no-index --no-deps ./confide_pii_wide-0.2.0a1-py3-none-any.whl
confide-pii-build fetch ./wide-cache
confide-pii-build tables ./wide-cache ./wide-data
printf 'My name is Rose.\n' | confide-pii-wide --data ./wide-data
printf 'My name is Rose.\n' | confide-pii-wide --data ./wide-data --spans
```

Only the explicit fetch contacts dictionary hosts. It checks the pinned originals. The offline conversion takes several minutes and uses the pinned DAWG reader. Keep the sources for notices and reproducibility. For manual review, use fictional material first. Avoid sensitive shell history, logs, shared paths and captured output.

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

[CONFIDE Desktop](https://confide-app.salient.community/) · [CONFIDE-Bench](https://confide.salient.community/) · [Toolkit](https://confide.salient.community/toolkit)
