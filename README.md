# ISMS-P LLM Wiki Kit

ISMS-P LLM Wiki Kit is a public-safe toolkit for turning locally prepared security-standard material into a small, linked, AI-readable compliance wiki.

이 저장소는 ISMS-P 원문이나 특정 조직의 보안 상태를 공개하지 않습니다. 대신 각 조직이 공식 자료를 직접 확보하고, private workspace에서 OCR, 자산맵, 증적, 갭 분석을 관리할 수 있도록 스키마, 템플릿, CLI를 제공합니다.

## English Summary

This project provides schemas, Obsidian-style templates, and a Python CLI for building a private ISMS-P LLM Wiki. It intentionally excludes official guide text, OCR output, real audit evidence, service asset maps, and vulnerability findings.

## What This Repo Contains

- JSONL schemas for controls, assets, evidence requirements, and gap overlays
- Obsidian note templates for controls, assets, evidence, and risks
- A standard-library Python CLI named `isms-wiki`
- Demo data for a fictional SaaS service
- Documentation for the private overlay pattern

## What This Repo Does Not Contain

- Official ISMS-P guide text, OCR output, or transformed long excerpts
- Real company assets, infrastructure maps, evidence, logs, or screenshots
- Real gap assessment results or vulnerability findings
- Cloud project IDs, processor IDs, storage URIs, account names, or local machine paths

## Quick Start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .

isms-wiki init /tmp/isms-wiki-demo
isms-wiki generate-evidence \
  --controls examples/demo-saas/controls_seed.jsonl \
  --assets examples/demo-saas/assets.jsonl \
  --out /tmp/isms-wiki-demo/04_evidence

isms-wiki gap-static \
  --repo examples/demo-saas \
  --evidence /tmp/isms-wiki-demo/04_evidence/evidence_requirements.jsonl \
  --out /tmp/isms-wiki-demo/05_gap

isms-wiki validate /tmp/isms-wiki-demo
isms-wiki redact-check .
```

## AI Agent Usage Example

An AI agent can use this kit as a deterministic preprocessing layer, then read the generated JSONL and Markdown files for reasoning.

```text
1. Read the current pull request diff.
2. Identify changed files and security-sensitive areas.
3. Run `isms-wiki gap-static` against the target repository and private evidence registry.
4. Read the related controls, assets, evidence requirements, and gap overlay.
5. Report which controls are affected, such as identity, audit logging, encryption, or privacy deletion.
6. Propose missing tests, documentation updates, operating evidence, or remediation tasks.
```

In this model, the CLI creates repeatable artifacts and the agent performs the judgment: risk priority, compliance impact, remediation wording, and review questions.

## Official Material Boundary

Some official public-sector materials can carry conditions such as attribution, non-commercial use, and no-derivatives. Do not copy guide text or generated OCR text into this repository unless you have separately confirmed the applicable license and redistribution rights.

Recommended workflow:

1. Download official materials from the official source.
2. Run OCR in your private environment.
3. Store raw OCR and source documents in a private location.
4. Use this toolkit to normalize, link, and validate your private LLM Wiki.

References:

- [ISMS-P official site](https://isms-p.or.kr/sysm/intro/selectSysmCertDetail.do)
- [Korea Open Government License types](https://www.mcst.go.kr/kor/s_open/kogl/koglType.jsp)

## Private Overlay Pattern

Keep the public kit and private evidence separate:

```text
public kit
  schemas/
  templates/
  isms_wiki/
  examples/

private workspace
  source_ocr/
  controls/
  assets/
  evidence/
  gap/
  risks/
```

The public kit should be reusable. The private workspace should contain organization-specific facts and decisions.

## Status

This project is an alpha toolkit. It is not a certification product and does not replace legal, security, or certification review.
