# Architecture

The kit follows a small linked-wiki architecture:

```text
official material in private storage
-> local OCR and normalized source snippets
-> canonical control registry
-> organization asset map
-> evidence requirements
-> static gap overlay
-> risks, runbooks, and external summaries
```

## Design Principles

- Separate source text from organizational judgment.
- Keep one control per page so humans and LLMs can read it quickly.
- Store raw proof privately and reference it by stable IDs.
- Treat gap assessment as an overlay, not as a mutation of the evidence registry.
- Keep customer-facing summaries separate from internal risk notes.

## Public and Private Boundary

The public kit contains schemas, templates, code, and fictional examples. The private workspace contains source documents, OCR output, asset maps, evidence, gap assessment results, and remediation decisions.

## Read Order for LLMs

```text
index
-> architecture
-> relevant controls
-> linked assets
-> evidence register
-> gap overlay
-> risk notes
-> runbooks
```
