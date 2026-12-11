---
name: jinko-calibration-subsampling
description: >-
  Use when the simulated patients of a completed Jinkō Trial must be filtered or
  selected to match population-level targets, then emitted as a matched Vpop,
  or when a subsampling design is infeasible or a generation failed and needs a
  diagnosis and remedies. Creates, validates, runs, inspects, reuses, and edits
  virtual-population subsampling designs through the jinko-sdk. Do not use it to
  choose the scientific targets, filters, or algorithm settings, or to create or
  run the source Trial.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context`
  skill. Creating designs or generated Vpops requires write and run permissions in the Jinkō project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Subsampling SDK Workflows

Subsampling selects patients from the Vpop of a completed Trial to best match population-level targets. It creates no patient and does not calibrate the model.
In the API, a subsampling design is a `SubsamplingDesign` project item (`client.get_subsampling_design(...)`), and a subsampled Vpop is a `Vpop`.
Use `jinko-trial` to create, sanity-check, and run the source Trial, and `jinko-vpop` to inspect the generated Vpop.
Scientific choices belong to a workflow or domain expert, not this skill.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Canonical Flow

1. Get the Trial with `client.get_trial("tr-...")` and require `trial.status()["status"] == "completed"`. Take descriptor IDs and arms from `trial.descriptors.scalars.list()` and `trial.descriptors.categoricals.list()`, never from display labels. A descriptor has `id`, `display_name`, `arm`, and `labels`; a scalar has `unit`, a categorical has `levels`. Get one with `.get(id, arm=...)`.
2. Create the design, with its filters and population targets, through `trial.create_subsampling_design(...)`.
3. Read `design.diagnostics`; do not generate while it has errors. `design.diagnostics.errors().explain()` relates each error to its target or filter and to its source-Trial descriptor.
4. Call `design.generate_vpop(...)` with all simulated-annealing options. The returned Vpop is immutable.
5. Inspect the generated Vpops through `design.generated_vpops.list_with_details()`: it lists the current revision only.
   Reuse a compatible design with `design.set_trial(other_trial)` before it is used, or edit its typed components such as `design.marginals`.

## Project Folder Hygiene

Follow "Project folder hygiene" of `jinko-context`. Create remote project items only after confirmation, or when a script receives `--apply`.

## SDK Scripts

Without `--apply`, the first two commands are a dry run.

```bash
# Numeric filters, normal scalar marginals, and observables; --apply creates the design.
python -m jinko.cli.create_subsampling_design --trial-sid tr-... --numeric-filter age:Gte:18:treated --marginal-normal endpoint:12:2.5:treated --folder 2026-07-22-subsampling --create-folder --apply
# --apply checks diagnostics and creates the Vpop.
python -m jinko.cli.generate_subsampled_vpop --subsampling-design-sid sd-... --num-samples 100 --seed 42 --num-iterations 100 --iters-fixed-temperature 10 --replacement-rate 0.01 --boltzmann-constant 0.001 --apply
# Read-only: design content, diagnostics, source Trial, and the options/fitness of the Vpops of the current revision.
python -m jinko.cli.inspect_subsampling_design --subsampling-design-sid sd-... --content --diagnostics --generated-vpops
```

## Reference Routing

Read the reference before the matching work:

- `references/creating-and-editing.md`: create or edit a design, or point it at another Trial.
- `references/scalar-discovery-and-estimates.md`: read per-patient scalar values, or use platform-fitted law estimates.
- `references/generation-and-diagnostics.md`: generate a Vpop, or answer on an annealing option.
- `references/inspection.md`: inspect generated Vpops, their options and fitness, or an earlier design revision.
- `references/troubleshooting.md`: a design fails validation, a generation fails, or a match is poor.
