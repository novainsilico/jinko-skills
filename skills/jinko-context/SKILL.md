---
name: jinko-context
description: >-
  Use when the user needs a mental model of Jinkō projects, folders, project
  items, snapshots, references, extracts, highlights, protocols, trials,
  calibration, virtual populations, traceability links, or modeling context;
  when translating generic terms into Jinkō terms; when an agent needs
  orientation before it navigates or changes Jinkō items; or when the user wants
  to list, create, rename, move, or delete folders. Explains Jinkō concepts,
  navigation, version management, and domain language, and manages project
  folders.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Folder creation requires write access to the Jinkō project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Context

Keep answers practical: help the user or agent navigate Jinkō artifacts without confusing project organization, scientific content, and immutable versions.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

Only the folder management of
[references/folder-management.md](references/folder-management.md) uses the
SDK: run the check before it. The rest of this skill proceeds without it.

## Navigation and Version Management

Navigate a Jinkō project like a Git repository that holds scientific modeling artifacts, not source files. "Domain Language" defines each term.

- Where is the work organized? The Project (repository) and its Folders (directories).
- Which artifact is discussed? The Project Item (tracked file).
- Which exact state of a versioned artifact matters? Its explicit version or Snapshot when exact reproducibility matters; head only when the user wants the latest state.

## Iterate on the same project item

To refine the same experiment, edit the existing Project Item and save a named version, like a Git commit on the same file. Do not create a second item for each attempt: earlier versions stay available, and the version history shows each iteration.

- Create a new Project Item only for:
  - the first creation;
  - an independent scenario that the user asks for, for example a second population or a different study question;
  - a type that cannot be edited, such as a generated Vpop;
  - an edit that would remove a result that the user asked to keep, when the item has no version access for that result.
- Before you create an item, state why an edit of the existing item is not possible.
- Give each version a short name with the `version=` argument, for example `version="fix dosing event timing"`.
- A Trial or Calibration keeps the exact Snapshot of each component that it was given. After you edit a model, protocol, output set, vpop, or data table, call `set_components(...)` on the Trial or Calibration that uses it: this saves a new version that uses the latest Snapshot. Then run it again.

Read `references/iteration.md` for the update method of each Project Item type.

## Project folder hygiene

- Create project items in a dedicated Jinkō folder, not in the project root. At the start of a workflow, ask for or propose a folder name, for example `YYYY-MM-DD-<experiment-name>`.
- Reuse an existing exact-match folder when possible: `client.get_folder_by_name(name, exact_match_only=True)`.
- If the folder does not exist, create it only after user confirmation or when a script is run with `--apply` (the SDK scripts take `--folder <name> --create-folder`).
- Resolve one folder object or folder id, then pass `folder=folder` to SDK creation calls that support it.

## Domain Language

**Project**:
A concrete scientific modeling effort with its own References, data, modeling artifacts, reports, and collaboration history. It contains Project Items.
Avoid: workspace, case, study folder.

**Folder**:
A container that groups related Project Items inside a Project, for example by workflow, experiment, disease area, evidence package, or analysis thread. It is not a Project Item, and replaces neither item identity nor snapshot identity.
Avoid: Project Item or directory when speaking to end users unless making the Git analogy.

**Project Item**:
A named Jinkō object inside a Project, such as a Reference, model, protocol, trial, data table, output set, or document. Its SID is the preferred user-facing identity. Versioned types can retain that identity across versions.
Avoid: file, asset, object when precision matters.

**Snapshot**:
An immutable state of a model, protocol, trial, or other resource whose core-item API exposes snapshots; the latest state is head. It enables exact version access. Not every Project Item type has Snapshots: check the SDK/API surface of the resource.
Avoid: revision, save, version, commit except when explaining the analogy.

**Reference**:
A Project Item that holds a source PDF, usually a scientific paper, and its bibliography metadata, such as the DOI. It is the evidence for extraction and modeling, and supports one or more Extracts. The Jinkō API type name of this item is `Source`.
Avoid: source, document, file, upload. Use `Source` only for the API type name.

**Extract**:
A Project Item that holds one selected textual, rectangular, formula, or data-table object from one Reference, as one or more Highlights. It can carry a formulation that states the evidence, such as a parameter value, clinical endpoint, or mechanism statement, and a classification (Statement, Hypothesis, or Data).
Avoid: note, snippet, untracked fact.

**Highlight**:
A located piece of evidence inside an Extract, linked to its position in the Reference PDF. Not a Project Item.
Avoid: annotation, quote.

**Model**:
A Jinkō-compatible executable representation of the biological or pharmacological mechanism being modeled.
Avoid: model file, script.

**Protocol**:
The Jinkō artifact that defines trial arms, interventions, dosing or treatment conditions, and simulation timing.
Avoid: study design, scenario file.

**Trial**:
The Jinkō artifact that combines a Protocol, a Model, output sets or measures, and optional data tables (transformed data overlays) for simulation or comparison.
Avoid: run, simulation setup.

**Calibration**:
The stage that adjusts model parameters, the Calibration Candidates, so that simulations fit selected experimental evidence.
Avoid: fitting, tuning.

**Calibration Candidate**:
A model-intrinsic parameter proposed for calibration. It may be marked with a `toCalibrate` model tag.
Avoid: free parameter, tuned knob.

**Virtual Population**:
A generated population of parameterized virtual subjects used for in-silico trial execution.
Avoid: cohort, sample.

**Traceability Link**:
The link from a Project Item, Model component, Trial output, data table, or report assertion back to the Extract, Reference, or explicit assumption that justifies it.
Avoid: reference (that term names the Project Item), citation, provenance.

**Modeling Context**:
The scientific background and the References, Extracts, Traceability Links, Models, Protocols, Trials, and reports needed to build or refine a Jinkō Model, or to make a modeling decision.
Avoid: extraction catalog, model input bundle.

## Response Guidance

- Translate user language into Jinkō language when it improves precision.
- Keep the Git analogy for orientation, but do not imply that Jinkō is literally Git.
- Distinguish stable SID identity from immutable snapshot identity where the resource exposes snapshots.
- To inspect, create, or change folders, read `references/folder-management.md` and use its script or the SDK calls it names; do not improvise API calls.
- Route implementation tasks to the relevant skill: `jinko-reference`, `jinko-model`, `jinko-protocol`, `jinko-trial`, `jinko-vpop`, `jinko-data-table`, or `jinko-sdk-setup`.
