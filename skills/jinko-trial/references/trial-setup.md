# Trial Setup

## High-Level Create Pattern

```python
model = client.get_model("cm-...")
folder = client.get_folder_by_name("2026-06-15-trial-run", exact_match_only=True)
output_set = client.create_simple_output_set(model, ["Drug"])
output_set = output_set.move_to_folder(folder)
trial = client.create_trial(
    model,
    simple_output_set=output_set,
    # Optional inputs, when they already exist:
    vpop=client.get_vpop("vp-..."),
    protocol=client.get_protocol_design("pd-..."),
    advanced_output_set=client.get_advanced_output_set("sc-..."),
    data_tables=[client.get_data_table("dt-...")],
    folder=folder,
)
```

## Check, run, and wait

When creating or updating a trial, `python -m jinko.cli.setup_and_run_trial`
checks every component before `--run`. To run an existing trial without editing
it, check its current snapshot first:

```python
for name, details in trial.sanity().items():
    for detail in details if name == "dataTables" else [details]:
        if errors := detail["sanity"]["errors"]:
            raise RuntimeError(f"{name}: {errors}")
trial.run()
status = trial.wait_until_completed(timeout=1800, raise_on_error=True)
```

With `raise_on_error=True`, a trial that ends in `error` raises `RunError`; `error.status` holds the final status dict. A `stopped` trial returns. Without this flag, inspect `status["status"]` before reading results. The default polling interval is 2 seconds.

### Troubleshooting: "The following advanced outputs have errors"

The UI shows this error when the `scorings` report of `trial.sanity()` has errors, most commonly code `ADVANCED_OUTPUTS_ERRORS` (`SIMPLE_OUTPUTS_ERRORS` is the code for the simple output set, under `outputSet`). To reproduce it from the SDK:

```python
report = trial.sanity()
for check in report["scorings"]["sanity"]["errors"]:
    print(
        check["code"], check["reason"], check["items"]
    )  # items: affected component ids

for component in report["scorings"]["sanity"]["componentsSanity"]:
    if component["sanity"]:
        print(component["id"], component["sanity"])  # per-scalar/objective diagnostics
```

If this reports errors while the standalone `advanced_output_set.diagnostics` reports none, the formula parses but does not resolve in this trial's context.
The most common cause: the formula references a simple-output-set measure name (e.g. a measure that you named `T_auc`) instead of a raw model descriptor id. A typo gives the same two diagnostics: `"<name> is a timeseries..."` and `"...does not match any model species, parameter, compartment, reaction or ODE rate: <name>"`.
Follow `jinko-output-set`, `references/formula-language.md`: a formula resolves against model descriptors only, and reduces a time series with its own functions (`auc(T)`, `lastValue(T)`, `gmax(T)`, ...).
Fix the formula or the upstream asset, then re-run `trial.sanity()`: standalone diagnostics alone do not show that it is fixed.
