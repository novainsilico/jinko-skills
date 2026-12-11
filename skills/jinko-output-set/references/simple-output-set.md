# Simple output set (measure design)

## Add one measure: `add_measure`

| Kind | Call |
| --- | --- |
| The output as a time series | `add_measure("Drug")` |
| Value at the first or last simulated time | `add_measure("Drug", at="TStart")`, `add_measure("Drug", at="TEnd")` |
| Value at a given time | `add_measure("Drug", at="PT4H")` |
| Value over the whole simulation | `add_measure("Drug", across_time="Auc")` |
| Value over a window | `add_measure("Drug", across_time="Max", from_time="PT2H", until_time="PT8H")` |

- `at` takes `"TStart"`, `"TEnd"`, or a time: an ISO 8601 duration or a model descriptor id.
- `across_time` takes `"Min"`, `"Max"`, `"TimeOfMax"`, `"TimeOfMin"`, `"Avg"`, `"Auc"`, `"MaxSlope"`, `"MinSlope"`, `"Amplitude"`, `"EndMinusStart"`, or `"HalfLife"`.
  `from_time` alone ends the window at the end of the simulation; `until_time` alone starts it at the start.
- `name` is the measure name in the Trial results. Set it when you read the results by name.
- `origin` defaults to `"OnEachArm"`. `"DifferenceVsControl"` and `"RatioVsControl"` compare each arm with its control arm.
  It applies to a measure with `at` or `across_time` only.
- `version` names the saved version.

The method raises `ValueError` before any request when the arguments do not fit: both `at` and `across_time`, a window without `across_time`, an unknown value, or an empty string.
It saves the set at each call. `add_measures` saves several measures together: pass it measure dicts (below).

## Measure dict schema (raw path)

`create_simple_output_set`, `add_measures`, and `replace_all_measures` take a list of measures in the API shape.
Each entry is a bare output-id string (shorthand for `{"timeseriesId": <id>}`) or a dict; one list can mix both.
Only the fields you provide are sent; the others keep the platform defaults.

- `timeseriesId` *(required)*: the model output id to measure.
- `name`: custom measure name.
- `origin`: `"OnEachArm"`, `"DifferenceVsControl"`, or `"RatioVsControl"`.
  A measure with a `function` needs an `origin`. Without one, the platform reads it as a plain output: it computes no scalar for the `function`, and the `name` does not appear in the Trial results.
  The SDK methods fill it with their `default_origin` argument, `"OnEachArm"` unless you pass another value; `default_origin=None` sends the measures as given.
  The raw JSON path sends your JSON as it is, so set `origin` there.
- `function`: how the scalar is computed from the output time series.
  - Point in time: `{"PointAtTime": "TStart"}` (first simulated time), `{"PointAtTime": "TEnd"}` (last simulated time), or `{"PointAtTime": {"At": "PT4H"}}` (a given time, as an ISO 8601 duration).
  - Across time, with both keys required: `{"AcrossTime": {"CrossTimeMeasure": "Auc", "ObservationWindow": "FromStartUntilEnd"}}`. `CrossTimeMeasure` takes the `across_time` values above.
  - `ObservationWindow` takes `"FromStartUntilEnd"`, `{"FromTimeUntilEnd": "PT2H"}`, `{"FromStartUntilTime": "PT8H"}`, or `{"FromTimeUntilTime": {"TStart": "PT2H", "TEnd": "PT8H"}}`.

Example: `{"timeseriesId": "Drug", "name": "Drug_end", "function": {"PointAtTime": "TEnd"}}`.

## Creation

`client.create_simple_output_set(model, measures, name="PK outputs", folder=folder)`, or equivalently `model.create_simple_output_set(measures, ...)`.

Raw JSON escape hatch: `client.create_simple_output_set_from_json(json_content=..., json_file_path=..., name=..., folder=..., description=..., version=...)`.

## Inspecting and editing

- `output_set.content()`: full structured definition (source model reference, measures, metadata). There is no `.summary()`.
  It is a pydantic object: dump it with `.model_dump(mode="json", by_alias=True)` to get the API keys, such as `AcrossTime` instead of `AcrossTime_1`.
- `output_set.measures`: the measures list only.
- `output_set.replace_all_measures(measures)`: discard the existing measures, write exactly the given entries.
- `output_set.add_measures(measures)`: append one or more measure dicts in one save.
- `output_set.remove_measures(names=..., immutable_ids=..., timeseries_ids=...)`: remove every measure that matches any selector; at least one selector family is required.
- `output_set.update_measure(selector, by="name"|"immutable_id", new_timeseries_id=..., new_name=..., new_origin=..., new_function=..., new_immutable_id=...)`: update one measure.
  An omitted `new_*` argument leaves the field unchanged; `None` clears it.

## Discovery

`client.list_simple_output_sets(...)`, `client.iter_simple_output_sets(...)`, `client.get_simple_output_set(sid)`.
