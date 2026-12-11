---
name: jinko-trial-viz
description: >-
  Use when the user wants to create, update, inspect, or fetch a Jinkō trial
  visualization (trial viz, TrialVisualization): time-series plots, scalar
  result plots, scatter plots, contribution analysis, survival analysis, data
  overlays, or the current visualization JSON.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Creating or patching trial visualizations requires write access to the Jinkō project.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Trial Visualization Workflows

`jinko-trial` owns trial execution, result downloads, and calculated plot data (`trial.results.aggregate_*`): do not create a visualization only to read data.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Core Workflow

Prefer the typed API over raw requests.

1. Resolve the trial: `trial = client.get_trial(trial_sid)`.
2. After explicit user confirmation, create the visualization, bound to the trial: `viz = trial.create_empty_trial_visualization(folder=..., name=..., description=...)`. Jinkō fills each section that the creation payload leaves out. This call sends none, so the visualization starts with up to five time series and five scalars of the trial, once the trial has run, and, when the trial has data tables, a data overlay with them and ranges on. Read `viz.content()` before you add to a section.
3. Configure each plot section through its typed subservice. Each has `get()`/`clear()` and setters that patch only that section: call a setter again to reconfigure it. Read `references/trial-viz-typed-api.md` for the setters and their arguments.
   - `viz.timeseries` for time-course outputs.
   - `viz.scalars` for scalar result distributions and central-location plots.
   - `viz.scatter_plots` for X-vs-X arms or X-vs-Y variables.
   - `viz.survival_analysis` for time-to-event visualizations.
   - `viz.contribution_analysis` for tornado-style sensitivity/contribution views.
   - `viz.data_overlay` / `viz.patients_overlay` when observed data or patient-level data should appear.
   - `viz.filters` / `viz.groups` for scoping and grouping.
   - `viz.set_selected_arms(...)`, `viz.set_equate_baseline(...)`, `viz.set_time_unit(...)` for top-level options.
4. Run and print `viz.sanity` after every create or update. Return failure and fix the visualization when it reports errors. The `Details` column names the arms or outputs of a data-overlay warning. `VisualizationArmsNotFound` and `VisualizationOutputsNotFound` are informational when a table covers only some arms or outputs: report them, and do not change the visualization to clear them.

## SDK Surface

- Creation, bound to a trial: `trial.create_empty_trial_visualization(folder=, name=, description=, version=)` or `trial.create_trial_visualization_from_json(data, ...)`.
- Metadata lookup: `client.list_trial_visualizations(...)`, `client.iter_trial_visualizations(...)`, `client.get_trial_visualization(sid)`.
- Full typed content: `viz.content(revision=...)`.
- Diagnostics: `viz.sanity` / `viz.sanity_at(revision, only=[...])`, with `.errors()`, `.warnings()`, `.has_errors()`, `.for_field(...)`, `.by_field()`.

## SDK Script

Use the script for repeatable create, update, get, list, and sanity operations through the typed API.

```bash
python -m jinko.cli.trial_viz list --limit 20
python -m jinko.cli.trial_viz create --trial-sid tr-... --name "My trial viz" --timeseries Drug --scalar AUC
python -m jinko.cli.trial_viz create --trial-sid tr-... --name "My trial viz" --timeseries Drug --scalar AUC --apply
python -m jinko.cli.trial_viz get --trial-viz-sid tv-... --output-file viz.content.json
python -m jinko.cli.trial_viz update --trial-viz-sid tv-... --scatter-xvsy "AUC,Cmax,control,treated" --apply
python -m jinko.cli.trial_viz sanity --trial-viz-sid tv-... --only timeseries --only scatterPlots
```

For scatter, overlay, filter, or grouping configuration beyond the script's flags, use the typed subservices in Python.

## Project Folder Hygiene

- Create the visualization in the folder of the trial or in a dedicated analysis folder.
- Pass a folder id or exact folder name through the script's `--folder`, or `folder=folder` on `create_empty_trial_visualization(...)`.
- An explicit folder that cannot be resolved is an error: never create the visualization in the project root instead.
- For an additional plot on the same analysis, call the section's setter on the existing visualization instead of creating a duplicate.

## Output Expectations

After a create or update, report:

- TrialVisualization SID, core item id, snapshot id, revision when available, and URL when available.
- Plot sections created or patched.
- Any sanity errors or warnings, with the backend field names.

On retrieval, return or save the full JSON content if the user needs to inspect, diff, or reuse plot settings.
