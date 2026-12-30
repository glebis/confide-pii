# Changelog

## 0.2.0a1 · Experimental preview

- Added offline wide-mode masked drafts and optional character spans for English, Russian and Ukrainian.
- Added a checksum-verified dictionary builder and a [source inventory](THIRD_PARTY_NOTICES.md). Generated tables stay on the user’s machine.
- Replaced two held inputs with independent rules and permitted sources. Reason labels differ from v5.9. A repeated English nickname escaped masking in the [stress test](docs/acceptance.md).
- Updated the data notice heading. Early preview users should rebuild into a fresh data directory.

## Earlier builder work

- Enabled local Stopwords ISO, Mimesis and both Census workbook projections with checksummed notices and outputs.
- Added [source decisions](docs/source-decisions.md), provenance tables and an offline audit tool. Faker and the nickname CSV remain disabled.

- Added the local builder with explicit fetching, pinned source validation and separate data outputs.
- Recorded the frozen v5.9 name evaluation and unresolved release conditions.
- Added offline fixtures and wheel content inspection.
