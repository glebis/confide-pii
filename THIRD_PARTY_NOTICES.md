# Source and licensing register

The [MIT license](LICENSE) covers original code. This repository contains transformation code, pins and notices. The data must remain separately identified. [Active source notices](src/confide_pii_build/NOTICES.md) accompany local builds. [The lock file](src/confide_pii_build/sources.json) records exact URLs, checksums, attribution, output hashes and blocked sources. The builder never executes downloaded dictionary content. It uses the pinned MIT DAWG reader as code in an isolated interpreter.

## Enabled for local preparation

| Material | Evidence and action |
|---|---|
| LibreOffice Ukrainian Hunspell | [The file notice at the pinned revision](https://github.com/LibreOffice/dictionaries/blob/79195b017e6d70151337856c59e7d13d311d6630/uk_UA/README_uk_UA.txt) specifies MPL 1.1. Preserve the affixes, stems, attribution and full license. Derived spelling, agreement and declension tables stay separate. Do not substitute the current dict_uk database. |
| WordNet 3.0 | [The original terms](https://wordnet.princeton.edu/license-and-commercial-use) allow modification subject to preservation of the copyright, license and disclaimer on copies and associated documentation, and restrict use of the institution's name in publicity. The pinned [archive](https://github.com/nltk/nltk_data/blob/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora/wordnet.zip) supplies the complete, separately hash-checked license. Keep it with derived English data. |
| OpenCorpora | The [versioned distribution](https://pypi.org/project/pymorphy3-dicts-ru/2.4.417150.4580142/) distinguishes Python code under MIT from the data linked to [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Preserve the adaptation credit and ShareAlike terms. The [DAWG2-Python 0.9.0 reader](https://pypi.org/project/DAWG2-Python/0.9.0/) has a separate MIT license. |
| UniMorph | The [Russian](https://github.com/unimorph/rus/blob/50dcabfd0a04bd4d187ffb0d5cdd54af94863dec/README.md), [English](https://github.com/unimorph/eng/blob/66e0e9e8e2dcd196da081a25a48e5c1fe3d8b49b/README.md) and [Ukrainian](https://github.com/unimorph/ukr/blob/d7d0284e926b7d4947c52aaafd1d7f8a40a2dec0/README.md) repositories identify CC BY-SA 3.0. The Ukrainian build accepts only the plain Wiktionary file. VESUM is separately CC BY-NC-SA 4.0 and excluded. |
| НЭН | [CC BY 4.0 and attribution instructions](https://github.com/mdanina/nen-imena-dataset/blob/38b3cad3aa123326be8bb97b0e9a3c0e5c7f54e6/LICENSE). Данные: НЭН — сервис «Имена», [n-e-n.ru/imena](https://n-e-n.ru/imena/). Preserve the active link online and identify selection, normalization and deduplication. |
| Stopwords ISO | Gene Diaz's 2020 MIT compilation. Preserve the full license, credits and Ukrainian lineage note. |
| Mimesis 18.0.0 | Preserve Isaak Uchakaev's MIT license. Only static names and surnames are projected. |
| 2020 Census first and last names | Credit the U.S. Census Bureau. Selected spellings and rank membership only. |

## Disabled pending review

The [source decisions](docs/source-decisions.md) document all six inputs, with direct evidence, license links and proposed credits. See [provider and language evidence](docs/lineage.md) for the exact files. The two remaining holds concern specific Faker 37.12.0 provider credits under the package's MIT grant and CAAGRI's source compilation behind the Apache-2.0 nickname CSV. Neither input is fetched. No distribution of combined tables is approved.
