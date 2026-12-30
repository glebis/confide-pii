# Contributing to CONFIDE PII

Use a focused branch from main and only invented examples. Report security issues through [the private channel](SECURITY.md). Follow the [code of conduct](CODE_OF_CONDUCT.md).

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -IB -m unittest discover -s tests
```

Reinstall after editing. Describe the purpose, test evidence, provenance and any change to behavior. Keep real text, dictionary inputs, generated tables, private paths, predictions and model weights out of commits. Changes to a source pin require its license, digest, transformation and review record. Do not enable a blocked source by deleting a check.

Submit only work you can license. Original code contributions are offered under [MIT](LICENSE). Identify third-party material and its compatible terms. Disclose substantial AI assistance and explain the human review performed. Never assume a generated suggestion is safe to merge.
