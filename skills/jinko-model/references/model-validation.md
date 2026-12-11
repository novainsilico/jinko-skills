# Model Validation

## Diagnostics

```python
for entry in model.diagnostics.errors():
    diagnostic = entry.diagnostic
    print(entry.component.id, diagnostic.code, diagnostic.severity, diagnostic.message)
```

## Simple Solve

```python
from jinko import SimpleSolveError

try:
    result = model.simple_solve(timeseries_ids=["Drug"])
except SimpleSolveError as failure:
    print(failure.output.error)  # the server message
    raise
```

A failed solve raises `SimpleSolveError`. To read the error without an exception, pass `raise_on_error=False` and check `result.error`.

An override is a MathJS formula with units in `u(...)`, such as `{"k_el": "19.0 * u(1/day)"}`, or a level name for a categorical parameter. A plain number, such as `"19.0"`, is read in the unit of the component. Do not pass a component's `definition`: it is a display string, such as `"19.0 1 / day"`, and the solve fails on it.

`python -m jinko.cli.validate_model_readiness` is the reusable check. Pass every mandatory tag as `--require-tag`; without one, the script reports only that the diagnostics and solve checks passed, and does not claim full readiness:

```bash
python -m jinko.cli.validate_model_readiness --model-sid cm-... --timeseries-id Drug --require-tag Drug=output
```

Pass `--allow-nondefault-unit-check` only after an explicit human decision authorized another checked mode for that model.

If diagnostics or solve errors appear, report them to the user and ask whether they want the model fixed.
