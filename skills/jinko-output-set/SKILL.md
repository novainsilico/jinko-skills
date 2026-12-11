---
name: jinko-output-set
description: >-
  Use when the user wants to define the measures of a Jinkō trial, write or
  validate a scoring formula, or read output-set diagnostics. Creates, inspects,
  validates, and edits output sets through the jinko-sdk: simple output sets
  (measure designs) and advanced output sets (scoring designs) with constraints,
  scalars, and weighted objectives. Do not use it to attach an output set to a
  trial or a calibration; use jinko-trial or jinko-calibration-cmaes.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Creating output sets requires
  write access to the Jinkō project; simple output sets also require an
  existing model. Advanced output sets can be created standalone. Objective
  preview rendering benefits from IPython and matplotlib but degrades to
  plain text without them.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Output Set SDK Workflows

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Core Concepts

| UI wording | API project-item type | SDK entry points |
| --- | --- | --- |
| Simple output set | `MeasureDesign` | `client.create_simple_output_set(...)`, `SimpleOutputSet` |
| Advanced output set | `ScoringDesign` | `client.create_advanced_output_set(...)`, `AdvancedOutputSet` |

An advanced output set holds constraints (boolean per-patient eligibility expressions), scalars (numeric formulas on simulation output), and objectives (range-based scoring rules with a weight).

## Discovering Output Ids

- Never invent output ids: list the valid ones with `model.time_dependent_ids()`.
- Scoring-formula times are always seconds, whatever the model time unit. Formulas take no time-unit annotation: convert scientific times explicitly. So `int(X)` and `auc(X)` carry seconds: declare their scalar units with `*s`.

## Simple Output Set Workflow

```python
model = client.get_model("cm-...")
folder = client.get_folder_by_name("2026-07-07-output-sets", exact_match_only=True)
output_set = client.create_simple_output_set(
    model, model.time_dependent_ids(), folder=folder
)
# Equivalently: model.create_simple_output_set([...])
output_set.add_measure("Drug", across_time="Auc", name="Drug_auc")
```

- `.add_measure(output, ...)` adds one measure: its keywords (`name`, `at`, `across_time`, `from_time`, `until_time`, `origin`) set the kind.
- The measure dicts of `create_simple_output_set`, `.add_measures()`, and `.replace_all_measures()` are the raw path: use them for several measures in one save.
- Edit with `.content()`, `.measures`, `.remove_measures()`, `.update_measure()`.

## Advanced Output Set Workflow

```python
scoring_design = client.create_advanced_output_set(
    constraints=[{"id": "adults", "constraint": "age >= 18"}],
    scalars=[{"id": "auc", "formula": "auc(Drug)", "unit": "mg/L*s"}],
    objectives=[
        {
            "id": "obj_auc",
            "formula": {
                "target": "auc(Drug)",
                "range": {
                    "narrowRangeLowBound": 8.0,
                    "narrowRangeHighBound": 12.0,
                    "wideRangeLowBound": 5.0,
                    "wideRangeHighBound": 15.0,
                },
            },
            "weight": 1.0,
        }
    ],
    name="PK scoring",
)
```

`scoring_design.components.add_constraint(...)`, `.add_scalar(...)`, and `.add_objective(...)` add one component each; each call creates a new versioned snapshot. For a batch, validate every component and check all ids for conflicts before the first call; if a later request fails, report the ids already applied.

## Validation & Diagnostics

`create()` and `components.add_*()` validate constraint and formula expressions, and always raise `ValidationError` on failure. `show_validation` only prints a report (default `True` in Jupyter, `False` elsewhere): it does not suppress the raise.
The accepted grammar changed across Jinkō versions: validate an expression with `client.validate_scoring_formula(...)` or `client.validate_scoring_condition(...)`, and do not assume that an old example still parses.

```python
if scoring_design.diagnostics.errors():
    print(scoring_design.diagnostics.errors().explain())
```

`scoring_design.diagnostics` fetches fresh at each access and chains: `.for_kind("Constraint"|"Scalar"|"Objective")`, `.with_severity(...)`, `.with_code(code)`, `.for_component(component_or_id)`, `.errors()`, `.warnings()`, `.has_errors()`, `.by_component()`, `.by_kind()`, `.by_severity()`, `.explain()` (diagnostics next to each component's definition).
`scoring_design.diagnostics_at(revision)` reads a historical snapshot.

**Standalone only.** These validators and diagnostics check the output set alone: formula syntax, referenced ids that resolve to *something*, and constraint/objective shape. They do not know the trial's model, simple output set, or protocol. Never report an advanced output set as "trial-ready" from them: attach it to a trial, and run `trial.sanity()` (`jinko-trial`).

## Attaching to Trials/Calibrations

Check `scoring_design.diagnostics.has_errors()` before you attach an advanced output set.

- Trial: `jinko-trial`, with `model.create_trial(simple_output_set=..., advanced_output_set=..., ...)`, then `trial.sanity()` before launch.
- Calibration: `jinko-calibration-cmaes`, with `model.create_calibration(simple_output_set=..., advanced_output_set=..., ...)`. It holds the rule for the fitness-function sources.
- Data tables: `jinko-data-table`.

## SDK Scripts

- `jinko.cli.create_simple_output_set`: dry-run by default, creates a simple output set with `--apply`. With `--output-set-sid`, it replaces the measures of an existing simple output set and saves a new version named with `--version-name`. Prefer this mode when you iterate on the same trial.
- `jinko.cli.create_advanced_output_set`: dry-run by default, creates an advanced output set with `--apply`.
- `jinko.cli.inspect_output_set`: inspects a simple or advanced output set.
- `jinko.cli.edit_advanced_output_set`: adds constraints, scalars, and objectives to an advanced output set.

Run these commands from the project folder. `scoring.json` is a file that you write: `assets/advanced_output_set_example.json` shows its shape.

```bash
python -m jinko.cli.create_simple_output_set --model-sid cm-... --output-id Drug --folder 2026-07-07-output-sets --create-folder --apply
python -m jinko.cli.create_simple_output_set --model-sid cm-... --output-set-sid md-... --output-id Drug --output-id Metabolite --version-name "add Metabolite" --apply
python -m jinko.cli.create_advanced_output_set --constraint "adults:age >= 18" --scalar "auc:auc(Drug)" --name "PK scoring"
python -m jinko.cli.create_advanced_output_set --from-json scoring.json --apply
python -m jinko.cli.inspect_output_set --kind advanced --sid sc-... --diagnostics
python -m jinko.cli.edit_advanced_output_set --sid sc-... --add-objective "obj_auc:auc(Drug):8:12:5:15:1.0" --show-diagnostics --apply
```

## Reference Routing

- `references/simple-output-set.md`: `add_measure` keywords, the measure dict schema, the editing methods, and the raw JSON escape hatch.
- `references/advanced-output-set.md`: component dict schemas, range bounds, pitfalls, `add_*` keywords, component listing, tags, and the raw JSON escape hatch.
- `references/formula-language.md`: read it before you write a non-trivial constraint, scalar, or objective formula, or a component filter. It holds the grammar (functions, time indexing, arm references), the validation messages, and the pitfalls.
