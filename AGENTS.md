# Agent Instructions

You are working in a public starter repo for a customer-owned content engine.

## Goal

Help the user adapt this starter into a forkable blog content engine for their own company.

## Non-negotiables

- Do not add API keys, credentials, tokens, logs, or private customer data.
- Keep the repo generic unless the user explicitly asks for their brand to be added.
- Keep generated content answer-first, useful, specific, and low-hype.
- Preserve tests or add tests when changing behavior.
- Avoid unsupported performance claims.
- Keep AEO, GEO, and SEO definitions customer-friendly.

## Architecture

- `brand.yaml`: company voice, audience, forbidden terms, proof points
- `content/topics.yaml`: editorial queue
- `engine/pipeline.py`: generation, quality scoring, static build
- `site/published/`: generated articles
- `site/dist/`: static site output
- `tests/`: behavior tests

## Common tasks

1. Add a new content type, such as comparison page or glossary page.
2. Add a stronger quality gate.
3. Add LLM-backed generation using environment variables only.
4. Add CMS publishing.
5. Add a measurement loop for rankings, AI citations, engagement, and pipeline.

## Definition reminders

- AEO: Answer Engine Optimization. Structure content so answer systems can extract useful answers.
- GEO: Generative Engine Optimization. Make content clear, trustworthy, and citable by AI systems.
- SEO: Search Engine Optimization. Help buyers find content through search engines.
