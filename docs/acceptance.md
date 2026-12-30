# CONFIDE PII Wide 0.2.0a1 · Experimental preview

**Local review only.** Compare the entire draft with the unmasked original before sharing. Names and other identifiers can remain exposed. Incorrect masks can change meaning.

## Build and verification

Wheel SHA-256 `e31017bca2a000f653f4b3867363bdec4cc6314de357c0ee05f88cb5ed38f4d1`

See the [source build](../README.md#build-from-source) for pinned build tools and timestamp. The wheel contains the MIT scanner and builder, notices and manifests. Source files, package metadata and license are checked using [the wheel inspection script](../tests/inspect_wheel.py).

On macOS arm64, clean installations passed 19 offline tests each on Python 3.9.6, 3.10.10 and 3.14.2. We checked the fictional README example and the three-language API with socket access blocked in the API checks. Missing data, altered dictionary bytes and altered notices failed closed. Hosted CI has not verified this package.

The offline builder regenerated all 27 required files from the 18 pinned inputs. Only the heading of the local notice changed from the earlier review build. Its digest changed accordingly. Rebuild into a fresh directory to update the notice. The grammar changes are confined to a docstring and a comment.

## Prior verification of the detection behavior

We retained the earlier benchmark measurements. The packaging update did not rerun the research suites.

- Two full offline conversions of the same pinned inputs produced identical 27-file data directories.
- Clean wheel installations on macOS arm64 with Python 3.9.6, 3.10.10 and 3.14.2 passed 19 offline tests each and masked fictional English, Russian and Ukrainian names with network activity blocked in the API check. The narrow keyword and CLI switch were rejected. Missing input directories, a damaged dictionary and a damaged license failed closed. The installed CLI printed the warning on stderr.
- On Python 3.10.10 the unchanged private reference harness passed 156/156 on the development source. An additional comparison replayed 1,367 in-process wide detection calls through the installed wheel with zero differences. Tests of legacy narrow behavior, original file structure, private internals and historical subprocess commands remained on the reference. Those interfaces are outside this package.
- The installed wheel matched the development reference on all typed spans and reasons over the 12,960 fictional calls, 60 stress cases and 12 separate development cases. Those tests compare to the distinct development version. Frozen v5.9 differs as described below. The 2,160 historical Study 15 examples were unavailable and are excluded. No synthetic tests are distributed.

## Wide name results

| Language | Complete positive calls | Controls with any alert | Covered names | Visible target characters | Extra masked characters |
|---|---:|---:|---:|---:|---:|
| English | 2020/2160 | 77/2160 | 3338/3480 | 571 | 740 |
| Russian | 2040/2160 | 260/2160 | 3358/3480 | 599 | 1247 |
| Ukrainian | 2059/2160 | 67/2160 | 3378/3480 | 442 | 812 |
| Combined | 6119/6480 | 404/6480 | 10074/10440 | 1612 | 2799 |

Every non-whitespace name character must be covered for a positive call to pass. A control alert counts a call with any mask. Excess characters are masked non-whitespace positions outside the labels. Some 361 positive calls had incomplete protection. Repeated templates and names make these observations dependent. This suite provides no estimate of full PII recall, speech transcription quality, clinical effects or safe disclosure.

Frozen v5.9 had identical short-suite typed boundaries. However, 103 PERSON reason labels changed on 95 calls, 62 English and 33 Russian. Lexical, participant and syntax evidence changed. The preview can also emit paired-roles for a subject repeated as a communication recipient. Do not rely on reason-code compatibility.

The separately authored and pre-frozen stress set yielded **28/30** complete positives versus **29/30** for frozen v5.9. The preview lost both mentions of one English nickname, exposing ten additional characters. It alerted on one of 30 controls. All twelve selected patronymic cases were covered by all versions. Context and suffix rules also supplied evidence, so these cases cannot establish the independent value of the generated spellings. The author knew prior failure classes. No independent human validation is claimed.

[Release notes and installation](0.2.0a1.md)
