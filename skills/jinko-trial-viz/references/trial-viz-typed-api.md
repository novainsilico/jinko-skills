# TrialVisualization Typed API

## Create

```python
trial = client.get_trial("tr-...")
folder = client.get_folder_by_name("2026-06-15-analysis", exact_match_only=True)
viz = trial.create_empty_trial_visualization(folder=folder, name="My trial viz")
# Or from an existing JSON export:
viz = trial.create_trial_visualization_from_json("viz.json")
```

## Top-Level Options

```python
viz = viz.set_selected_arms(["control", "treated"])  # or None for default arm selection
viz = viz.clear_selected_arms()
viz = viz.set_equate_baseline(True)
viz = viz.set_time_unit("day")
```

## Time-Series And Scalars

```python
viz.timeseries.set_selectors(["Drug", "TumorVolume"])
viz.timeseries.add_selectors(["TumorVolume"])
viz.timeseries.get()  # current section payload
viz.scalars.set_selectors(["AUC", "Cmax"])
viz.scalars.add_selectors(["Cmax"])
```

For a median curve with a 5th–95th percentile band, edit the selected time series without replacing its other settings. The bounds are symmetric: `0.95` is the upper percentile, not the fraction of patients inside the band.

```python
series = viz.timeseries.get()
series["values"] = "median"
series["percentilesOptions"] = {
    "narrowRangeHighBoundPercentile": 0.75,  # 25th–75th
    "wideRangeHighBoundPercentile": 0.95,  # 5th–95th
}
viz = viz.timeseries.replace(series)
saved = viz.timeseries.get()
assert (
    saved["values"] == "median"
    and saved["percentilesOptions"] == series["percentilesOptions"]
)
assert not viz.sanity.has_errors()
```

## Scatter Plots

```python
# X-vs-Y: two variables across one or more arms.
viz.scatter_plots.add_x_vs_y_plot("AUC", "Cmax", arms=["control", "treated"])
# X-vs-X: one variable in a reference arm against the same variable in other arms.
viz.scatter_plots.add_x_vs_x_plot(
    "Drug",
    reference_arm="control",
    compare_arms=["treated"],
)
viz.scatter_plots.set_regression(show_line_equation=True, regression_type="linear")
```

For a plot shape not covered by `add_x_vs_x_plot`/`add_x_vs_y_plot`, read the current config with `viz.scatter_plots.get()`, edit it, and write it back with `viz.scatter_plots.set_config(...)`.

## Survival Analysis

```python
viz.survival_analysis.set_selectors(["time_to_progression"])
viz.survival_analysis.set_observation_window_from_start_until_end()
viz.survival_analysis.set_observation_window_from_start_until_time("PT30D")
viz.survival_analysis.set_confidence_interval(True)
```

## Contribution Analysis

```python
viz.contribution_analysis.set_selectors(["AUC"])
viz.contribution_analysis.set_quantile(0.5)
viz.contribution_analysis.set_input_baseline_only()
viz.contribution_analysis.set_all_baseline()
viz.contribution_analysis.set_custom_baseline(["WT"])
```

## Data Overlay

```python
table = client.get_data_table("dt-...")
viz.data_overlay.add_table(table, label="ObservedData", include=True)
viz.data_overlay.set_ranges_enabled(True)
```

- `add_table` also accepts a raw `{"coreItemId": ..., "snapshotId": ...}` reference instead of a `DataTable` handle. `label` may only contain letters, digits, `-`, `_`, or `:`.
- When the overlay already holds the table, `add_table` replaces it, with the options of the call. Use `set_tables([...])` to show the same table twice.
- `add_table` uses the revision of the table object you pass: an object loaded before an edit of the table still shows the older revision.

## Filters And Groups

```python
viz.filters.add_numeric("Dose", operator="Gte", value=1.0, arm="identity")
viz.filters.add_categorical("route", levels=["iv"], arm="identity")
viz.groups.set_group_by_arm(True)
viz.groups.add_scalar_bin_count_grouping("AUC", reference_arm="identity", count=4)
```

Also: `viz.filters.add_patient_list(...)`, `viz.groups.add_scalar_*_grouping(...)`, and `viz.groups.add_categorical_grouping(...)`.

## Sanity

```python
diagnostics = (
    viz.sanity
)  # or viz.sanity_at(revision, only=["timeseries", "scatterPlots"])
if diagnostics.has_errors():
    print(diagnostics.errors())
```

A data-overlay warning names the table in `entry.items` and keeps its tag in `entry.reason`. For `VisualizationArmsNotFound` and `VisualizationOutputsNotFound`, `entry.details` names the arms or outputs that the table has no data for.

`diagnostics.for_field("timeseries", "scalars")` filters an already-fetched view client-side, without a new `only` request to the API.

## Retrieving Content

```python
content = viz.content()  # typed TrialVisualizationWithMetadata
payload = content.model_dump(mode="json", by_alias=True, exclude_none=True)
```
