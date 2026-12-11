---
name: jinko-calibration-cmaes
description: >-
  Use when the user needs the SDK mechanics of building or driving a Jinkō
  CMA-ES Calibration object. Creates, runs, polls, and inspects CMA-ES
  calibrations through the jinko-sdk: fitness sources from data tables or an
  advanced output set, CMA-ES options, parameter priors, and the performance and
  results payloads. Do not use it to choose calibration settings or to run a
  calibration from a specification; use jinko-task-cmaes.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context`
  skill. Creating and running calibrations requires write and run permissions.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō CMA-ES Calibration SDK Workflows

The `Calibration` API is CMA-ES only: no type or method discriminator exists. "Subsampling" is an unrelated VPop-generator feature, not a calibration type.
This skill is pure SDK mechanics: no defaults, no diagnostics, no when-to-calibrate guidance.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Minimum Calibration

- `parameters`: priors to calibrate (required, ≥1).
- At least one fitness-function source (required): `dataTableDesigns` (data table must report `metadata.public.validForFitnessFunction: True`, see `jinko-data-table`) and/or an advanced output set with objectives (see `jinko-output-set`). This skill creates neither input.
- `CalibrationOptions`: `seed` and `thresholdWeightedScore` are schema-required and have contract defaults `0` and `1`; `populationSize` and `numberOfIterations` have no contract defaults and are functionally required. Pass all four explicitly when reproducibility policy requires it.
- `mean` and `std` are the normal-prior mu and sigma of `x`, or of `log10(x)` with `log_transform=True` (never `ln`). For a log10 centre `m`, send `mean=m`, not `10**m`, and do not call `mean` the arithmetic mean on the original scale. `min_bound` and `max_bound` always stay physical values of `x`: send log10 bounds `[-3, 1]` as `min_bound=10**-3` and `max_bound=10**1`. Before launch, verify that `10**mean` lies between the bounds and that calibration sanity has no `MIN_BOUND_GREATER_THAN_MEAN_LOG` or `MAX_BOUND_LOWER_THAN_MEAN_LOG` warning.
- `options.log_transform_wide_bounds` of a fitness data table is the UI's **Scale bounds** option: the model ids whose rows get a wide range that scales with the target. List them from the calibration specification (`jinko-task-cmaes`).

## Create

Read `references/creating-a-calibration.md` before you create a calibration: field tables, Scale bounds, score and weights, and the raw payload.

```python
model = client.get_model("cm-...")
data_table = client.get_data_table("dt-...")
scaled_obs_ids = ["Drug"]  # model ids to scale, from the specification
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
    data_tables=[
        {
            "data_table": data_table,
            "include": True,
            "options": {
                "weight": 1.0,
                "log_transform_wide_bounds": scaled_obs_ids,
            },
        }
    ],
    calib_seed=42,
    calib_threshold_weighted_score=1.0,
    calib_number_of_iterations=100,
    calib_population_size=12,
)
```

- `client.create_calibration(model=model, ...)` is equivalent. Both also take `protocol=`, `simple_output_set=`, and `advanced_output_set=`.
- `calibrationOptionsOverride`, `solvingOptionsOverride`, and `coreVersion` have no typed kwarg: use `client.create_calibration_from_json(json_content=payload)` or `client.calibrations.create_raw(payload)`.
- A new calibration uses the model's solving options. To override some of them, call `calibration.edit_solving_options({...})` after creation, with only the options to change.
- Set solving times after creation with `calibration.set_solving_times(t_max=timedelta(days=28), t_step="P1D")`; each duration may be a `timedelta` or an ISO 8601 string.
- A calibration keeps the exact Snapshot of each component. After you edit the model, protocol, output sets, or data tables, update the existing calibration with `calibration.set_components(model=..., protocol=..., simple_output_set=..., advanced_output_set=..., data_tables=..., version="...")` and run it again. This saves a new calibration version on the same SID. Components that you do not give stay unchanged; `data_tables` replaces the complete list. Do not create a new calibration for each component version.
- Follow "Project folder hygiene" of `jinko-context`.

## Run & Poll

Read `references/running-and-polling.md` before you run, stop, or poll a calibration: `.get_sanity()`, `.status()`, `JobStatus`, and the `StoppingReason` values.

```python
calibration.run()
final_status = calibration.wait_until_completed(timeout=3600, raise_on_error=True)
```

## Results

Read `references/results-and-inspection.md` before you read results or monitor progress: every accessor returns an unparsed dict.

## SDK Scripts

- `jinko.cli.create_cmaes_calibration`: owns parameter encoding, fitness-table eligibility, bound scaling, creation, and post-creation sanity. Dry run by default: run it first. `--apply` creates. It requires `--iterations` and `--population-size`, and uses the contract defaults for an omitted `--seed` or `--threshold-weighted-score`.
- `jinko.cli.run_calibration`: with `--apply`, performs the pre-launch sanity, launches the calibration, and waits for a terminal state.
- `jinko.cli.inspect_calibration`: prints raw `performance`, `results_summary`, `objective_weights`, and `sorted_patients` JSON, and writes it with `--output-dir`.

```bash
python -m jinko.cli.create_cmaes_calibration --model-sid cm-... --data-table-sid dt-... --parameter "k_elim:-1.0:0.5:0.001:10.0:log" --seed 42 --threshold-weighted-score 1.0 --iterations 100 --population-size 12 --folder 2026-07-07-calib --create-folder --apply
python -m jinko.cli.run_calibration --calibration-sid ca-... --apply --timeout 3600
python -m jinko.cli.inspect_calibration --calibration-sid ca-... --performance --results-summary --objective-weights --output-dir calib-results
```
