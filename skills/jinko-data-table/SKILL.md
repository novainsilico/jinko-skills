---
name: jinko-data-table
description: >-
  Use when the user wants to upload observed data for trial overlays or
  calibration objectives from CSV, SQLite, or a pandas DataFrame, check
  data-table schema columns, inspect existing data tables, or verify
  metadata.public.validForFitnessFunction. Do not use it for output sets; use
  jinko-output-set.
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context` skill. Creating data tables requires write access to the Jinkō project. DataFrame creation requires pandas.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Data Table SDK Workflows

Trial overlays and calibration objectives use the same row schema.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Scope

- Create with `client.create_data_table_from_csv()` (CSV files or bytes), `client.create_data_table_from_sqlite()` (SQLite files or bytes), or `client.create_data_table_from_dataframe()` (pandas DataFrames).
- Inspect with `get_data_table()`, `content()`, `summary()`, `validate()`, and `export()`.
- Follow "Project folder hygiene" of `jinko-context`.

## Fitness Function Validity

A Trial (`jinko-trial`) or a Calibration takes a data table through its `dataTableDesigns`. After you create, update, or retrieve such a table, read `content = data_table.content()` and check `content.metadata.public.validForFitnessFunction` when available. Require `True` before you create or launch the downstream item. If the SDK returns raw dictionaries, use `content.get("metadata", {}).get("public", {}).get("validForFitnessFunction")`. The SDK scripts support both shapes. A point-value overlay table may upload successfully and still fail the trial launch sanity.

## Update an existing data table

To correct or extend the observed data of the same experiment, update the existing data table. Create a new one only for a different dataset, for example another study or endpoint.

- `data_table.replace_csv(csv_text, version="<short name>")` replaces the data with new CSV content. `replace_sqlite(sqlite_bytes, version=...)` does the same for SQLite. The SID, mappings, and earlier versions stay.
- `data_table.update_mappings(mappings, version=...)` changes only the mappings.
- A Trial or Calibration keeps the data-table Snapshot that it was given. Call `trial.set_components(data_tables=[data_table], version=...)` or the same method on the Calibration to use the new version. `data_tables` replaces the complete list.

## Row Schema

Read `assets/data-table.json` before changing CSV structure, and when checking required columns.

| Row shape | Required columns |
|---|---|
| Point value | `obsId`, `time`, `value` |
| Range | `obsId`, `time`, `narrowRangeLowBound`, `narrowRangeHighBound` |

- Optional columns include `unit`, `armScope`, `wideRangeLowBound`, `wideRangeHighBound`, `weight`, and `experimentRef`.
- `time` is an ISO-8601 duration string, for example `PT0S`, `PT6H`, or `P1D`.
- When a point-value row has wide bounds, provide both and require `wideRangeLowBound < value < wideRangeHighBound`.

Point-value sample (`values.csv`), for trial overlays:

```csv
obsId,time,value,unit,armScope,wideRangeLowBound,wideRangeHighBound,weight,experimentRef
Drug,PT0S,0.0,mol,iv_low_dose,-0.1,2,1,toy-observation
Drug,PT6H,0.55,mol,iv_low_dose,0,2,1,toy-observation
```

Range sample (`ranges.csv`), for calibration objectives:

```csv
obsId,time,narrowRangeLowBound,narrowRangeHighBound,unit,armScope,wideRangeLowBound,wideRangeHighBound,weight,experimentRef
Drug,PT0S,0.05,0.1,mol,iv_low_dose,0,0.2,1,toy-calibration
Drug,PT6H,0.4,0.7,mol,iv_low_dose,0,2,1,toy-calibration
```

## SDK Scripts

Run them from the project folder.

- `jinko.cli.create_data_table`: validates every CSV row in a dry run: run it first. It creates the data table with `--apply`. Use `--allowed-obs-id`, `--require-unit`, `--require-experiment-ref`, and `--require-fitness` for calibration inputs. With `--data-table-sid dt-...`, it runs the same row checks, replaces the data of that data table, and saves a new version named with `--version-name`.
- `jinko.cli.inspect_data_table`: enforces fitness compatibility with `--require-fitness`.

```bash
python -m jinko.cli.create_data_table --source extracted.csv --allowed-obs-id Drug --require-unit --require-experiment-ref --require-fitness --apply
python -m jinko.cli.create_data_table --source ranges.csv --method csv --folder 2026-06-15-fit-data --create-folder --apply
python -m jinko.cli.create_data_table --source values.csv --method dataframe --apply
python -m jinko.cli.create_data_table --source corrected.csv --data-table-sid dt-... --version-name "fix Drug units" --require-fitness --apply
python -m jinko.cli.inspect_data_table --data-table-sid dt-... --fitness --validate
```
