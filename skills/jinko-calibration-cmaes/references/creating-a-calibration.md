# Creating a Calibration

## `Calibration` body

| Field | Required | Notes |
| --- | --- | --- |
| `parameters` | yes | `CalibrationParameter[]` |
| `dataTableDesigns` | yes | `DataTableDesign[]` (may be empty array only if `scoringDesignId` supplies objectives) |
| `computationalModelId` | no | `{coreItemId, snapshotId}` |
| `protocolDesignId` | no | `{coreItemId, snapshotId}` |
| `scoringDesignId` | no | advanced output set ref |
| `measureDesignId` | no | simple output set ref |
| `coreVersion` | no | engine version pin — **no typed kwarg, use raw creation** |
| `calibrationOptions` | no (practically required) | `CalibrationOptions` |
| `calibrationOptionsOverride` | no | `CalibrationOptionsOverride`, all-nullable — **no typed kwarg, use raw creation** |
| `solvingOptions` | no | `SolvingOptions` — **no typed kwarg, use `calibration.edit_solving_options({...})` after creation** |
| `solvingOptionsOverride` | no | `SolvingOptions` — **no typed kwarg, use raw creation** |

## `CalibrationParameter`

| Field | Default | Notes |
| --- | --- | --- |
| `id` | — | required, sbml-id |
| `logTransform` | `false` | |
| `mean` | — | nullable |
| `std` | — | nullable |
| `minBound` | `-inf` | nullable |
| `maxBound` | `+inf` | nullable |

### Log-transformed priors

`logTransform` changes **only the prior distribution coordinates**:

| Field | `logTransform: false` | `logTransform: true` |
| --- | --- | --- |
| `mean` | normal-prior mu for `x` | normal-prior mu for `log10(x)` |
| `std` | normal-prior sigma for `x` | normal-prior sigma for `log10(x)` |
| `minBound`, `maxBound` | bounds for `x` | still bounds for `x` (not log coordinates) |

Therefore, for a log-transformed positive parameter with a desired
base-10-log centre `m`, send `mean=m`, not `10**m`; the corresponding original
scale centre is `10**m`. Do not use natural-log (`ln`) values: the platform
uses `log10`. Avoid calling `mean` the arithmetic mean on the original scale;
it is the normal-distribution mu in the coordinate stated above.

If prior bounds are supplied in log10 coordinates, convert each bound back to
physical coordinates before creation. For example, a prior with log10 bounds
`[-3, 1]` must be sent as `min_bound=10**-3` and `max_bound=10**1`, not as
`min_bound=-3` and `max_bound=1`. Before launch, verify that `10**mean` lies
between the physical bounds and that calibration sanity has no
`MIN_BOUND_GREATER_THAN_MEAN_LOG` or `MAX_BOUND_LOWER_THAN_MEAN_LOG` warning.

## `dataTableDesigns[]` (`DataTableDesign`)

| Field | Notes |
| --- | --- |
| `dataTableId` | `{coreItemId, snapshotId}` |
| `include` | bool |
| `options.label` | sbml-id, names the generated fitness function |
| `options.weight` | default 1, ≥0 |
| `options.logTransformWideBounds` | observable id list |
| `options.timeTolerance` | ISO 8601 duration string, such as `PT2H` |

`logTransformWideBounds` is the API field behind the UI's **Scale bounds**
option. Each entry is a model id; a row is scaled when its `obsId` references
exactly that one id: the `obsId` itself for a plain id, `X` for `log10(X)`,
and nothing for `A + B`. It acts on a row that lacks either wide bound. The
narrow range is the target, or `narrowRangeLowBound` to `narrowRangeHighBound`
when the row gives them.

Without Scale bounds, the wide range is the narrow range ± 1 in the observable's
unit. With it, about half to twice the narrow range; a target of 0 gives almost
no width.

Scale bounds misbehaves in two cases:

- An observable already on a log scale, such as a `log10` concentration: half
  to twice a log value is not a relative tolerance on the physical value.
- A target of 0: the wide range has almost no width, so any deviation gives a huge
  negative row score that swamps the other objectives.

In typed SDK calls, use the Pythonic key `log_transform_wide_bounds`:

```python
exempt = {"log10_viral_load"}  # observables not to scale
observed_ids = sorted({row["obsId"] for row in data_table.export()} - exempt)
data_table_design = {
    "data_table": data_table,
    "include": True,
    "options": {
        "weight": 1.0,
        "log_transform_wide_bounds": observed_ids,
    },
}
```

After creation, read `calibration.content()["dataTableDesigns"]` and verify the
stored `options.logTransformWideBounds` holds the intended set. The
`jinko.cli.create_cmaes_calibration` script lists every `obsId` string as
written, or none with `--no-scale-data-table-bounds`. That suits plain
`obsId`s. For a table with a formula `obsId`, or to choose the list, build the
data table designs in Python as above, with the bare model ids.

## `CalibrationOptions`

| Field | Bounds | Default | Required in schema |
| --- | --- | --- | --- |
| `seed` | 0–4294967295 | `0` | yes |
| `thresholdWeightedScore` | any | `1` | yes |
| `populationSize` | 2–100 | — | no (functionally required) |
| `numberOfIterations` | 1–100000 | — | no (functionally required) |
| `stagnationAbsoluteTolerance` | ≥0 | 0.001 | no |
| `stagnationBurnInPeriod` | 1–100000 | 100 | no |
| `stagnationIterationWindowSize` | 1–100 | 25 | no |
| `stagnationRelativeTolerance` | ≥0 | 0.001 | no |

The OpenAPI contract marks `seed` and `thresholdWeightedScore` as required while
also declaring defaults. The typed SDK therefore requires values when constructing
`CalibrationOptions`; callers should pass them explicitly rather than assume the
server will fill them. `populationSize` and `numberOfIterations` have no declared
defaults.

`optimizationWeightedScore` is the score of one patient, that is one candidate
parameter set. Each `obsId` of a fitness data table is one objective at the
table `options.weight`, and each objective of the advanced output set has its
own weight (see `references/advanced-output-set.md` in the `jinko-output-set`
skill). So at equal weights, a table with many `obsId`s outweighs an output set
with one objective. A weight of 0 adds nothing.

Calibration maximizes the score. Its mathematical maximum is `1`, so the
default `thresholdWeightedScore=1` is the full-score target. Calibration stops
when a patient exceeds the configured threshold.

## Solving options

A new calibration uses the model's solving options. To override some of them,
call `calibration.edit_solving_options({...})` after creation, with only the
options to change.

## Creation patterns

**Typed, model-scoped:**
```python
calibration = model.create_calibration(
    parameters=[
        {
            "id": "k_elim",
            "mean": -1.0,
            "std": 0.5,
            "log_transform": True,
            "min_bound": 0.001,
            "max_bound": 10.0,
        }
    ],
    data_tables=[data_table_design],
    protocol=protocol,
    advanced_output_set=scoring_design,
    calib_seed=42,
    calib_threshold_weighted_score=1.0,
    calib_number_of_iterations=100,
    calib_population_size=12,
)
```

**Typed, client-scoped:**
```python
calibration = client.create_calibration(
    model=model,
    data_tables=[data_table_design],
    parameters=[...],
    advanced_output_set=scoring_design,
    calib_seed=42,
    calib_threshold_weighted_score=1.0,
)
```

**Raw fallback** (required for `calibrationOptionsOverride`, `solvingOptionsOverride`, `coreVersion`):
```python
payload = {
    "parameters": [
        {
            "id": "k_elim",
            "mean": -1.0,
            "std": 0.5,
            "logTransform": True,
            "minBound": 0.001,
            "maxBound": 10.0,
        }
    ],
    "dataTableDesigns": [
        {
            "dataTableId": {
                "coreItemId": data_table.core_id,
                "snapshotId": data_table.snapshot_id,
            },
            "include": True,
            "options": {"weight": 1, "logTransformWideBounds": ["Drug", "Metabolite"]},
        }
    ],
    "computationalModelId": {
        "coreItemId": model.core_id,
        "snapshotId": model.snapshot_id,
    },
    "calibrationOptions": {
        "seed": 42,
        "thresholdWeightedScore": 1.0,
        "numberOfIterations": 100,
        "populationSize": 12,
    },
    "coreVersion": "...",
}
calibration = client.create_calibration_from_json(
    json_content=payload, folder=folder, name="sdk-calibration"
)
```

## Cross-references

- Data table `validForFitnessFunction` check: `jinko-data-table`.
- Advanced output set objectives/constraints: `jinko-output-set`.
