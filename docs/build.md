> Historical builder notes. For the experimental wide preview see [the preview guide](preview.md) and [acceptance](acceptance.md).

# Local build and integrity checks

Install the builder as described in the [README](../README.md). Use a fresh private directory outside the checkout. Allow several hundred MB of working space. POSIX sort is required. The offline step uses a temporary workspace, then moves verified outputs into a new directory.

## Inputs

[The manifest](../src/confide_pii_build/sources.json) lists 18 active files including licenses and credits, plus two disabled inputs. See [source decisions](source-decisions.md) and [provider evidence](lineage.md). Only the active array is fetched. Fetching requires HTTPS to a named upstream host, rejects redirects and limits each file to 64 MiB. Each SHA-256 must match. If a cache entry changes, the command stops. Use a fresh cache to retry. Never fix a mismatch by accepting a new hash without revalidating provenance and behavior.

The pinned Python reader runs only during the local conversion, from a checked wheel in an isolated Python process. The OpenCorpora wheel is treated as data. Six spelling and grammar members are hash-checked individually. No prediction files are extracted. The original build notes mentioned DAWG-Python 0.7.2, but the active reader matched DAWG2-Python 0.9.0. This recipe pins the latter. See [data terms](../src/confide_pii_build/NOTICES.md).

## What matches the frozen reference

| Output | Independent check |
|---|---|
| English, Russian and Ukrainian spelling arrays | 67,648, 3,017,315 and 3,391,725 entries. The uncompressed little-endian arrays match each original SHA-256. |
| Russian and Ukrainian agreement arrays | 722,067 and 981,348 entries. Both original digests match. |
| Split English and Ukrainian classes | All 2,808 English and 218,596 Ukrainian keys and flag values match. The legacy joint digest is reconstructed in scratch space for comparison. Only separate arrays survive. |
| WordNet groups | Compared 16 noun categories and 18,283 two-word compounds as sets with the frozen dictionary. No differences. |
| UniMorph | Decoded and compared all 1,245 Russian, 56 Ukrainian and 2,008 English blocks, including each first key. Generated UTF-8 files store normalized lines before compression. |
| НЭН | 1,542 unique spellings are present across the original given and extra sets, 528 and 1,014 respectively. All 9,663 directed alias pairs are present. This only proves inclusion within the larger merged tables. |
| Stopwords ISO | All normalized English, Russian and Ukrainian sets matched the reference with 1,218, 555 and 73 forms. |
| Mimesis and Census | Separate normalized inputs and notices are pinned before any merging. The [decision matrix](source-decisions.md) reports projections and rank thresholds. |

The original digest covers scanner bytes. The table digests cover logical arrays or normalized rows. These identities have different scopes. The standalone version cannot be reproduced from the enabled inputs alone.

## Private integration check

An isolated copy of the frozen harness used the new local arrays, split lookup and regenerated UniMorph blocks in memory. An initial failure exposed a missing per-document lookup cache. The reader now accepts the scanner's context-local cache, including its 4,096-entry bound. The rerun passed 156 tests. Some tests invoke the original command in a subprocess. The comparison also matched default spans, wide spans, wide drafts and explanations on three fictional EN, RU and UK inputs. Unresolved inline data stayed in the private reference. This was a component substitution check. It does not qualify an independent scanner release.

A second check used both held archives in private scratch storage. All 124 provider members matched their upstream tagged files byte for byte. We rebuilt the three stopword sets, four name sets, directed aliases, 17 WordNet groups, three UniMorph sections and eight packed arrays in memory. The four name sets contained 7,545 given, 20,815 extra, 49,711 family and 413 patronymic forms. Both locked array hashes matched for 72,631 locale keys and 142,444 Census keys.

Replacing these 36 sections regenerated 14,188,704 of 16,797,059 bytes. The other 2,608,355 bytes came from the reference, including runtime code, formatting, notices and inline material such as the Ukrainian nickname list used in the Census exclusion. The resulting SHA-256 matched [the frozen reference](release.md). The original regression harness passed 156 tests on that same reference digest. The builder alone cannot assemble a complete scanner. The private check establishes reconstruction of these sections and leaves remaining inline data subject to review.

## What CI checks

CI builds and inspects a builder-only wheel and runs offline unit tests with small fabricated inputs. It does not fetch data, run the private harness, publish wheels or scan user files. Full local builds verify arrays, category sets, name data and morphology against the lock. Output files remain sensitive to their source licenses. Run `confide-pii-build release-check` to view the open issues.
