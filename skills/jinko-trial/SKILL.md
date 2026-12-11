---
name: jinko-trial
description: >-
  Use when the user wants to set up a Jinkō in-silico trial from a model with an
  optional vpop, protocol, data table, or advanced output set, launch it and
  wait for completion, inspect a completed trial, download time series or scalar
  results as DataFrames, or get scalar distributions, quantile bands, survival
  curves, tornado, or scatter data to draw plots. Creates, sanity-checks, runs,
  and polls trials through the jinko-sdk, and computes plot data. To configure a
  stored TrialVisualization, use jinko-trial-viz.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context` skill. Creating/running trials requires write and run permissions in the Jinkō project. Result DataFrame conversion requires pandas; raw ZIP/CSV download works without pandas. Drawing plots requires matplotlib and pandas in the active Python environment.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Trial SDK Workflows

Create upstream assets with their own skills: `jinko-model`, `jinko-vpop`, `jinko-protocol`, `jinko-data-table`, and `jinko-output-set` (simple and advanced output sets).

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Minimum Trial

- A computational model.
- Solving options: the model defaults, unless an override is explicitly provided.
- A simple output set: the component time series to save and visualize. Create it with `client.create_simple_output_set(model, model.time_dependent_ids())` unless explicit output ids were requested. Measure shapes and advanced output sets: `jinko-output-set`.

Optional inputs: vpop, protocol design, data table design(s), advanced output set (scoring design).

## Sanity Constraints

Do not launch while `trial.sanity()` reports errors. It is the trial-context check that the Jinkō UI runs before launch, and the source of truth for launch-readiness. The standalone checks of the upstream skills (`validate_scoring_formula`, `client.validate_scoring_condition`, `scoring_design.diagnostics`) see one asset in isolation: never use them in its place.

Typical constraints that trial sanity reports:

- The computational model cannot have sanity errors.
- All descriptors in the protocol, in the vpop, and in data-table `obsId` columns must correspond to model components.
- All data-table `armScope` values must correspond to protocol arms when a protocol is used.
- The advanced output set must resolve against this trial's model outputs and simple output set. This can fail here (`ADVANCED_OUTPUTS_ERRORS`) even when the standalone validation of `jinko-output-set` passed.

On sanity errors, show them and ask whether the user wants help fixing the upstream asset.

## Core SDK Methods

- Create trial: `client.create_trial(model, data_tables=..., vpop=..., protocol=..., simple_output_set=..., advanced_output_set=...)`.
- Data tables: pass them through `data_tables=`. Before you create the trial, require `metadata.public.validForFitnessFunction is True` on each data table; reject `False`, missing, and malformed values.
- Point an existing trial to edited components: `trial.set_components(model=..., protocol=..., vpop=..., simple_output_set=..., advanced_output_set=..., data_tables=..., version="...")`. A trial keeps the exact Snapshot of each component, so an edit of the model or protocol does not reach the trial until this call. It saves a new trial version on the same SID. Components that you do not give stay unchanged; `data_tables` replaces the complete list. Then run `trial.sanity()` and `trial.run()` again.
- Solving options: a new trial uses the model's. To override some, call `trial.edit_solving_options({...})` after creation, with only the options to change. `trial.get_solving_options()` returns raw ISO 8601 duration strings, and `trial.get_solving_options(duration_format="timedelta")` returns `timedelta` values. Focused edit: `trial.set_solving_times(t_max=timedelta(days=28), t_step="P1D")`, with either representation.
- Pre-launch sanity check (required before `run()`): `trial.sanity()` returns a raw `dict` (the JSON response, not a typed object) with one component report per key: `model`, `protocol`, `vpop`, `outputSet` (simple output set), `scorings` (advanced output set), `dataTables`, `solvingTimes`. Each report has `["sanity"]["errors"]`, `["sanity"]["warnings"]`, and `["sanity"]["componentsSanity"]` for per-component detail. `dataTables` is a list of `{"coreItemId": ..., "sanity": {...}}` entries, one per data table with an issue; it is empty when all are clean, and `coreItemId` can be missing.
- Run: `trial.run()`. Poll before you read results: `trial.wait_until_completed(timeout=1800, raise_on_error=True)`.
- Discover time series: `trial.output_ids()`. Discover scalars and arms: `trial.results.summary()`.
- Download as pandas: `trial.results.timeseries({...}).to_dataframe()` and `trial.results.scalars([...]).to_dataframe()`. Without pandas, use `TabularDownload.raw_bytes`; result payloads may be CSV or zipped CSV.
- Calculated plot data, read-only and typed: `trial.results.aggregate_scalars(...)`, `aggregate_timeseries(...)`, `tornado_sensitivity(...)`, `survival_analysis(...)`, `scalars_per_population(...)` (scatter). Query the trial directly: do not create a TrialVisualization just to read data. By default, draw the frames with the Jinkō plot style (`jinko.plotting`), which matches the web app plots.
- Keep time series and scalars starting with `__jinko` for solver-performance diagnosis. They are not scientific outputs: exclude them from endpoint calculations, calibration, and scientific trajectory comparisons. They may differ between equivalent runs. `__jinkoAllocationMiB` measures cumulative allocation, not peak RAM.

## Project Folder Hygiene

Follow "Project folder hygiene" of `jinko-context`. Pass `folder=folder` to trial creation calls. For simple output sets, create them first and then move them with `output_set.move_to_folder(folder)`.

## Retry And Reuse Hygiene

- For one user request, keep one named local setup script and update it: no `run_v2.py`, `run_v3.py`, or similar copies.
- When a trial or output set fails validation, inspect and repair the existing item first. Re-run `trial.sanity()` after the repair.
- When you iterate on the same experiment (a model fix, a protocol change, corrected data), edit the upstream item, then call `trial.set_components(...)` on the existing trial with a version name. Do not create a new trial for each model or protocol version: earlier trial versions keep their results for comparison.
- Create a new trial or output set only when the user requests an independent scenario, the existing item is immutable/incompatible, or a repair would destroy a result the user asked to preserve. State the reason when you create a replacement.

## SDK Scripts

- `jinko.cli.find_completed_trial_results`: lists trials, finds the first completed one, prints its summary, and downloads TimeSeries and Scalar results to pandas DataFrames.
- `jinko.cli.setup_and_run_trial`: creates a simple output set, creates a trial from model plus optional assets, sanity-checks, optionally runs, polls, and optionally downloads results. With `--trial-sid`, it saves a new version of the existing trial with the given components (named with `--version-name`), keeps the trial's simple output set, and replaces its measures only when `--output-id` is given. Without `--output-id`, a new trial measures the time-dependent variables of the model.

```bash
python -m jinko.cli.find_completed_trial_results --limit 20 --output-dir trial-results
python -m jinko.cli.setup_and_run_trial --model-sid cm-... --output-id Drug
python -m jinko.cli.setup_and_run_trial --model-sid cm-... --output-id Drug --folder 2026-06-15-trial-run --create-folder --apply --run
python -m jinko.cli.setup_and_run_trial --trial-sid tr-... --model-sid cm-... --version-name "model v3: fixed dosing timing" --apply --run
python -m jinko.cli.setup_and_run_trial --model-sid cm-... --output-id Drug --vpop-sid vp-... --protocol-design-sid pd-... --data-table-sid dt-... --apply --run --download-results
```

## Reference Routing

- `references/trial-setup.md`: trial creation, reading the `trial.sanity()` report, the wait, and troubleshooting of `ADVANCED_OUTPUTS_ERRORS`/"The following advanced outputs have errors".
- `references/trial-results.md`: completed-trial discovery and result downloads.
- `references/trial-plot-data.md`: read it before you compute plot data. Typed `trial.results` calls, filters, groups, and DataFrames.
- `references/trial-plots.md`: figures in the Jinkō style (time series, scalar distributions, tornado, survival, scatter).

## Patient and arm solving errors

`trial.results.errors()` returns the patientId, armId, and error CSV through `TabularDownload`. A running trial may have incomplete errors.
For slow runs, timeouts, or a subset of failed patients/arms, use `jinko-task-debug-solving-errors`: its command `python -m jinko.cli.debug_solving --trial-sid tr-... --telemetry --out <new-directory>` collects the evidence without starting a trial. Failed subjects may have no telemetry. Preserve the original failure inventory and successful controls.
