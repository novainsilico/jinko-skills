---
name: jinko-task-ichm15-planning
description: >-
  Use when the user plans ICH M15 model-informed drug development (MIDD) work
  before model outcomes exist, or asks to frame a Question of Interest or
  Context of Use, rate Model Influence, Model Risk, or Model Impact, or draft a
  Model Analysis Plan (MAP). Prepares the planning-stage documentation: the key
  assessment elements with their ratings, Technical Criteria, Appropriateness of
  Proposed MIDD, and the MAP, optionally uploaded to Jinkō.
compatibility: >-
  Needs the `jinko-sdk` package, installed as the `jinko-sdk-setup` skill says.
  The optional Jinkō upload needs the `jinko-document` skill and write access
  to the project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# ICH M15 MIDD Planning

> **PREREQUISITE:** This skill runs commands of the `jinko-sdk` package, in a
> version that satisfies its `metadata.requires_sdk` range. It needs no Jinkō
> credential. If a command is missing, install or upgrade the package as the
> `jinko-sdk-setup` skill says.

Read `references/terms.md` first: it defines each ICH M15 term used here and
holds the default Model Risk matrix. The submission stage, once model outcomes
exist, belongs to `jinko-task-ichm15-evidence-submission`.

## Frame

The assessment needs an explicit Question of Interest and an explicit Context
of Use, with its three components: the decision that the model supports, the
model or MIDD strategy, and the data that feeds it. Never invent one of them
silently from a bare scientific or business problem.

- If the Question of Interest or a component is not stated, ask one question,
  on the single gap that would change the ratings most. Name that component
  (for example "what decision is this meant to support?"), not "the Context
  of Use". Do not run an intake interview.
- If the user explicitly asked for a best-effort draft without pausing (a
  batch or dry-run request), proceed. List every invented or assumed element
  in an "Assumptions" block at the top of the output: the Question of
  Interest, each Context of Use component, and anything else, such as a
  disease. Never present an invented element in a rating justification as if
  the user had given it.

## What to provide guidance and proposed documentation on

Describe, rate (low / medium / high), and justify Model Influence,
Consequence of Wrong Decision, Model Risk, and Model Impact.

### Question of Interest

- explicitly stated
- reflects and informs multidisciplinary assessments and regulatory decision-making

### Context of Use

- concise, clear, explicit description of the model's role and scope
- includes the data used to build the model, and any additional data or evidence that will inform the answer

### Model Influence

- high when model outcomes are the sole source of support; low or medium when substantial other evidence exists

### Consequence of Wrong Decision

- rating combines the severity of the potential negative effect and the likelihood that a wrong decision produces it

### Model Risk

- not assessed independently: combine Model Influence and Consequence of Wrong Decision with the default matrix of `references/terms.md`, for every pair (also matching non-extreme ratings such as both Medium); deviate only with an explicit, stated rationale
- question-specific: not a risk intrinsic to MIDD or M&S

### Model Impact

- rating increases as deviation from regulatory standards increases
- not the model's weight in decision-making: that is Model Influence (§2.1.3)

### Technical Criteria

- rationale states how the criteria are commensurate with Model Risk
- details go in the MAP, not only in the assessment table

### Appropriateness of Proposed MIDD — planning stage

- brief rationale that considers the key assessment elements
- explains how the technical criteria ensure the appropriateness of model outcomes

### Unrated elements

Technical Criteria and Appropriateness of Proposed MIDD are not rated low /
medium / high. Write `Not rated` in the Rating column of the assessment
table. Put the footnote of section 3 of `references/map.md` under every table
that shows them: without it, readers take "Not rated" for an omission.

## Safeguards

- Write only the sections above, plus the "Assumptions" block of "Frame" when
  it applies: no introduction, conclusion, or next steps. The documentation
  may end with a reference to the current ICH M15 guideline:
  https://ich.org/page/multidisciplinary-guidelines#15
- Never show internal implementation details (skill names, file paths,
  workflow structure) in a deliverable: they mean nothing to a regulator.
  Before you present or upload a generated document (assessment table, MAP,
  or Jinkō document draft), write it to a file and run
  `python -m jinko_skills.check_no_skill_leak <file...>` from the project
  folder. Fix every reported line and run it again until it exits 0.

## Generate a MAP documentation

Generate a Model Analysis Plan (MAP) document from `references/map.md`.

## Optional: Create a Jinkō Document

After the recommendations, ask: "Would you like to create Jinkō documents
from the above recommendations?" On yes, run the leak check of "Safeguards"
on the drafted content, then load the `jinko-document` skill and follow its
workflow.

Link several documents in both directions: the "Assessment table details"
entry of the MAP Appendices links to the assessment document, and the
Technical Criteria section of the assessment document links back to the MAP.
Each link points to the Jinkō document, not to the source Markdown.
