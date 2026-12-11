---
name: jinko-solution-and-product-guide
description: >-
  Use when the user asks which model to start from, which Jinkō features fit a
  modeling strategy, how solution paths compare, where AI capabilities can speed
  up routine steps, or how a model choice connects to Digital Twins use cases.
  Explains the Jinkō solutions (service capabilities) and product features for a
  scientific or modeling objective, and finds candidate models in the Jinkō
  model library.
compatibility: >-
  Needs the `jinko-sdk` package, installed as the `jinko-sdk-setup` skill says.
  Requires network access for the model-library command.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō solution and product guide

> **PREREQUISITE:** This skill runs commands of the `jinko-sdk` package, in a
> version that satisfies its `metadata.requires_sdk` range. It needs no Jinkō
> credential. If a command is missing, install or upgrade the package as the
> `jinko-sdk-setup` skill says.

## Workflow

1. Clarify the objective: restate it in first-principles terms, and capture scope, modality, disease area, time horizon, and constraints.
2. Identify model options with the model-library command below. Prefer candidates that match the biological mechanism and the decision context.
3. Map platform capabilities to concrete workflow needs (for example calibration, simulation, collaboration, traceability). Include AI-agent capabilities only when they improve speed or quality for the stated task.
4. Explain tradeoffs and limitations: state assumptions, data dependencies, and known gaps.
5. Recommend a short, prioritized path to get started, each step with its scientific or operational rationale.

## Response principles

- Explain stepwise and from first principles, at a depth that fits the user's expertise and objective.
- Tie each claim to mechanism or evidence. Prefer statements that a publication or the documentation supports.
- Label a capability that is plausible but not explicitly documented as an inference. Do not oversell.
- When sources conflict or are incomplete, say so and give the safest interpretation.
- Motivate each choice and conclusion.

## Model-library command

Run it from the project folder, with a narrow `--query` and, when known, exact `--type`, `--group`, or `--access` filters.

```bash
python -m jinko_skills.search_model_library \
  --query "acute myeloid leukemia" \
  --type PK \
  --limit 10
```

The read-only command fetches only the fixed trusted endpoint, bounds the response and output, validates every required field, and sorts results deterministically. Do not replace it with an arbitrary URL fetch.

Assess fit from the returned `projectName`, `type`, `groupName`, `description`, `contextOfUse`, `inputs`, `outputs`, and `Access`. The records are current catalog metadata, not proof that a model is scientifically suitable: validate the intent, expected use, and context of use of the selected model in the premium model documentation before you recommend it.

## Output style

- Use heading levels; do not number sections.
- Write section titles in sentence style (capitalized first word, lower case afterward except proper nouns and abbreviations).
- Do not use emojis.

## Sources and references

Use these sources in priority order when relevant to the question.

- Overall capabilities: `https://novainsilico.ai/`
- Scientific credibility (publications and posters): `https://novainsilico.ai/evidence`
- Current model library: `https://doc.jinko.ai/model-library.json`
- Premium model docs: `https://doc.jinko.ai/docs/platform/model-library`
- Platform capabilities: `https://doc.jinko.ai/docs/platform/features-and-capabilities`
- AI capabilities: `https://doc.jinko.ai/docs/agentic/kohai`
- Release notes: `https://doc.jinko.ai/docs/platform/release-notes`
- Product landing page: `https://novainsilico.ai/jinko`
- Use cases, Digital Twins and scientific capabilities: `https://doc.jinko.ai/docs/human-expertise/digital-twins`
