# Creating and Editing a Subsampling Design

## Creation

Pass descriptor objects to the builders: an object carries its arm.

```python
age = trial.descriptors.scalars.get("age", arm="treated")
marker = trial.descriptors.scalars.get("marker", arm="treated")
sex = trial.descriptors.categoricals.get("sex", arm="treated")

design = trial.create_subsampling_design(
    numeric_filters=[age.gte(18)],
    categorical_filters=[sex.in_levels(["female"])],
    marginals=[marker.normal(mean=12.0, standard_deviation=2.5, weight=1.0)],
    observables=[marker],
    name="example-subsampling",
)
```

Each creation argument has the name of its `design.*` service below. Use raw dicts only when the typed builder cannot express an API field.

## Target families

| Need | Builder/service |
| --- | --- |
| Numeric inclusion/exclusion | `ScalarTrialDescriptor.eq/neq/lt/lte/gt/gte`; `design.numeric_filters` |
| Categorical inclusion | `CategoricalTrialDescriptor.in_levels`; `design.categorical_filters` |
| Scalar distribution | `scalar.uniform/normal/normal_truncated/log_normal/weibull/mixture`; `design.marginals` |
| Categorical distribution | `categorical.categorical(...)`; `design.categoricals` |
| Scalar relationship | `scalar.correlate_with(...)`; `design.correlations` |
| Survival curve | `scalar.survival(...)`; `design.survivals` |
| Target moments/ranges | `scalar.summary_statistic(...)`; `design.summary_statistics` |
| Scalar retained for review | `ObservableBuilder` or a descriptor/id; `design.observables` |

- Categorical filters and targets are backend/version-dependent (the older UI guide calls them unsupported): create the design and require clean diagnostics before generation.
- `scalar.log_normal(mean=..., standard_deviation=..., base=...)` takes `mean` and `standard_deviation` on the `log_base(value)` scale, not physical values: a target median of 1e-3 with `base=10` is `mean=-3`. Compute them with `math.log(value, base)`, and state the physical median back before you create the design. Likewise, the `LogUniform` `lowBound` and `highBound` of the source Vpop design are `log_base(min)` and `log_base(max)` (`jinko-vpop`).
- `scalar.mixture(...)` component `weight` values are relative, not probabilities, and need not sum to 1. Use positive round integers: `2` and `1` for a 2:1 split, not `0.6666667` and `0.3333333`.

## Safe edits and reuse

For small changes, use the typed services (`design.marginals.create_*`, for example) and the persisted handles that they return: they preserve immutable IDs and existing content.

```python
marginal = design.marginals.find("marker", arm="treated")[0]
marginal.set_distribution_normal(mean=13.0, standard_deviation=2.0)
design.numeric_filters.create_gte("age", value=21, arm="treated")
```

- Each edit creates a new design revision.
- `design.edit(...)` is an advanced API: use it only to replace a complete component slice.
- Call `design.set_trial(other_trial)` only when every referenced descriptor/arm pair is compatible with the new Trial, then read the diagnostics again.
- The platform may require that a design that has already generated a Vpop be duplicated, not repointed.
