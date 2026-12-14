# Changelog

## 1.27.0 (2026-12-14)

### Highlights

- The public skills no longer ship Python scripts. Every command they run now lives in the `jinko-sdk` package and is called with `python -m`, so the skills install from the Claude plugin directory and the code is tested and versioned with the SDK.

### Skills

#### Added

- `jinko-model`, `jinko-context`, `jinko-task-cmaes`, `jinko-task-define-param-to-calibrate`, `jinko-task-export-model`, `jinko-task-import-model`, `jinko-task-ichm15-planning`, `jinko-task-ichm15-evidence-submission`, `jinko-task-literature-search`, `jinko-task-trial-data-scoping`, `jinko-task-paper2model`, `jinko-solution-and-product-guide`, `jinko-webapp`: the commands these skills run now ship with `jinko-sdk`. Call them with `python -m jinko.cli.<command>` for Jinkō work, or `python -m jinko_evidence.<module>` for PubMed and ClinicalTrials.gov searches. Five skills that need no Jinkō credential now declare the SDK version they require.

#### Changed

- The skills now use `JINKO_API_KEY` only. The session-code path is gone: when no key is set, the agent asks you to add one to `.env`. `jinko-sdk-setup` shows a sample `.env` block instead of shipping a file.
- `jinko-task-annotate-model` no longer reads provider keys from your shell or `.env`. It names the key each provider needs, and the command stops before it sends anything when the key is missing.
- The text of the public skills is shorter: tutorials, repeats, and explanations that did not change what the agent does are gone. Commands, flags, names, numbers, thresholds, and gates are unchanged. Sample CSV and `.env` files are now blocks inside the Markdown of their skill.
- The published repository keeps only its most recent changelog entries, with a link to the GitHub Releases for older versions.

### SDK

#### Added

- Each request now sends a `User-Agent` that names the SDK version, the Python version, the runtime, the operating system, and the architecture. Pass `request_source="my-tool"` to a client or transport to add an `app/<source>` token, and the SDK's own console scripts add a `cli/<script>` token.
- `client.get_project()`, `client.update_project(name=..., description=...)`, and `client.set_project_picture(...)` read and change the name, description, and picture of the project the client is bound to.
- New console scripts and modules for the work the skills used to carry: `jinko-apply-calibration-labels`, `jinko-bundle-app`, `jinko-check-no-skill-leak`, `jinko-create-minimal-model`, `jinko-export-check`, `jinko-heta-import`, `jinko-import-check`, `jinko-manage-folders`, `jinko-paper2model-report`, `jinko-post-calib-uq`, `jinko-search-model-library`, `jinko-sync-model-to-target`, plus the `jinko_evidence` package for PubMed and ClinicalTrials.gov searches.
- `jinko-annotate-model` now ships its scientific tag catalog: `--catalog` is optional and overrides it.

#### Changed

- `client.search(...)` builds its result table faster.

Skills in this release require `jinko-sdk>=1.27,<2.0`.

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

Older releases: https://github.com/novainsilico/jinko-skills/releases
