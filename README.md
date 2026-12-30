# CONFIDE PII Wide · 0.2.0a1 private preview

**Local review draft only.** Synthetic names only. On 6,480 positives, 6,119 had every labeled name covered. There were 404 alerts on 6,480 no-target controls. The separately authored stress set scored 28/30 against v5.9’s 29/30. A repeated English nickname was missed twice. This scanner misses PII and cannot guarantee anonymization. **Review the original and every unmasked passage before sharing.** No public release or distribution is authorized.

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
