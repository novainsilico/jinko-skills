---
name: jinko-model
description: >-
  Use when the user wants to create or edit a Jinkō computational model (QSP,
  PK/PD), add or change components, apply input, source, or output tags,
  configure unit checking, combine two models and resolve their conflicts, or
  debug model diagnostics or simple_solve errors. Builds and edits the model
  through the jinko-sdk: parameters, compartments, species, ODEs, reactions,
  dosing events, algebraic rules, units, solving options, and tags. To import a
  model from another tool, use jinko-task-import-model; to run trials, use
  jinko-trial.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Model creation/editing requires write access to the Jinkō project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Model SDK Workflows

Scope: SDK mechanics and model validity, not biological plausibility.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Required Workflow

1. Edit a supplied model rather than create a new one. Create one only when needed, in a dedicated folder, with `client.create_empty_model()`. To import an SBML, SimBiology XLSX, or Monolix file, follow `jinko-task-import-model`. `model.replace_from_file()` replaces the content of an existing model from such a file: it creates a new version and drops the component tags. An import may rename components, change units, or leave inputs without values: review it with the steps below.
2. Before proposing edits, retrieve the model and inspect its components, tags, units, solving options, diagnostics, and unit-checking mode (`model.get_unit_check()`).
3. Set the unit-checking mode with `model.set_unit_check("UnitCheckAndConvertAllSpeciesToExtentUnits")`. Do not select another mode unless a human explicitly directs it after the consequences are explained.
4. Give every directly declared numeric value a unit: numeric parameter formulas, compartment volumes, and species initial conditions. Give a literal inside a formula its unit with `u(...)`, for example `13.2 * u(L/h) * scale`. A derived parameter may omit its declared unit only when it is not an output: declare the unit of every `output` parameter, including `dimensionless`, or results report the raw number in a composite unit. Check non-trivial units against diagnostics and the SDK table: `python -c 'from importlib.resources import files; print(files("heta2jinko").joinpath("data", "units_static_info.json").read_text())'`. Read `references/unit-pitfalls.md` before building a model with non-substance states (volumes, cell counts, dimensionless) or literal physiological values, and for the errors that pass creation and fail in diagnostics or results.
5. Attach the built-in platform tags. They already exist: do not recreate them, and create declarations only for other, custom tags.
   - `i::vpop`: inputs that vary across virtual patients.
   - `i::protocol`: inputs that vary across protocol arms or scenarios, including the dose amount, first dose time, dose interval, and number of doses of a dosing event.
   - One evidence-backed source tag for each applicable value-bearing input: `s::knowledge`, `s::arbitrary`, or `s::to-calibrate`. Leave an uncertain input untagged and report it for review. Never assign `s::calibrated` during construction; it records an accepted calibration result.
   - `output`: important time-series outputs to plot or calibrate against.

   Across the whole model, which `python -m jinko.cli.validate_model_readiness --model-sid cm-...` checks by default: no component with `output` is an error, because nothing can be plotted, measured, or calibrated against; no component with `i::protocol` (no protocol arms) or with `i::vpop` (no variation across virtual patients) is a warning, correct only for a model meant to be single-arm and deterministic.
6. Attach a traceability link to every value-bearing input tagged `s::knowledge`. Prefer, in this order: the Extract that holds the value, the Reference that holds the Extract, then any other project item that produced the value. Use an external DOI or URL only when the project holds no such item, and report every external link for review. To upload a missing source PDF as a Reference and create its Extracts before you link, use `jinko-reference`; put them in the folder that the project's folder convention gives for References.
7. Use high-level SDK methods, and `model.components.batch(version="...")` for related component changes. For a model generated from code or a specification, keep a declarative JSON target: `python -m jinko.cli.sync_model_to_target --model-sid cm-... --target target.json` diffs it against the latest model version (dry run), and `--apply --base-snapshot <id>` commits only the real changes. Its `--help` gives the target format.
8. Re-fetch the model, require no error diagnostics, and run `simple_solve()` for representative `output` components. After adding or changing an event, request the affected component, inspect its values around the trigger, and report whether the expected update occurred.

After modeling, you may suggest `jinko-task-annotate-model` to group components by scientific tags. Start it only if the modeler asks.

To read a method signature, call `help()` on the object the client returns, for example `help(type(model))` or `help(model.simple_solve)`. The SDK has no `jinko.model` module.

Prefer `python -m jinko.cli.create_minimal_model`, `python -m jinko.cli.tag_model_components`, and the commands of steps 5 and 7 to long ad-hoc snippets. All are dry-run by default and mutate only with `--apply`.

For ISO 8601 duration conversions, use `from jinko.iso8601 import Duration`, for example `Duration.parse("P1M").to_timedelta()`. Solving times accept `timedelta` or ISO strings: `model.set_solving_times(t_max=timedelta(days=28), t_step="P1D", additional_periods=[{"t_max": "P7D", "t_step": timedelta(hours=1)}])`.

## Reference Routing

- `references/model-components.md`: component batching, tags, events, formulas, and algebraic rules. Its "Keep piecewise outputs continuous" section applies to every `?:` formula on an output, such as a log with a floor.
- `references/unit_docs.md`: unit semantics, conversion behavior, and the list of units.
- `references/model-validation.md`: diagnostics and readiness checks.
- `references/model-combination.md`: read before `combine_with`, and to read or resolve `model.conflicts`.

## Slow solves and solver failures

For a timeout, a non-finite result, or a `simple_solve` of at least 15 seconds, use `jinko-task-debug-solving-errors`. Do not change solver settings automatically.
