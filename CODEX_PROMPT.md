# Prompt for Claude Code, Codex, Cursor, or another coding agent

Read this repo and turn it into a working content engine for my company.

## Context

This is a public starter repo. It should stay safe to share and fork.

## Your task

1. Inspect `README.md`, `AGENTS.md`, `brand.yaml`, `content/topics.yaml`, and `engine/pipeline.py`.
2. Ask me for my company name, audience, category, product POV, forbidden claims, and 5 to 10 blog topics if they are missing.
3. Update `brand.yaml` and `content/topics.yaml`.
4. Improve the generator so articles include:
   - answer-first opening
   - TL;DR
   - search-intent aligned H2s
   - practical workflow or example
   - caveat or trade-off
   - FAQ
   - Article JSON-LD
5. Improve the quality gate so it checks for:
   - forbidden terms
   - direct answer near the top
   - TL;DR
   - FAQ
   - schema
   - concise paragraphs
   - no unsupported claims
6. Keep tests passing. Add tests for new behavior.
7. Do not add secrets to the repo. Use `.env.example` only.

## Run commands

```bash
python3 -m unittest discover -v
python3 -m engine.pipeline
open site/dist/index.html
```

## Output expectation

When done, summarize:

- what changed
- how to run it
- what files the user should edit next
- any environment variables needed
