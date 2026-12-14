# Advanced output set (scoring design)

## Component dict schemas

`client.create_advanced_output_set(constraints=[...], scalars=[...], objectives=[...], name=...)` takes lists of these dicts.
Every kind also takes the optional metadata `description`, `display_name`, and `is_active`.

**Constraint**: boolean expression that a patient must satisfy to be included.

- `id` *(required)*: unique identifier, e.g. `"adults"`.
- `constraint` *(required)*: boolean expression, e.g. `"age >= 18"`.
- `filter`: optional condition, with times in seconds, that restricts the time points or arms it applies to.

**Scalar**: numeric formula derived from simulation output.
It serializes under the raw JSON key `components.measures`; it is unrelated to simple-output-set "measures".

- `id` *(required)*: unique identifier, e.g. `"auc"`.
- `formula` *(required)*: numeric expression, e.g. `"auc(Drug)"`.
- `unit`: optional string that declares the expected unit, e.g. `"mg/L*s"`.

**Objective**: range-based scoring rule applied to a scalar or expression.

- `id` *(required)*: unique identifier.
- `formula` *(required)*: dict with `"target"` (expression, or `None` to score bounds directly) and `"range"` (`narrowRangeLowBound`, `narrowRangeHighBound`, `wideRangeLowBound`, `wideRangeHighBound`).
- `weight` *(required)*: positive float, the relative contribution of this objective to the overall score.
- `filter`: optional, as for a constraint.

Raw JSON escape hatch: `client.create_advanced_output_set_from_json(json_content=..., json_file_path=..., name=..., folder=..., description=..., version=...)`.

## Range bound constraints

The narrow range must sit strictly inside the wide range: `narrowRangeLowBound` strictly greater than `wideRangeLowBound`, and `narrowRangeHighBound` strictly less than `wideRangeHighBound`. Touching bounds are rejected.
`scoring_design.diagnostics.has_errors()` catches this (`"narrowRangeLowBound must be greater than wideRangeLowBound"`).
When both bounds mean "no lower limit" (e.g. `0.0` for both), use a small epsilon offset instead of equal bounds, e.g. `wideRangeLowBound=0.0, narrowRangeLowBound=0.001`.

## Common pitfalls

Standalone validation does not catch these. Confirm the binding with `trial.sanity()` once the output set is attached to a trial.

- **Ids outside this output set**: a scalar or objective formula can reference the `id` of another component of this output set. Standalone validation only checks that the id exists among these components: it cannot see the trial's model outputs or simple output set.
- **Objective `target` that references a sibling scalar's `id`**. Observed on a live trial: with a scalar `{"id": "tumor_burden_auc", "formula": "auc(T)"}` and an objective `"target": "tumor_burden_auc"`, `scoring_design.diagnostics` passes, but `trial.sanity()` reports `ADVANCED_OUTPUTS_ERRORS` for the objective only. Put the scalar's formula in the objective target (`"target": "auc(T)"`).
- **Reserved or shorthand names**: a component `id` that collides with a model output id or another reserved name can pass standalone validation, and resolve to the wrong quantity in a trial.

## Incremental editing

```python
scoring_design.components.add_constraint("adults", constraint="age >= 18")
scoring_design.components.add_scalar("auc", formula="auc(Drug)", unit="mg/L*s")
scoring_design.components.add_objective(
    "obj_auc",
    formula_target="auc(Drug)",
    narrow_range_low_bound=8.0,
    narrow_range_high_bound=12.0,
    wide_range_low_bound=5.0,
    wide_range_high_bound=15.0,
    weight=1.0,
)
```

All `add_*` methods accept `filter`, `description`, `display_name`, `is_active`, `tags`, `links`, `version`, `show_validation`.
For an edit that these helpers do not cover, use `scoring_design.edit(payload, ...)` as a raw last resort.

## Listing and reading components

On `scoring_design.components`:

- `.list()`: all components (constraints, scalars, objectives, in that order).
- `.list_constraints()`, `.list_scalars()`, `.list_objectives()`: filtered by kind.
- `.get(component_id)`: by user-defined id.
- `.get_by_immutable_id(immutable_id)`: by platform-assigned immutable id, stable across renames and versions.
- `.get_constraint(id)`, `.get_scalar(id)`, `.get_objective(id)`: typed retrieval.

## Other capabilities

- `scoring_design.summary()`: backend summary of the current snapshot.
- `scoring_design.show_objective_preview(objective_id)`: Jupyter-only formula/curve preview; plain text without IPython/matplotlib.
- Tags: `scoring_design.tags`, `.get_tag(id)`, `.create_tag(id, description=, color=)`, `.delete_tag(tag, force=False)`.
  Attach with `tags=` on `add_constraint`/`add_scalar`/`add_objective`; filter with `components.list(tags_all=..., tags_any=...)`.

## Discovery

`client.list_advanced_output_sets(...)`, `client.iter_advanced_output_sets(...)`, `client.get_advanced_output_set(sid)`.
