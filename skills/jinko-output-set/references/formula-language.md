# Advanced-output-set formula language

## What formulas reference

Advanced-output-set formulas resolve against the **trial's model descriptors** (species, parameters, compartments, reactions, ODE rates): the ids that `model.time_dependent_ids()` and `model.components` return.

They do **not** resolve against simple-output-set measure names (e.g. a measure that you named `T_auc`). Such a name parses standalone, then fails `trial.sanity()` with `ADVANCED_OUTPUTS_ERRORS`, with the same two diagnostics as a typo: `"<name> is a timeseries. A numerical value is expected instead. You should use a time reduction function."` and `"The following IDs do not match any model species, parameter, compartment, reaction or ODE rate: <name>"`. When you see both for a name that should resolve, check whether it is a simple-output-set measure.

## Core syntax

- Function calls: `f(...)`. All function names are **lowercase** (`auc`, `avg`, `gmax`). A wrong case raises the generic `Could not parse <Name> as a valid function name`, e.g. for `Max(a, b)`. `max(a, b)` parses, but it is a plain 2-argument elementwise max, not a time reduction: do not use it in place of `gmax`.
- Operators, in precedence order (highest to lowest): `(...)`/`f(...)` > `!` (factorial) > `^` > unary `-` > `*`, `/` > `+`, `-` > `cond ? valIfTrue : valIfFalse`.
- Unit literals such as `u(unit)` are **not accepted**: do not use `u(...)` to make a hard-coded number unit-safe.
- Random draws: `rnorm(seed, index, mean, stdev)`, `runif(seed, index, min, max)`; not SBML-exportable.
- Categorical casing: `case ID of { value1 -> a; value2 -> b; _ -> c }`.
- `delay(y, delta)` (`y` at `time - delta`, or the initial condition of `y` when `time - delta < tmin`; a negative `delta` is a runtime error) is a model-definition construct: not usable in advanced-output-set formulas.

### Conditions (constraints, objective filters, `ifThenElse`)

Precedence, highest to lowest: `(...)` > `not` > `xor` > `==`, `!=`, `<`, `>`, `<=`, `>=`, `in` > `and` > `or`.
Categorical membership: `origin in {APAC, EU}`.

### Component filters

The optional `filter` of a constraint or objective is a **condition**, with times in seconds: write `time > 169200` for 47 hours, not `time > PT47H` (`PT47H` is data-table/simple-output-set duration syntax).
Validate the condition with `client.validate_scoring_condition(...)` before you create or edit the component.

## Advanced-output-set-specific syntax

### Time indexing

- `descriptorID[t]`: value at a single time point, e.g. `T[10]`.
- `descriptorID[a,b]`: slice of the time series between `t=a` and `t=b`, e.g. `T[0,50]`.

Coordinates are numbers in seconds, whatever the model time component or the solving options; ISO-8601 durations such as `PT4H` are not accepted.
Confirm that the solving interval and the output grid cover the coordinate.
Formula validation cannot detect a scientifically wrong but syntactically valid coordinate: run the sanity of the bound Trial or Calibration.

### Time reduction functions (time series → scalar)

A formula that must be a scalar (any bare scalar, any objective target) must reduce to a single number: wrap the raw descriptor in one of these.

| Function | Meaning |
| --- | --- |
| `gmax(x)` | global maximum |
| `gmin(x)` | global minimum |
| `avg(x)` | average value |
| `int(x)` | integral over time |
| `auc(x)` | area under the curve |
| `lastTime(x)` | last available time |
| `firstTime(x)` | first available time |
| `lastValue(x)` | last available value: use it for "final value". There is no `TEnd`/`TStart` keyword, so no `x[TEnd]` |
| `firstValue(x)` | first available value |
| `timeOfMax(x)` | time at which the maximum occurs |
| `timeOfMin(x)` | time at which the minimum occurs |

Combine with slicing: `gmax(X[0,100])` is the max of `X` between 0 and 100 seconds.

### Other time-series functions

- `ddt(x)`: time derivative at each point, e.g. `ddt(X[0,100])`.
- `localMinima(x)` / `localMaxima(x)`: list of (time, value) extrema, e.g. `localMaxima(Z)`, `localMinima(Y@ArmB[0,50])`.
- `ifThenElse(condition, ifTrue, ifFalse)`, e.g. `ifThenElse(X@ArmA[10] > 5, Y@ArmA[20], Y@ArmA[30])`.

### Arm references

- `descriptorID@armID`: value in a specific arm, e.g. `X@ArmA[10]`.
- `descriptorID` without `@armID`: computed across all arms, each contributing equally.
- You cannot mix namespaced (`x@arm`) and non-namespaced (`x`) descriptors in the same formula.
- `@` is **arm selection**, not "value at time". `x@TEnd` and `x@TStart` parse, because the parser reads an arm named `TEnd`, and resolve to nothing meaningful without a clear error. Use `lastValue(x)`/`firstValue(x)`, or `x[<numeric time coordinate>]` only when its unit context is verified.

Objective target example: `X@ArmA[10] / X@ArmA[20]`, scored against the objective `range` bounds, e.g. "stays within `[0.8, 1.2]`".

## Pitfalls

- **Underscore-joined identifiers always parse**, whether or not they mean anything. `AUC_T`, `T_end`, `Foo_Bar` are *identifiers* to the parser (subscript notation), not function applications: use `auc(<id>)`, not `AUC_<id>`.
- **An objective `target` that references a sibling scalar's `id` can fail `trial.sanity()`.** Inline the formula in `target` instead. The confirmed repro is in `references/advanced-output-set.md`, "Common pitfalls".
