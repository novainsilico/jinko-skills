# Creating a Calibration

## `Calibration` body

| Field | Required | Notes |
|---|---|---|
| `parameters` | yes | `CalibrationParameter[]` |
| `dataTableDesigns` | yes | `DataTableDesign[]` (may be empty array only if `scoringDesignId` supplies objectives) |
| `computationalModelId` | no | `{coreItemId, snapshotId}` |
| `protocolDesignId` | no | `{coreItemId, snapshotId}` |
| `scoringDesignId` | no | advanced output set ref |
| `measureDesignId` | no | simple output set ref |
| `coreVersion` | no | engine version pin |
| `calibrationOptions` | no (practically required) | `CalibrationOptions` |
| `calibrationOptionsOverride` | no | `CalibrationOptionsOverride`, all-nullable |
| `solvingOptions` | no | `SolvingOptions` |
| `solvingOptionsOverride` | no | `SolvingOptions` |

## `CalibrationParameter`

| Field | Default | Notes |
|---|---|---|
| `id` | — | required, sbml-id |
| `logTransform` | `false` | changes only the coordinates of `mean` and `std` (`SKILL.md`, "Minimum Calibration") |
| `mean` | — | nullable |
| `std` | — | nullable |
| `minBound` | `-inf` | nullable |
| `maxBound` | `+inf` | nullable |

## `dataTableDesigns[]` (`DataTableDesign`)

| Field | Notes |
|---|---|
| `dataTableId` | `{coreItemId, snapshotId}` |
| `include` | bool |
| `options.label` | sbml-id, names the generated fitness function |
| `options.weight` | default 1, ≥0 |
| `options.logTransformWideBounds` | observable id list |
| `options.timeTolerance` | ISO 8601 duration string, such as `PT2H` |

Each `logTransformWideBounds` entry (the UI's **Scale bounds** option) is a model id; a row is scaled when its `obsId` references exactly that one id: the `obsId` itself for a plain id, `X` for `log10(X)`, and nothing for `A + B`. It acts on a row that lacks either wide bound. The narrow range is the target, or `narrowRangeLowBound` to `narrowRangeHighBound` when the row gives them.

Without Scale bounds, the wide range is the narrow range ± 1 in the observable's unit. With it, about half to twice the narrow range.

Scale bounds misbehaves in two cases:

- An observable already on a log scale, such as a `log10` concentration: half to twice a log value is not a relative tolerance on the physical value.
- A target of 0: the wide range has almost no width, so any deviation gives a huge negative row score that swamps the other objectives.

In typed SDK calls, the key is `log_transform_wide_bounds` (`SKILL.md`, "Create"). To scale every observable but some:

```python
exempt = {"log10_viral_load"}  # observables not to scale
scaled_obs_ids = sorted({row["obsId"] for row in data_table.export()} - exempt)
```

After creation, read `calibration.content()["dataTableDesigns"]` and verify the stored `options.logTransformWideBounds` holds the intended set. The `jinko.cli.create_cmaes_calibration` script lists every `obsId` string as written, or none with `--no-scale-data-table-bounds`. That suits plain `obsId`s. For a table with a formula `obsId`, or to choose the list, build the data table designs in Python, with the bare model ids.

## `CalibrationOptions`

| Field | Bounds | Default | Required in schema |
|---|---|---|---|
| `seed` | 0–4294967295 | `0` | yes |
| `thresholdWeightedScore` | any | `1` | yes |
| `populationSize` | 2–100 | — | no (functionally required) |
| `numberOfIterations` | 1–100000 | — | no (functionally required) |
| `stagnationAbsoluteTolerance` | ≥0 | 0.001 | no |
| `stagnationBurnInPeriod` | 1–100000 | 100 | no |
| `stagnationIterationWindowSize` | 1–100 | 25 | no |
| `stagnationRelativeTolerance` | ≥0 | 0.001 | no |

The typed SDK requires `seed` and `thresholdWeightedScore` to construct `CalibrationOptions`: pass them explicitly.

`optimizationWeightedScore` is the score of one patient, that is one candidate parameter set. Each `obsId` of a fitness data table is one objective at the table `options.weight`, and each objective of the advanced output set has its own weight (see `jinko-output-set`, `references/advanced-output-set.md`). So at equal weights, a table with many `obsId`s outweighs an output set with one objective. A weight of 0 adds nothing.

Calibration maximizes the score. Its mathematical maximum is `1`, so the default `thresholdWeightedScore=1` is the full-score target. Calibration stops when a patient exceeds the configured threshold.

## Raw creation

The payload takes the camelCase fields of the tables above:

```python
payload = {
    "parameters": [...],  # CalibrationParameter fields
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
    "calibrationOptions": {...},  # CalibrationOptions fields
    "coreVersion": "...",
}
calibration = client.create_calibration_from_json(
    json_content=payload, folder=folder, name="sdk-calibration"
)
```
