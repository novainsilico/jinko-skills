# Model Components

## Batch Pattern

```python
with model.components.batch(version="retune") as batch:
    batch.edit_parameter("k_clearance").set_formula("CL2 / V")
    batch.create_parameter(id="k_new", formula="0.8", unit="1/h")
    batch.edit_event("dose_start").set_updates({"Drug": "Drug + Dose"})
    batch.edit_reaction("binding").set_general_kinetics(
        reactants={"Drug": 1, "Target": 1},
        products={"Complex": 1},
        rate="kon * Drug * Target - koff * Complex",
    )
```

The batch reads the component snapshot once, stages the changes locally, and commits one model edit on normal context-manager exit.

## Supported High-Level Creates

- `create_parameter(id=..., formula=..., unit=...)`
- `create_categorical_parameter(id=..., level=..., available_levels=[...])`
- `create_compartment(id=..., volume=..., unit=...)`
- `create_species(id=..., compartment=..., initial_condition=..., unit=...)`
- `create_ode(id=..., left_side=..., right_side=...)`
- `create_event(id=..., updates=..., time_trigger_first_time=...)`, with `time_trigger_every=...` and `time_trigger_count=...` for a recurrent event
- `create_baseline_check(id=..., condition=...)`
- `create_algebraic_rule(id=..., equation=...)`
- Reaction helpers such as `create_general_reaction()` and `create_mass_action_reaction()`

## Dosing Events

Dosing belongs in model events.

Recurrent event: a weekly dose in `mg` to a species in `mg`.

```python
with model.components.batch(version="dosing") as batch:
    batch.create_parameter(id="MW", formula="450", unit="g/mol")
    batch.create_species(
        id="Drug",
        compartment="central",
        initial_condition=0,
        unit="mg",
        molar_mass="MW",
    )
    batch.create_parameter(
        id="dose_amount", formula="10", unit="mg", tags=["i::protocol"]
    )
    batch.create_parameter(
        id="dose_start", formula="7", unit="day", tags=["i::protocol"]
    )
    batch.create_parameter(
        id="dose_interval", formula="7", unit="day", tags=["i::protocol"]
    )
    batch.create_parameter(id="dose_number", formula="6", tags=["i::protocol"])
    batch.create_event(
        id="weekly_dose",
        updates={"Drug": "Drug + dose_amount / MW"},
        time_trigger_first_time="dose_start",
        time_trigger_every="dose_interval",
        time_trigger_count="dose_number",
        record=True,
    )
```

Event that updates a parameter:

```python
batch.create_parameter(id="meal_rate", formula=0, unit="mol/h", constant=False)
batch.create_event(
    id="breakfast",
    updates={"meal_rate": "1 * u(mol/h)"},
    time_trigger_first_time="7 * u(h)",
    record=True,
)
```

## Event Safety

- Write the dosing schedule as model parameters tagged `i::protocol`, not as literals in the event: the dose amount, the first dose time, the dose interval, and the number of doses. A protocol design overrides parameters only, so a literal schedule cannot be compared across arms and needs a model edit for each new regimen. A trigger field accepts a parameter name as well as a number.
- `time_trigger_count` is the total number of occurrences, the first one at `time_trigger_first_time` included: six weekly doses use `6`, not `5`.
- In the default unit mode, a species inside a formula, event updates included, is an amount in the extent unit (`mol`), whatever its declared unit. The species `molar_mass` converts a species in `mg` to `mol`, but not the dose: `Drug + dose_amount` with `dose_amount` in `mg` fails the unit check. Divide the dose by the parameter that the species uses as `molar_mass`, as in the weekly dose example.
- An event may update a parameter, a compartment, or a species. Create or edit a parameter that an event updates with `constant=False`.
- Give a numeric time trigger an explicit time unit, for example `7 * u(h)`: a bare number may not be read in the intended unit. A parameter used in a trigger carries its own declared unit.
- Set `record=True` when users need to see the discontinuity in `simple_solve` or trial output: it records the state immediately before and after the event.

## Component Tags and Links

Attach the platform tags by id (`SKILL.md`, step 5). For another, custom tag, use `model.create_tag(...)`; its handle has `tag.set_description(...)` and `tag.set_color(...)`.

Every component returned by `model.components.get_*`, `list_*`, `create_*`, or `batch.edit_*` supports tags and traceability links. Create helpers also accept `tags=[...]` and `links=[...]`.

`SKILL.md`, step 6, says what to link. Never build a link from a hard-coded hostname: `ProjectItem.url` and `Highlight.url` follow the configured `JINKO_URL`, also on an on-premises deployment.

```python
parameter = model.components.get_parameter("k_clearance")

parameter.add_tag("i::vpop")

# A project item (Extract, Reference, Document...): the SDK stores its Jinkō URL.
extract = client.get_extract("as-EXAMPLE")
parameter.add_link(extract)
parameter.add_link(client.get_reference("so-EXAMPLE"))

# A highlight inside an Extract, by its own URL.
parameter.add_link(extract.highlights[0].url)
```

- Inspect: `component.tags`, `component.links`, `has_tag(...)`, `has_link(...)`.
- Mutate: `remove_tag`, `set_tags`, `remove_link`, `set_links`, `clear_links`.
- A mutation on a component handle creates a model edit at once. To put several changes in one version, call the same methods on the object that `batch.edit_*` or `batch.create_*` returns.

## Formula Syntax

- Piecewise: `condition ? value_if_true : value_if_false`
- Categorical switch: `case route of { iv -> 1; po -> 0.5; _ -> 1 }`

### Keep piecewise outputs continuous

A piecewise formula that jumps where its condition flips turns solver noise into large output differences. A concentration that is zero in theory (before dosing, or on an arm without the drug) is about ±1e-12 in a solve, and its sign picks the branch: two solvers, or two tolerances, give different curves.

Flag a formula whose two branches differ where the condition flips, such as a log floor:

```text
c <= 0 ? -5 : log10(c)                          # jumps from -5 to about -12
```

Name the floor and make both branches meet:

```text
log10ConcentrationFloor = -5                    # parameter, dimensionless
c < 10 ^ log10ConcentrationFloor ? log10ConcentrationFloor : log10(c)
```

The threshold is `10 ^ floor` for `log10`, and `exp(floor)` for `log`. Report each such formula with the fix to the person, and change it only with their consent: the fix changes the output for concentrations below the floor.

## Algebraic Rules

An algebraic rule is a residual equation, read as `0 = equation`. Write one rule for each unknown algebraic variable of the implicit system. Do not add rules blindly: a wrong equation count creates sanity errors.

Use `create_algebraic_rule()` or `edit_algebraic_rule()` for implicit constraints and cyclic dependencies. Convert each definition to residual form: `x1 = f1(x1, x2)` becomes `f1(x1, x2) - x1`.

If diagnostics report `TOO_FEW_ALGEBRAIC_RULES`, `TOO_MANY_ALGEBRAIC_RULES`, or `MISSING_UNKNOWN`, check that the number of algebraic equations matches the number of unknown algebraic variables.
