# Interpretation policy

## Decision rules

| Kind | Required defense | Action |
| --- | --- | --- |
| `equivalent_translation` | Reversible conversion or equivalent expression, with a passed check | Apply automatically |
| `platform_adaptation` | Source and destination semantics, with a passed subsystem check | Apply automatically |
| `source_correction` | Precise source statements, a derivation, and passed verification | Apply automatically |
| `assumption` | Missing evidence, chosen value or convention, impact, and recorded approval | Apply within the approved scope |
| `unresolved_conflict` | Competing statements, alternatives, and affected outputs | Preserve the conflict; block a target-driving path without a defensible executable choice |

Use the smallest sufficient change. A successful solve does not establish
scientific correctness, and a failed solve does not establish a paper error:
check extraction and platform semantics before changing the science.

An equation correction and a missing parameter value are separate decisions:
approval to use a value for a coefficient that a correction leaves unknown does
not make it a published value. Test sensitivity when the assumption affects the
claim, or record that its impact has not been measured.

Accept alternative units, state representations, and interpretations when their
defense is documented. Test equivalence with conversion checks, initial
derivatives, event jumps, or trajectories, not with component names and counts.
A unit substitution that discards a physical dimension is not an exact
conversion: record an explicit limitation.

## Ledger contract

`interpretations` in `reproduction-spec.json` is the authoritative ledger;
`interpretation-ledger.json` is an export of it, not a second editable set.
`validate` checks each record, its links with the targets (`decision_ids`), and
the summaries that copy decisions (`assumptions` by `decision_id`,
`implementation.repairs`, `implementation.unresolved_conflicts`).
`implementation.repairs` holds the IDs of the active correction and translation
decisions, and `implementation.unresolved_conflicts` the ID of every active
unresolved decision. An assumption summary copies the statement, evidence,
approver, and implementation change of its decision into `statement`, `basis`,
`approved_by`, and `impact`. Fill in:

- `evidence`: the defense, including why each rejected alternative failed.
- `source_statements`: precise locators and original statements.
- `affected_components` and `implementation_change`: what changed, with original and replacement values, expressions, or units.
- `verification`: checks with evidence or result locations.
- `affected_targets`: all declared outputs affected by the choice.
- `informed_by_targets`: targets consulted to choose the interpretation; `target_informed` is true when there is one.
- `approved_by`: the recorded approver of an assumption.

Record structural changes even when no quantitative target exists.

Statuses: `active` is the current choice or current unresolved conflict;
`proposed` is not applied; `rejected` was considered and rejected. To replace a
choice, mark it `superseded`, add a successor that `supersedes` it, and explain
the new evidence. Keep results tied to their specification and model revision.
Never present superseded checks or choices as the current model's state.

## Comparison rounds and independence

A figure used to choose a reporting scale remains target-informed after review
or approval.

Dependency tracking is target-specific: a target that selected a choice is
non-independent, and a held-out target can remain independent even when that
choice affects it. `validate` retains selection dependencies from superseded
choices: a new decision ID or a better result cannot restore independence.

Report each held-out result on its own merits. Do not remove failed or
selection targets from the agreed scope to obtain a stronger verdict. Document
an unresolved issue outside the declared scope as a limitation that names its
decision ID.

## Two assessments

Each target has a `basis`: `publication` or `curated_implementation`.
`assessment.outcome` and `confidence` describe publication reproduction only.
`assessment.curated_implementation` has the status `passed`, `failed`,
`incomplete`, or `not_assessed`. An active assumption affecting publication
targets prevents high confidence.

Freeze the curated model revision or export, interpretation set, units,
protocol, initial conditions, solver settings, output mapping, and tolerances
in the hashed `reference_artifact` that a scored comparison requires. A curated
trajectory is a regression reference for those choices, not independent proof
that the publication has been reproduced.

For benchmark design:

- Keep three layers separate: verified source facts, with source locators and extraction provenance; reviewed interpretations, acceptable alternatives, and unresolved questions; numerical regression references tied to a fixed implementation.
- Hide curator decisions and outputs from a blind reconstruction agent. Expose them only to the evaluator after the reconstruction is frozen.
- Score source reasoning, execution, publication agreement, and curated agreement separately. Credit a justified blocked or unresolved result.
- Distinguish a curator-reviewed statement from a primary source checked in the current run.

Do not infer approvals, passed checks, or independence from historical prose.
Leave unsupported decisions proposed and measurements unavailable until
evidence is recovered.
