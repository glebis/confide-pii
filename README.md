# CONFIDE PII Wide · 0.2.0a1 private preview

**Local review draft only.** Synthetic names only. On 6,480 positives, 6,119 had every labeled name covered. There were 404 alerts on 6,480 no-target controls. The separately authored stress set scored 28/30 against v5.9’s 29/30. A repeated English nickname was missed twice. This scanner misses PII and cannot guarantee anonymization. **Review the original and every unmasked passage before sharing.** No public release or distribution is authorized.

## Install with an agent

Copy this prompt into Codex, Claude Code or another coding agent. Supply the private review ZIP or use an account with access to [the private preview branch](https://github.com/glebis/confide-pii/tree/preview/wide-0.2.0a1). There is no public PyPI release.

```text
Install CONFIDE PII Wide 0.2.0a1 in a new private directory and fresh Python
venv. Never overwrite files, use global pip, or use real PII. If I supplied
the private ZIP, verify SHA256SUMS after unpacking. Otherwise clone only
branch preview/wide-0.2.0a1 of https://github.com/glebis/confide-pii.git
with my existing access. Read docs/acceptance.md at the branch tip, save
the build commit and wheel SHA-256, then check out that exact commit and
follow “Build from source” below. Verify the wheel SHA-256 against the
acceptance report before installing with --no-index --no-deps. Stop on
missing access, a checksum mismatch or any error.

Run confide-pii-build fetch ./wide-cache once to fetch pinned dictionaries.
Then work offline. Run confide-pii-build tables ./wide-cache ./wide-data.
Pipe only “My name is Rose.” to confide-pii-wide --data ./wide-data and
check stdout is “My name is [PERSON].” Never use the network when scanning.
Show the absolute install and data paths, reusable command, verified hash,
smoke result and review limitations, including the missed nickname.
```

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

Continue with the same isolated runtime steps below from `dist`. For the ZIP route, start in the extracted directory and verify with `shasum -a 256 -c SHA256SUMS`. Use only a trusted private copy. Stop on any failure.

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

Only the explicit fetch contacts upstream hosts. It checks the pinned originals. The offline conversion takes several minutes and uses the pinned DAWG reader. Keep the sources for notices and reproducibility. In a source checkout, build the wheel with `python -m build --wheel --no-isolation` using installed setuptools and wheel. For manual review, use fictional material first. Avoid sensitive shell history, logs, shared paths and captured output.

The first scan produces `My name is [PERSON].` on stdout. Warnings go to stderr. Input is one UTF-8 document on stdin. The optional JSON spans use half-open Unicode code-point offsets. Both routes are wide only. Missing or corrupt required data stops initialization. Once loaded, the in-memory snapshot is reused. There is no runtime network connection or telemetry.

```python
from confide_pii_wide import Review
review = Review("./wide-data")
draft = review.draft("My name is Rose.")
spans = review.spans("My name is Rose.")
```

## Scope and compatibility

This distinct preview uses independently generated patronymic candidates and a contextual repeat rule. It omits the held provider and genealogy compilations. The paired short test preserved typed boundaries in wide mode, but 103 PERSON reasons changed on 95 calls (62 EN, 33 RU). Reason strings including paired-roles can change. Do not use them as stable identifiers. The new stress cases exposed an actual loss of coverage. The scanner cannot recover omitted speech or certify natural-language privacy. Check [acceptance](docs/acceptance.md), [provenance](docs/preview.md) and [data notices](src/confide_pii_build/NOTICES.md). MIT applies to original code. Keep every license with local data.

Данные: НЭН — сервис «Имена», [n-e-n.ru/imena](https://n-e-n.ru/imena/).

[CONFIDE Desktop](https://confide-app.salient.community/) · [CONFIDE-Bench](https://confide.salient.community/) · [Toolkit](https://confide.salient.community/toolkit)
