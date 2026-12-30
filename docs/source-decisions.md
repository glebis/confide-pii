# Six source decisions for CONFIDE PII v5.9

**Four local recipes enabled. Two held. No approval to distribute data or a scanner.** The [lock](../src/confide_pii_build/sources.json) identifies the exact archive URLs and SHA-256 values. All six matched. The [evidence tables](lineage.md) cover every reviewed provider and raw stopword file. Confidence describes the evidence for the stated action. This engineering review does not establish legal rights in every jurisdiction.

| Input | Primary evidence | Action and confidence |
|---|---|---|
| [Stopwords ISO](https://github.com/stopwords-iso/stopwords-iso/blob/6e8e9a2d1c019ad2a885bcbe157628dea624dfb6/stopwords-iso.json) | Gene Diaz [MIT](https://github.com/stopwords-iso/stopwords-iso/blob/6e8e9a2d1c019ad2a885bcbe157628dea624dfb6/LICENSE) and [credits](https://github.com/stopwords-iso/stopwords-iso/blob/6e8e9a2d1c019ad2a885bcbe157628dea624dfb6/CREDITS.md) | Enable the three normalized lists locally. High for the compilation grant, medium for prior lineage. |
| [Mimesis 18.0.0](https://pypi.org/project/mimesis/18.0.0/) | Isaak Uchakaev [MIT](https://github.com/lk-geimfari/mimesis/blob/v18.0.0/LICENSE) in the wheel, no competing dataset terms found | Enable local JSON projection. High for package terms, medium for underlying sources. |
| Census [first names by sex](https://www2.census.gov/topics/genealogy/2020surnames/Names2020_FirstNames_Sex.xlsx) | Bureau workbook, 53,615 rows | Enable local spelling and rank membership extraction. High for US official statistics. |
| Census [last names by race and Hispanic origin](https://www2.census.gov/topics/genealogy/2020surnames/Names2020_LastNames_RaceHispanic.xlsx) | Bureau workbook, 156,621 rows | Same decision, independently inspected. High for US official statistics. |
| [Faker 37.12.0](https://pypi.org/project/Faker/37.12.0/) | Daniele Faraglia [MIT](https://github.com/joke2k/faker/blob/v37.12.0/LICENSE.txt), specific provider credits point to additional conditions | Hold the exact mix. High for the citations, unresolved applicability to the extracted subset. |
| [Carlton Northern and contributors](https://github.com/carltonnorthern/nicknames/blob/ed160b3af2d17e1af8ebd570f10a10e4dade4ff4/names.csv) | [Apache 2.0](https://github.com/carltonnorthern/nicknames/blob/ed160b3af2d17e1af8ebd570f10a10e4dade4ff4/License.txt) and an explicit mining credit | Hold the CSV. High for the genealogy source, unresolved permission for the compilation. |

The [installed notices](../src/confide_pii_build/NOTICES.md) contain the exact credits and change descriptions. The builder copies both MIT licenses and the full Stopwords credits, checks those bytes and keeps each derivation separate. No wheel provider code is imported for name extraction.

## Stopwords ISO

The 2020 compilation's three arrays exactly matched the versioned language lists carrying Gene Diaz's 2016 MIT notices. Every entry matched a raw line in the corresponding tree after trimming and lowercasing. This establishes overlap. File names and contributor credits provide additional context, without establishing a unique history for each word.

| Language | Original → normalized | Specific evidence |
|---|---:|---|
| [English](lineage.md#en) | 1,298 → 1,218 | Among 26 files, SEO Book contributed 263 exclusive matches, Lextek Onix 120 and Huned Botee's node-stopwords 37. Other sources include Snowball, PubMed and MySQL. |
| [Russian](lineage.md#ru) | 559 → 555 | Among eight files, Peter Graham's Stopwords JSON had 115 exclusive matches and Fergus McDowall's list 19. The remaining six overlap. |
| [Ukrainian](lineage.md#uk) | 73 → 73 | The new list covered 73 entries, including all 23 Ranks NL matches. The [update](https://github.com/stopwords-iso/stopwords-uk/commit/9fe6d8cf49ff7772bb5e522faef5a689e551df2f) credits Wikipedia contributors, Meta-Ukraine and the previous list. |

The local recipe strips punctuation and folds ё. The compilation has an express grant and no overriding restriction was established for this local use. Preserve the credited sources. Before bundling, check the historical Wikipedia revision and applicable attribution and ShareAlike terms, and the rights in the named earlier collections. The compilation notice alone cannot relicense every predecessor.

## Mimesis

Inspected 43 person JSON files against the [locale structure](https://github.com/lk-geimfari/mimesis/blob/v18.0.0/mimesis/datasets/locale_template/README.md). Thirty contributed 82,581 accepted occurrences from names and surnames. The union contains 50,783 spellings with 52,293 spelling-role pairs. Separate core normalization of en, en-gb, ru and uk produced 4,924 given and 4,361 family forms. No provider URL, separate notice or data exception appeared in these files. Rely on the explicit package grant for local use. The source of every literal remains undocumented.

## Census

The [Bureau release](https://www.census.gov/topics/population/genealogy/data/2020_names.html) supplies both downloads. In each workbook, docProps/app.xml names the U.S. Census Bureau as company. The single sheet's title identifies the relevant statistical table. No separate copyright, third-party credit, external link or use restriction was found in the workbook inspection. [17 USC §101](https://www.law.cornell.edu/uscode/text/17/101) defines an official government work by authorship and duty. [§105(a)](https://www.law.cornell.edu/uscode/text/17/105) generally excludes such works from US copyright. The publisher, subject, credits and limited factual extraction support local use. The company field alone cannot establish authorship, contractor rights or treatment overseas.

The locked worksheet layout selects columns A and B from row four. The ASCII filter retained 53,439 first and 156,454 last spellings. Separate rank cutoffs of 18,000 and 45,000 yielded 18,006 and 45,059 rows including ties. The first 3,000 selected entries also feed the core given set. No demographics, counts or numeric ranks survive. The final Census automaton excludes already known names and therefore depends on the other sources.

## Faker

The wheel contains 81 person modules. Of 61 contributing to the locale table, 48 contain URL references and 13 do not. A link may cover one field only. The six core providers also feed separate given, family and middle-name sets. Their credits include SSA and Census via Mongabay (en_US), ONS (en_GB), Dúchas and NISRA (en_IE), Pampers (en_IN), a transliteration reference (ru_RU) and Ukrainian Wikipedia (uk_UA). See [all provider lines](lineage.md#faker-37120).

The following counts use the distinct core extraction rules before union across locales and sources. They show where losing a provider can affect a second lookup path. Counts overlap.

| Core locale | Given | Family | Middle |
|---|---:|---:|---:|
| en_GB | 364 | 500 | 0 |
| en_IE | 783 | 2,298 | 0 |
| en_IN | 531 | 538 | 0 |
| en_US | 690 | 1,000 | 0 |
| ru_RU | 401 | 500 | 211 |
| uk_UA | 187 | 542 | 221 |

The two middle-name sets together supply all 413 distinct patronymic forms in that frozen table. This makes a fallback particularly consequential for Russian and Ukrainian.

* [Swahili](https://github.com/joke2k/faker/blob/v37.12.0/faker/providers/person/sw/__init__.py#L26) cites Behind the Name. [en_NG](https://github.com/joke2k/faker/blob/v37.12.0/faker/providers/person/en_NG/__init__.py#L7) and [ig_NG](https://github.com/joke2k/faker/blob/v37.12.0/faker/providers/person/ig_NG/__init__.py#L4) cite it as a complement. gu_IN contributes no locale flags. The site's [terms](https://www.behindthename.com/info/terms) and [copyright page](https://www.behindthename.com/info/copyright) restrict copying and redistribution without permission. Current site terms do not prove which rows came from it, the conditions at collection time or the absence of permission.
* [de_LU](https://github.com/joke2k/faker/blob/v37.12.0/faker/providers/person/de_LU/__init__.py#L364) cites the [firstname database](https://github.com/MatthiasWinkelmann/firstname-database/blob/bb040db50fec19558e853062c49e0029e1805a90/README.md). Its GNU FDL 1.2+ document notice and [license](https://github.com/MatthiasWinkelmann/firstname-database/blob/bb040db50fec19558e853062c49e0029e1805a90/LICENSE.txt) require a scope check on the actual list. [en_KE](https://github.com/joke2k/faker/blob/v37.12.0/faker/providers/person/en_KE/__init__.py#L3) cites Forebears. No affirmative upstream reuse grant was verified there. Check the relevant Wikipedia revisions and credits if adapting their compilations.
* Removing sw, en_NG and ig_NG together loses 311 spelling-role pairs across 310 spellings. Removing de_LU alone loses 200 pairs and en_KE alone 1,293. Removing Faker entirely loses 23,612 pairs across 22,880 spellings. These are whole-provider sensitivity checks on the locale table. They cannot attribute a particular pair to a website or predict a masking error rate.

To enable this mix, document the source and permission for the affected selections or a reasoned basis for extracting the particular facts in the target territories. Retain the complete MIT text including Daniele Faraglia's 2012 copyright, plus applicable provider credits, license texts and modification history. Do not silently cut providers.

## Nicknames

The [project history](https://github.com/carltonnorthern/nicknames/blob/ed160b3af2d17e1af8ebd570f10a10e4dade4ff4/README.md#L12) says the initial list was mined from the [Center for African American Genealogical Research](https://www.caagri.org/nicknames.html). The page carries a 2004 all-rights-reserved footer. No clear downstream compilation grant was found there. A footer does not establish copyright over individual names or demonstrate infringement. US guidance covers [names and short phrases](https://www.copyright.gov/circs/circ33.pdf), [compilation rights](https://www.law.cornell.edu/uscode/text/17/103) have limits and [EU database rights](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:31996L0009) require separate analysis where applicable.

The CSV adds 2,823 directed links to НЭН's 9,663, yielding 12,486, plus 593 unique supplemental forms with other inputs fixed. Obtain evidence of permission or document why the extraction and intended reuse are permissible. If enabled, retain Apache 2.0, upstream credits and applicable notices under [section 4](https://www.apache.org/licenses/LICENSE-2.0). No separate root NOTICE was found in the pin. Mark the output “Derived from Carlton Northern and contributors' nicknames, with the initial list credited to CAAGRI. CONFIDE contributors normalized spellings, removed self-links and deduplicated directed pairs.”

## Reproduce the checks

Run the installed builder's fetch and tables commands in [the build guide](../README.md#build-local-dictionaries). For an authorized reviewer already holding the pinned Faker wheel and names.csv under their original filenames, the separate offline tool takes three local paths.

```sh
python tools/audit_sources.py "$cache" "$evidence" --trees "$trees"
```

Use stopwords-en, stopwords-ru and stopwords-uk subdirectories at the [listed revisions](lineage.md) under the trees path. Compare file hashes against that table. Omit the optional trees argument to skip raw alignment. The tool verifies the pinned input files, reads Python literals statically and emits counts, hashes and line numbers. License interpretation and workbook inspection remain manual. It does not acquire disabled inputs.

## Decision before release

For exact v5.9, resolve both holds and the [remaining separation and publication requirements](release.md). Require identical logical data digests and zero differences on all frozen fixtures. A byte claim additionally requires the full scanner digest. See the [private reconstruction scope](build.md#private-integration-check).

Alternatively, approve a separate v5.10-dev investigation using just Mimesis, Census and НЭН in place of the affected inputs, with independently cleared patronymic and alias sources where needed. This option remains unimplemented. Freeze the source manifest and fixture hashes first. Require two clean deterministic builds, all 156 regressions and paired replay of [the existing synthetic suites](benchmarks.md). Record losses by language and role, especially middle names and nicknames. For a no-regression claim require zero newly missed complete masks, zero new control alerts and no increase in excess masked characters per case. Review all changed spans. Report improvements and regressions separately even if headline counts tie. Any failure blocks the claim pending a new decision.
