# Private Overlay Pattern

Use this repository as tooling. Keep real compliance facts in a private workspace.

## Recommended Layout

```text
private-wiki/
  00_index/
  01_controls/
  02_assets/
  03_source/
  04_evidence/
  05_gap/
  06_risks/
  07_runbooks/
```

## Source Handling

Official documents and OCR output should stay private unless redistribution rights are confirmed. The normalized OCR command intentionally strips processor IDs, cloud storage URIs, and local source file paths from output.

## Evidence Handling

Evidence requirements can be stored as JSONL. Raw evidence such as screenshots, logs, contracts, approvals, system exports, and vulnerability reports should be stored in a restricted location.

## Gap Handling

The static gap overlay answers a narrow question: "Can existing files support this evidence requirement?" It does not prove live operating status. Use live exports and review records for final audit evidence.
