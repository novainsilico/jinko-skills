---
name: jinko
description: >-
  Use when the user starts a Jinkō session, asks which capability or skill to
  use, describes a request that spans several modeling areas, or has not yet
  named the relevant jinko-* or jinko-task-* skill. Routes Jinkō QSP and
  mechanistic-modeling requests to the Jinkō skill that owns the work.
metadata:
  author: Nova In Silico
license: MIT
---

# Jinkō Skill Router

Identify the user's immediate intent and load the narrowest published owner.
Do not reproduce its mechanics. Task skills own task-level decisions and
orchestration; resource skills own reusable Jinkō SDK/API mechanics.

## Routing Map

- Connection and credentials: `jinko-setup`.
- Terminology and navigation: `jinko-context`.
- Product capabilities and model-library discovery: `jinko-solution-and-product-guide`.
- Publication discovery: `jinko-task-literature-search`.
- ClinicalTrials.gov discovery: `jinko-task-trial-data-scoping`.
- Reference PDFs and source extracts: `jinko-reference`.
- Evidence-to-table extraction: `jinko-task-extract-data-table`.
- Model export to SBML, SimBiology, Julia, or nlmixr2, with a numerical check: `jinko-task-export-model`.
- Whole-trial export to NONMEM, SED-ML (run with tellurium), Julia, or Heta, with a check against the Jinkō results: `jinko-task-export-trial`.
- Model import from SED-ML, SBML, SimBiology, Monolix, NONMEM, or Heta, with its checks: `jinko-task-import-model`.
- Reproduction of a published model from a paper: `jinko-task-paper2model`.
- Data-table mechanics: `jinko-data-table`.
- Model mechanics: `jinko-model`.
- Slow solves, timeouts, and patient/arm solving failures: `jinko-task-debug-solving-errors`.
- Scientific annotation of an existing model, on request: `jinko-task-annotate-model`.
- Calibration-input classification: `jinko-task-define-param-to-calibrate`.
- Confirmed CMA-ES execution, and the optional post-calibration uncertainty qualification: `jinko-task-cmaes`; SDK mechanics: `jinko-calibration-cmaes`.
- Output-set mechanics (simple and advanced output sets): `jinko-output-set`.
- Protocol mechanics: `jinko-protocol`.
- Virtual-population mechanics: `jinko-vpop`.
- Subsampling of a simulated population to match population targets, and the diagnosis of a failed design or generation: `jinko-calibration-subsampling`.
- Trial mechanics: `jinko-trial`.
- Trial visualization mechanics: `jinko-trial-viz`.
- Document mechanics: `jinko-document`.
- ICH M15 documentation: `jinko-task-ichm15-planning` for the planning stage; `jinko-task-ichm15-evidence-submission` once model outcomes exist.
- Raw files and web apps (HTML report, app, image, video, any file) pushed to Jinkō: `jinko-webapp`.

If a request spans several areas, state which owner applies to the immediate
request and let that skill determine its own prerequisites or handoffs. Do not
invent a project plan, artifact checklist, stage order, or completion gate here.

## Missing Capabilities

The Jinkō skills are an interdependent plugin bundle. If a named owner is not
available, direct the user to install or update the complete Jinkō plugin from
`novainsilico/jinko-skills`, then start a fresh session or reload plugins. Do not
recommend installing one skill in isolation.

## Resource Links

When an owner returns a resource, surface its SDK-provided `.url` or returned
resource URL. Never construct a link from a SID and a hard-coded hostname;
configured `JINKO_URL` and on-premises application URLs must be preserved.
