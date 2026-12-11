---
name: jinko-protocol
description: >-
  Use when the user wants to compare doses, schedules, administration routes,
  treatment activation flags, or treatment combinations across the arms of a
  Jinkō protocol. Designs or edits multi-arm protocol designs through the
  jinko-sdk, by overriding model input values per arm. When the dosing logic or
  the inputs do not exist in the model yet, use jinko-model first; to run
  trials, use jinko-trial.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context` skill. Creating or editing protocol designs requires write access to the Jinkō project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Protocol SDK Workflows

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Separation Of Concerns

- The model defines the dosing: dosing events, dose parameters such as `Dose`, schedule parameters such as interval, duration, or start time, categorical parameters for treatment activation, route, or administration mode, and the formulas that interpret those inputs.
- The protocol defines arms, assigns arm-specific values to those model inputs, and sets the control-arm relationships. It encodes no dosing mechanics.
- If a needed override key does not exist as a model input, switch to `jinko-model` first and add the model component or dosing logic there.

## Core Rules

- Prefer `client.create_protocol_design(arms, model=model)` when a model is available: the design then carries the model snapshot reference.
- Use `client.create_protocol_design_from_csv(csv_file_path=...)` when arms come from a spreadsheet. `arm`, `control`, `active`, and `weight` are the metadata columns; the platform maps all other columns to overrides. It takes no `model` argument: to link a model, use `client.create_protocol_design(arms, model=model)` with an explicit arm list.
- An override `key` must target a protocol-runnable model input, such as `Dose` or `route` in the toy model.
- The `tMax` and `tStep` keys override the solving times per arm, as `assets/protocol.json` shows. Use them when arms need different time horizons or output resolutions.
- Write formulas as strings, for example `"1.0"`, `"iv"`, or `"PT24H"` depending on the target component.
- Edit the arms of an existing design with `protocol.arms` (`get`, `create`, `set_control`, `set_active`, `set_weight`, `set_override`, `delete`, `compare_overrides`), not by replacing the raw design payload.
- Require explicit confirmation or script `--apply` before creating or updating project items. Run a script without `--apply` first: it is a dry run.
- Follow "Project folder hygiene" of `jinko-context`.

## Arm Shape

- `armName`: stable arm identifier.
- `armOverrides`: list of `{ "key": "<model-input-id>", "formula": "<arm-specific-value>" }` entries.
- `armIsActive`: usually `true`.
- `armWeight`: usually `1` unless weighted simulations are intentional (for calibration).
- `armControl`: `null` for the comparator arm, or its name for an arm compared against it. Set it when comparing arms.

Read `assets/protocol.json` when validating the arm payload shape.

## SDK Scripts

Run them from the project folder. `arms.csv` and `arms.json` are files that you write: `assets/toy_protocol_arms.json` shows the shape of `arms.json`.

- `jinko.cli.create_protocol_design`: creates a three-arm protocol design, optionally linked to a model. Its default arms are those of `assets/toy_protocol_arms.json`: `iv_low_dose` is the control of `po_mid_dose` and `iv_high_dose`.
- `jinko.cli.edit_protocol_design_arms`: upserts arms and overrides on an existing design through `protocol.arms`. It keeps the arms and overrides that the input omits: remove one with an explicit `protocol.arms.delete(...)` or `arm.remove_override(...)` call.
- `jinko.cli.inspect_protocol_design`: prints the protocol content or a concise arm summary.

```bash
python -m jinko.cli.create_protocol_design --model-sid cm-...
python -m jinko.cli.create_protocol_design --model-sid cm-... --folder 2026-06-15-regimens --create-folder --apply
python -m jinko.cli.create_protocol_design_from_csv --csv arms.csv --apply
python -m jinko.cli.edit_protocol_design_arms --protocol-design-sid pd-... --arms arms.json --apply
python -m jinko.cli.inspect_protocol_design --protocol-design-sid pd-... --summary
```

Read `references/protocol-design.md` for a sample `arms.csv` and the SDK calls: create, create from CSV, export as CSV, and edit arms.
