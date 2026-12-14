# Workflow and artifacts

## Artifact layout

```text
paper2model-run/
  source/
    source-manifest.json
    ocr/
  specification/
    reproduction-spec.json
    interpretation-ledger.json
  results/
    model-validation.json
    jinko-timeseries.csv
    reproduction-comparison.json
  reproduction-report.md
  delivery-manifest.json
```

Keep immutable source material separate from generated artifacts. Do not put
credentials, licensed PDFs, or unauthorized source code in a deliverable.

## Evidence matrix

Before implementation, write one row per state, parameter, equation, initial
condition, event, output, and target:

| Kind | Identifier | Value or expression | Unit | Source locator | Extraction | Status |
| --- | --- | --- | --- | --- | --- | --- |

Status is `direct`, `derived`, `assumed`, `conflicted`, `missing`, or
`not_applicable`. An assumption states its effect and its approver.

## Experiment bindings

`validate` cannot choose the variability kind. Choose it from the evidence:

- `biological_variability`: needs explicit subject, cell-line, or distribution evidence.
- `initial_condition_sweep`: a fixed grid of deterministic scenario points, even when stored as Vpop rows. It is no evidence of prevalence, probability weights, or clinical variability.
- `analytical_control`: verification-only rows, in their own experiment records. They score no publication target.
- `none`: no variability. Do not generate arbitrary patients to avoid it. A single fixed source case can use a one-row Vpop.

A note cannot override the variability kind of an experiment.

Put doses, schedules, routes, and treatment flags in Protocol arm overrides.
Put measured subject values or a source-supported distribution in the Vpop,
and preserve row identity, units, source, and any stated correlation.

Map each target to one arm, row subset, observable, unit, and time
transformation, and record both the full Trial cross-product and the smaller
comparison subset. Before remote creation, and in a planning handoff, name the
planned arm and row IDs with null item IDs; after execution replace them with
the exact returned identifiers.

## Creation receipts and resume

Record each remote creation immediately: destination project and folder, local
operation ID, artifact kind, SID, version, SDK `url`, and fixed-revision URL
where supported. On resume, fetch the recorded SID. After an interrupted create
with no receipt, inspect only the authorized destination and reconcile the exact
item before retrying: a matching title alone is not enough. There is no remote
transaction helper.

## Numerical execution checks

- Preserve the paper's state semantics and time basis.
- Jinkō solves time in seconds. Verify one known-rate decay over a physical-time interval: a dimensionally valid per-day parameter can still run at the wrong numeric time scale under `UnitCheckWithNoUnitConversion`.
- Translate impulsive or discontinuous inputs as events, and declare whether a target point at an event uses the pre-event or post-event value.
- Make every repair to source syntax or undefined behavior explicit.
- Test the smallest closed subsystem first, and compare initial values, derivatives, and event jumps before long simulations.
- Use a convergence or refinement check when a target is sensitive to output resolution.
- Record model SID, fixed revision, version label, unit policy, and the actual series Jinkō returned.
