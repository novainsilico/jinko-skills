# Changelog

## 1.26.0 (2026-12-07)

### Highlights

- `jinko-calibration-subsampling` now diagnoses an infeasible design or a failed generation and proposes remedies.
- The exported-trial check accepts wider differences: time series pass at an integrated relative error of `1e-3`, and scalars also pass at an absolute difference of `1e-9` in the reported unit.

### Skills

#### Added

- `jinko-calibration-subsampling`: a troubleshooting reference covers the design diagnostics errors, a failed `generate_vpop`, and a poor match read from `subsampling_fitness`, with the remedies to propose to the user. The skill now triggers on a request to diagnose a subsampling design or generation.

#### Changed

- `jinko`: the router now sends vpop subsampling and its diagnosis to `jinko-calibration-subsampling`.
- `jinko-task-export-trial`: the acceptance thresholds of the exported-trial check are relaxed, in line with the SDK. The structural guards and the solver settings do not change.
- The public Jinkō skills now carry trigger-first descriptions, a uniform prerequisite block, and the same reference layout: the files that agents read live in `references/`, and the tests in `tests/`. Some reference paths changed, for example in `jinko-task-literature-search`.
- `jinko-context`: it now holds the project folder hygiene that the other skills follow, and its folder script previews a creation unless you pass `--apply`. The script loads `.env` only when `python-dotenv` is installed.

### SDK

#### Changed

- The exported-trial check accepts a time series at an integrated relative error of at most `1e-3`, and a scalar at an absolute difference of at most `1e-9` in its reported unit or its existing relative threshold. Tight pairs use the same absolute alternative. Summaries record the new thresholds, and reports of earlier comparisons keep their recorded thresholds and verdicts.

Skills in this release require `jinko-sdk>=1.26,<2.0`.

## 1.25.0 (2026-12-04)

### Highlights

- Heta import converts `@TimeSwitcher` times more faithfully: full precision in the model and the report, a `period` of 0 or less as a one shot, and times that follow an arm override when they name a `@Const`.

### Skills

#### Changed

- `jinko-task-import-model`: the Heta reference states that a `@TimeSwitcher` with a `period` of 0 or less fires once at `start`, as Heta does, and that the report warns with `W_TRIGGER_PERIOD_NONPOSITIVE`.

### SDK

#### Changed

- The README lists every optional extra of `jinko-sdk` in one table, with the use of each.

#### Fixed

- `heta2jinko`: a `@TimeSwitcher` with a `period` of 0 or less converts as a one-shot event at `start`, as Heta reads it, instead of failing the conversion. The report warns with `W_TRIGGER_PERIOD_NONPOSITIVE`.
- `heta2jinko`: trigger times keep every declared digit, in the Jinkō model files and in the report. A switcher at 150.0208 d reached Jinkō as 150.021 d.
- `heta2jinko`: a switcher time that names a `@Const` now emits the Jinkō parameter of that constant, so an arm that overrides it moves the event, as a Heta scenario moves the switcher. A bounded series keeps its count, and the report says so. An arm that sets a linked period to 0 or less is refused with `E_TRIGGER_DEGENERATE`.

Skills in this release require `jinko-sdk>=1.25,<2.0`.

## 1.24.0 (2026-12-03)

### Highlights

- Simple output sets gain `add_measure`: add one measure with keyword arguments instead of building a measure dict.
- Breaking: `create_trial` and `create_calibration` no longer take `solving_*` arguments. Create the item, then call `edit_solving_options({...})` with only the options to change.
- Breaking: the population-calibration problem file renames its keys: `priors` to `initial_values`, `pdu` to `random_effect_parameters`, and `pdk` to `covariates`.
- New `jinko-task-annotate-model` skill and `jinko-annotate-model` command: group model components by scientific tags from evidence you select in the project.

### Skills

#### Added

- `jinko-task-annotate-model`: new skill that annotates a model with scientific scoped tags from References, Documents, and Extracts you select, through the `jinko-annotate-model` command.
- `jinko-output-set`: documents `add_measure` as the first way to add a measure, and the measure dicts of `create_simple_output_set`, `add_measures`, and `replace_all_measures` as the raw path for several measures in one save.
- `jinko-vpop`: documents `create_vpop_design_from_model` (and its new client form) for a design pre-filled from the `i::vpop` inputs of a model, whose marginals are placeholders to replace before generating.

#### Changed

- `jinko-trial`, `jinko-calibration-cmaes`: a new trial or calibration uses the model's solving options; override some of them with `edit_solving_options({...})` after creation.
- `jinko-calibration-subsampling`, `jinko-vpop`: state that the generated-vpop listings cover the current design revision only, and document `list_all_with_details()` for every revision, with its cost and its ten-vpop limit per revision.
- `jinko-task-cmaes`: holds the Scale bounds default, scale every plain `obsId`, and ask the user before scaling a log-scale or zero-target observable.
- `jinko-calibration-cmaes`, `jinko-model`, `jinko-output-set`, `jinko-trial`, `jinko-vpop`: corrections from the Jinkō training QA, including the event occurrence count, `AcceptBoth` on conflicting ODEs, how the weighted score combines data tables and objectives, the Scale bounds range, the data table entries of `trial.sanity()`, and the patient format of `create_vpop`.

### SDK

#### Added

- `SimpleOutputSet.add_measure(output, name=..., at=..., across_time=..., from_time=..., until_time=..., origin=...)`: add one measure with keyword arguments, validated before any request.
- `design.generated_vpops.list_all()` and `list_all_with_details()`: list the vpops generated from every revision of a subsampling or vpop design, most recent first.
- `JinkoClient.create_vpop_design_from_model(model, ...)`, next to `Model.create_vpop_design_from_model()`.
- `jinko-annotate-model` command: annotate a model with scientific scoped tags from the project evidence you select, through a named provider.

#### Changed

- Breaking: `create_trial` and `create_calibration` no longer accept `solving_*` arguments, on the client or the model. A new trial or calibration uses the model's solving options; call `trial.edit_solving_options({...})` or `calibration.edit_solving_options({...})` to override some of them.
- Breaking: the population-calibration problem file renames its keys: `priors` to `initial_values`, `pdu` to `random_effect_parameters`, `pdk` to `covariates`, `prior` to `initial_value`, and `prior_omega` to `initial_omega`.
- `create_pop_calibration` no longer checks the observation times against the model's solving times. The engine solves each patient at the times of the observation table, and the server reports invalid times.

#### Fixed

- A scalar trial descriptor is now accepted as a subsampling observable in `Trial.create_subsampling_design` and `design.observables.create`, instead of raising a `TypeError`.
- Request bodies and printed dumps now use the API field names, so editing a vpop design with a Weibull marginal no longer fails on its `lambda` field.
- A stored measure without an `origin` now reads back as `origin=None` instead of `"OnEachArm"`, which hid a measure for which the platform computes no scalar.

Skills in this release require `jinko-sdk>=1.24,<2.0`.

## 1.23.0 (2026-11-27)

### Highlights

- `simple_solve` now raises `SimpleSolveError` when the server reports a failed solve, instead of returning an output with an error set. This is a breaking change.
- The waits on trials and calibrations accept `raise_on_error=True` and raise `RunError` when a run ends in error, so a failed run stops the flow before you read results.
- A simple output set measure that has a `function` now gets an `origin`, so its name appears in the trial results.

### Skills

#### Changed

- `jinko-model`: the validation reference shows how to handle a failed solve with `SimpleSolveError`, and states the override format: a MathJS formula with units in `u(...)`, or a plain number read in the unit of the component. A component `definition` is a display string and is not a valid override.
- `jinko-trial`: the setup reference and the workflow pass `raise_on_error=True` to `wait_until_completed()` before reading results, and the documented default polling interval is now 2 seconds.
- `jinko-calibration-cmaes`: the running and polling reference passes `raise_on_error=True` to `wait_until_completed()` and explains what `RunError` holds.
- `jinko-trial-viz`: the skill states what a new visualization already contains, how `data_overlay.add_table` replaces a table that is already in the overlay, and how to read data overlay warnings, including which ones are informational.
- `jinko-output-set`: the simple output set reference explains that a measure with a `function` needs an `origin`, documents the `default_origin` argument, and shows how to dump typed content with `by_alias=True` to keep the API keys.
- `jinko-reference`: the SDK workflow reference shows how to save the image of a highlight with `highlight.file`.
- `jinko-task-import-model`: the NONMEM references describe the supported explicit infusions, the supplied reference table, and the residual error weights that the report identifies.
- `jinko-document`: when no upload payload exists locally, for example on a new clone or for a document published by someone else, the skill tells you to start the local mirror from the export and what to repair first: a bare Jinkō link that came back with a label, and an image that came back with its Jinkō file URL.

### SDK

#### Added

- `RunError`, raised by the waits on trials, calibrations, and population calibrations when you pass `raise_on_error=True` and the run ends in error. The exception holds the final status in `status`, and a stopped run still returns.
- `default_origin` on simple output set creation, `add_measures`, and `replace_all_measures`. It fills the `origin` of each measure that has a `function` and no `origin`. Pass `None` to send the measures as given.
- `SimpleSolveOutput.raise_for_error()`, to raise on a failed solve after you read the error yourself.

#### Changed

- `simple_solve` raises `SimpleSolveError` when the server reports a failed solve. The exception holds the output in `output`. Pass `raise_on_error=False` to get the output back and read `error` yourself. This is a breaking change.
- The NONMEM import handles more control streams: explicit infusion rates in arms and per-patient slots, numeric subject IDs that match across files, and more residual error weights in the report. It refuses mixed rate modes, several infusion routes, modeled bioavailability with explicit rates, and fitted subjects with no matching data subject, with the offending rows named.

#### Fixed

- Saving the settings of a raw file no longer fails on the empty 204 answer of the server; the new settings are read back.
- `data_overlay.add_table` replaces a data table that the overlay already holds, with the options of the call, instead of adding it twice. Use `set_tables` to show the same table twice.
- Trial visualization sanity entries gain a `details` field that names the arms or outputs a data table has no data for.
- `Highlight.file` returns a `File`, like `Reference.file`, so you can save the image with `save_content_to_file`. It returns `None` for a highlight with no image.
- A simple output set measure that has a `function` and no `origin` is sent with `origin="OnEachArm"`. Without it, the platform read the measure as a plain output, computed no scalar, and lost its name in the trial results.
- The `inspect_output_set`, `inspect_data_table`, `inspect_protocol_design`, and `inspect_subsampling_design` commands dump JSON with the API keys, for example `AcrossTime` instead of `AcrossTime_1`.

Skills in this release require `jinko-sdk>=1.23,<2.0`.

## 1.22.0 (2026-11-26)

### Highlights

- Export a Jinkō trial to a SED-ML experiment in a COMBINE archive, run it with tellurium, and check that it reproduces the Jinkō results. A SED-ML experiment can also be previewed and imported into Jinkō.
- An imported NONMEM model with repeated doses now gives the right number of doses. This needs Jinkō 2026.10.13 or later.
- A Heta platform whose scenarios turn an event off now converts: each such event gets an activation parameter and an override per arm.

### Skills

#### Added

- `jinko-task-export-trial`: SED-ML is a new trial target, next to Julia and Heta. It packages the trial as a COMBINE archive, runs it with tellurium, and compares the results with Jinkō. `references/sed-ml.md` gives the steps and every refusal.
- `jinko-task-import-model`: preview a SED-ML experiment, an OMEX archive or a `.sedml` file with its SBML, review it, and upload only the approved items. `references/sed-ml.md` gives the steps and every refusal.

#### Changed

- `jinko-task-export-trial`: shorter workflow. The verdicts, the stop, and the check options moved to `references/julia.md`.
- `jinko-task-import-model`: the Heta reference drops the ODE pair and `events_active` from the known gaps, describes the activation parameter that a switched-off event gets, and says that the check drops the Jinkō points of a switched-off time event and treats two spellings of one unit as equal.
- `jinko-task-import-model`: the NONMEM conversion map states that the dose event carries the total dose count, the first dose included.
- `jinko`: the routing lists the new import sources and export targets.

#### Fixed

- `jinko-calibration-cmaes`: the calibration reference no longer points outside the skill package. It names the advanced output set reference of the `jinko-output-set` skill instead of a link that did not resolve once installed.

### SDK

#### Added

- SED-ML and COMBINE archive tools, installed with the `sedml` extra: package a fetched trial and the SBML export of its model as a COMBINE archive, run the archive in a pinned tellurium environment, compare the results with Jinkō, and preview an archive before an approved upload. Unsupported semantics are refused by name.
- `heta2jinko` converts a Heta switcher that `active: false` or a scenario's `events_active` turns off. The converter adds a `<switcher>_active` parameter, gates the event on it, and sets it on every arm.

#### Changed

- The trial check accepts a curve whose integrated relative error is at most 1e-4 or whose largest absolute difference is at most 1e-12 in the reported output unit, per patient and arm. A larger event shift passes only with one recorded event, complete observations, and agreement of two tight runs. Data-table objectives, constraints, and weighted scores are computed in Python.
- `jinko2julia fetch` downloads each data table without its scoring mapping only with `--original-tables`.
- `heta2jinko` lists each ODE in the conversion report, with its left side, its right side pair, and its Heta process unit.

#### Fixed

- `heta2jinko` checks the right side of an ODE like a reaction rate: an undeclared symbol is now refused at conversion instead of failing on upload, and a constant or an output read only by an ODE gets the right tag.
- `heta2jinko` gives a concentration-species override in a scenario its own unit, so the arm and the model state the value in the same unit.
- `heta2jinko` puts every `saveat` point on the scenario grid from 0. A grid that no longer fits the 1000-point cap is refused with a message that names float noise as a likely cause, and a range such as `0:0.1:1` is expanded in exact decimals.
- `heta2jinko check` drops the Jinkō rows that a switched-off time event adds, and compares units by quantity, so `nanomol / L` and `nmole * liter ** -1` no longer count as a mismatch. The report lists both.
- `nonmem2jinko` emits the total dose count in the dose event, the first dose included. A converted model with repeated doses gave one dose too few on Jinkō 2026.10.13 and later.

Skills in this release require `jinko-sdk>=1.22,<2.0`.

Older releases: https://github.com/novainsilico/jinko-skills/releases
