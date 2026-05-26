# Contribution Guide

## Public-Safe Contributions

Good contributions:

- Schema improvements
- Generic templates
- CLI fixes
- Fictional demo examples
- Documentation for safe private usage

Do not contribute:

- Official guide text or long OCR output
- Real audit evidence
- Real vulnerability findings
- Real service architecture details
- Cloud project IDs, processor IDs, storage URIs, tokens, or local machine paths

## Before Opening a Pull Request

Run:

```bash
python -m unittest discover -s tests
python -m isms_wiki redact-check .
```

The redaction check is intentionally conservative. If it fails, remove the sensitive text or replace it with a fictional example.
