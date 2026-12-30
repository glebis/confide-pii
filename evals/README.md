# CONFIDE · Synthetic name evaluation v1

Reproduce the name coverage and false alerts reported for [CONFIDE PII Wide 0.2.0a1](https://github.com/glebis/confide-pii/releases/tag/v0.2.0a1). The scanner sees only the fictional text. Labels stay in the scorer. No recordings, production transcripts, models or prebuilt dictionaries are included.

[Project](https://github.com/glebis/confide-pii) · [Installation](https://github.com/glebis/confide-pii/blob/v0.2.0a1/README.md#manual-setup) · [CONFIDE-Bench](https://confide.salient.community/) · [Desktop](https://confide-app.salient.community/) · [Toolkit](https://confide.salient.community/toolkit)

## Reproduce

Use the released wheel, even if you cloned the current source tree. Install it and prepare the dictionaries once using the installation guide. Activate that environment and run these commands from this evaluation directory. Set `DATA` to the absolute path of the verified local tables. The scorer runs offline. The reference run used CPython 3.10.10 on macOS arm64.

```sh
set -eu
shasum -a 256 -c SHA256SUMS
python -B test_metrics.py
python -IB evaluate.py --data "${DATA:?Set DATA to the verified dictionary directory}"
```

On Linux, `sha256sum -c SHA256SUMS` also works. The scorer prints aggregate JSON and exits unsuccessfully if the counts differ from [expected.json](expected.json). It checks both sets separately. To inspect the fictional short dialogues and labels without a scanner or network, use `python3 -IB evaluate.py --generate ./fictional` with a new output directory. This writes only `calls.jsonl` and `gold.json`.

## Short dialogues

| Language | All names covered | Controls with a mask | Occurrences covered | Exposed characters | Extra masked characters |
|---|---:|---:|---:|---:|---:|
| English | 2,020 / 2,160 | 77 / 2,160 | 3,338 / 3,480 | 571 | 740 |
| Russian | 2,040 / 2,160 | 260 / 2,160 | 3,358 / 3,480 | 599 | 1,247 |
| Ukrainian | 2,059 / 2,160 | 67 / 2,160 | 3,378 / 3,480 | 442 | 812 |
| **Total** | **6,119 / 6,480** | **404 / 6,480** | **10,074 / 10,440** | **1,612** | **2,799** |

A positive dialogue passes only when every non-whitespace character of every labeled name is masked. Any mask type contributes to coverage. Of 10,440 occurrences, 366 were entirely missed and none partially masked. Only 10,015 were exact matches of both boundaries and PERSON type. One mask or several count as one alert per control. Extra characters count masked non-whitespace positions outside the labels, including those in positive cases. They do not measure harm or changes in meaning.

## Separate stress cases

| Language | All names covered | Controls with a mask | Occurrences covered | Exposed characters | Extra masked characters |
|---|---:|---:|---:|---:|---:|
| English | 8 / 10 | 0 / 10 | 18 / 21 | 13 | 16 |
| Russian | 10 / 10 | 0 / 10 | 14 / 14 | 0 | 0 |
| Ukrainian | 10 / 10 | 1 / 10 | 14 / 14 | 0 | 10 |
| **Total** | **28 / 30** | **1 / 30** | **46 / 49** | **13** | **26** |

The preview missed both mentions of one repeated English nickname. This small set targets known failure patterns. Keep the two suites separate. A successful run checks reproducibility, without certifying safety.

## How the cases were made

- [frames.json](frames.json) holds project-authored fictional dialogues, ordinary given names and ambiguous words. Each language has 18 pairs of positive and control frames, 12 openings, 36 given names and 36 control words. The Russian and Ukrainian lists also specify genitive and dative forms. No external name database is needed for generation.
- [evaluate.py](evaluate.py) uses Python’s seeded random generator with seed **5987**. Each frame yields 120 variants per class. The first name cycles through the list. A different second name is drawn even for unused slots. Some variants lose capitalization and punctuation. Labels come from marked slots before the final shuffle. Each dialogue ID uses the first 20 hex digits of its UTF-8 text digest. Offsets are half-open Unicode code point ranges.
- [stress.txt](stress.txt) contains 60 separately authored fictional examples of nicknames, repeated names and patronymics with controls. Each row has a language code, group and marked text. Brackets mark PERSON mentions and a spaced slash marks a newline. The author knew the earlier error categories. The examples were fixed before comparing the rule change.
- These materials were prepared with AI assistance as part of the project. Neither set has independent human validation. Names, openings, translations and dialogue frames recur. The 12,960 generated texts are dependent examples. Some controls are deliberately ambiguous. This exercise measures synthetic names only. It cannot establish natural speech accuracy, all-PII coverage, clinical consequences or safe disclosure.

## Reference SHA-256

| Input | Digest |
|---|---|
| Published wheel | `75d39d117b5acc22bcead19c1d3f3d476b30243027a517ae135e42b8c665bd39` |
| Generated calls | `abcc63a899db65b9846fc623bb6579ace8d7ca133b59b08292c9a31192127a10` |
| Generated labels | `4dea4de95be67d73dba32db359f1fbd2a2fbc9c3f1454af6f413b2b89cd409aa` |
| Stress fixtures | `19fb0b31bfb1c280816dc063615e9d0b83221041a0487910b37974e9b6e47282` |

The project’s [MIT license](https://github.com/glebis/confide-pii/blob/main/LICENSE) covers the evaluation code and original fictional fixtures. External scanner dictionaries retain [their own terms](https://github.com/glebis/confide-pii/blob/v0.2.0a1/THIRD_PARTY_NOTICES.md).
