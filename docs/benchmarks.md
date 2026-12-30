# What the scanner evaluation measured

These are historical results for frozen v5.9 running wide mode. The local data builder has no detection score.

| Synthetic calls | All labeled names fully covered | No-target controls with any alert |
|---|---:|---:|
| English | 2,020 / 2,160 | 77 / 2,160 |
| Russian | 2,040 / 2,160 | 260 / 2,160 |
| Ukrainian | 2,059 / 2,160 | 67 / 2,160 |
| Combined | **6,119 / 6,480 (94.43%)** | **404 / 6,480 (6.23%)** |

The verifier reproduced these counts on fixed fictional inputs. Each successful positive call had every non-whitespace character in every labeled name covered. Across individual names the count was 10,074 / 10,440. In 361 positive calls at least one name lacked full coverage. The control metric counts calls, irrespective of how many spans or extra characters were masked. It does not measure the clinical effect of an error.

The separate, harder archived suite recorded **704 / 1,116 (63.08%)** completely covered positive calls and **471 / 1,044** controls with alerts. These counts came from the archive. Keep the suites separate.

Repeated templates make observations dependent. These checks concern names in supplied text only. They establish no general recall for natural speech, other PII types, speech-recognition omissions, indirect identification or practitioner review. They do not measure disclosure safety.
