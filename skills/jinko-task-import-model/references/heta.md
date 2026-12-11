# Heta

`python -m jinko.cli.heta_import` imports a Heta platform (https://hetalang.github.io/hetacompiler/). It always creates a model. With `@Scenario` rows, it also creates a protocol design with one arm per scenario, a simple output set, and a trial. The workflow of `SKILL.md` does not apply here; its "Every route" rules do.

The converter, the `heta2jinko` package of the SDK, converts offline:

```bash
pip install "jinko-sdk[heta2jinko]"
```

Run the command yourself; do not present it to the user as a tool to learn.

## Rules

- Never edit the converter's output to make it pass a check: convert again.
- Nothing reaches Jinkō before the user has seen the conversion report and said yes.
- A refusal stops the route: a construct outside the converter's subset stops the conversion with an `E_*` code, and the converter writes nothing. Name the construct and its code to the user, say that nothing reached Jinkō, and propose to change the platform. Do not work around it.
- After the import, the claim is "Jinkō accepts and solves the model". Only a PASS of the check (step 6) supports "the Jinkō results reproduce the Heta run".

## Input

The table export of the Heta compiler: XLSX (`format: XLSX`) or CSV (`format: Table`, `bookType: csv`). From Heta source files, build the export first:

```bash
heta build <platform-dir> --export '{format:XLSX,filepath:table}'
```

If the Heta compiler is missing, ask before you install it (`npm install -g heta-compiler`).

## Steps

1. **Agree the inputs.** Confirm the export, the model name, and a dedicated destination folder. Confirm the output grid:
   - With a `@Scenario`, the platform states its grid in `tspan` and `saveat`. Use it; do not type another one over it.
   - Without a `@Scenario`, ask the user for the end and the step, in days. Keep the grid at 1000 points or fewer.

   A platform may keep its scenarios in a HetaSimulator.jl table (`scenarios.csv`, often in `julia/`) instead of `@Scenario` rows. Ask whether it has one, and pass it with `--scenarios`: the converter then makes one arm per row, and the check runs the same rows.
2. **Convert, offline.**

   ```bash
   python -m jinko.cli.heta_import convert <export> --dir <run-dir> \
       [--scenarios <scenarios.csv>] [--t-max-days 10 --t-step-days 0.125]
   ```

   Exit 1 with `STOPPED` is a refusal. On success, the command lists the items that `apply` creates.
3. **Review the report with the user.** Walk `<run-dir>/conversion-report.md` section by section: the solving options and the time unit, the units, each `heta -> Jinkō` expression pair, the arms, the warnings, "Needs a human decision", and the rows that produced no component. Point out these known gaps:
   - A platform without a `t { units: … }` row is converted in seconds (`W_TIME_UNIT_ASSUMED`). Confirm the time unit: it changes every dose time and every scenario grid.
   - `events_save` of a scenario does not convert. The report lists it.
   - A switcher that `active: false` or a scenario's `events_active` names gets a parameter `<switcher>_active` and an override per arm (`W_EVENT_GATED`), even when no arm turns the event off. Remove them if the user needs no such switch. At 0, a time switcher still fires and changes nothing, so the solver adds a time point there.

   Then show the list of items to create, and wait for the user's yes.
4. **Create the items.**

   ```bash
   python -m jinko.cli.heta_import apply --dir <run-dir> \
       --folder <name> --create-folder [--parent-folder <name>] [--run]
   ```

   The command creates the model with its tags and solving options, then runs the sanity check: no diagnostic error, and a solve that returns each `output` series. With scenarios, and only when the sanity check passes, it creates the protocol design, the output set, and the trial. Pass `--run` when the user wants the trial to run. `<run-dir>/items.json` records the created items, also after a failure: a partial model stays in the project, and its deletion is the user's decision.
5. **Report.** Link each item. Say PASS or FAIL for the sanity check, and the trial status when it ran. On a failure, give the diagnostic, the likely cause, and a recommendation; when the cause is the converter, recommend a fix of the converter, not of the model. Say the claim. Offer `jinko-model` for the `s::*` source tags: the converter applies `output` and `i::protocol` only. Offer the check with HetaSimulator.jl.
6. **Check against HetaSimulator.jl, when the user asks.**

   ```bash
   python -m jinko.cli.heta_import check --dir <run-dir> --platform <platform-dir> \
       [--series <id> ...]
   ```

   It needs Julia, the pinned Heta compiler, and the HetaSimulator.jl runtime of `jinko2heta` (`pip install "jinko-sdk[heta2jinko,jinko2heta]"`). Ask before you install Julia. The first run installs the Julia environment, which takes several minutes. The command builds the platform from its source modules (`src/index.heta`, else `index.heta`), not from its platform file. Then:
   - It runs the platform in HetaSimulator.jl, one run per scenario on the grid of its Jinkō arm, and compares each arm with the Jinkō results: the trial must have run. Without scenarios, it compares one run of the platform as declared with a solve of the model.
   - A series passes when its integrated relative difference is at most 1e-4: the rules of the trial export (SDK package `jinko_trial_check`).
   - It compares the `output` series and the measured series: Heta records, and species of a compartment of constant volume, as amounts. With a trial, it also compares the scalars of the output set, computed from the HetaSimulator.jl series by the scalar layer of the Heta export.
   - The report lists the Jinkō points that it first drops (the times of a time switcher that an arm switches off), and the series whose unit Jinkō writes differently (`nanomol / L` for `nmole * liter ** -1`: it compares quantities).
   - It gives a verdict per arm, and for the whole trial (with the cross-arm scalars).

   Report the verdict of each arm, then the claim that the command prints. A FAIL is a finding: say which arm and which series fail, and do not edit the model or the platform to make it pass. `NOT RUN` gives no verdict. A FAIL or `NOT RUN` leaves the first claim.

## What the conversion does

`sdk/src/heta2jinko/README.md` in the SDK describes the package. In short:

- A Heta species symbol is a concentration, and Heta integrates the amount. The Jinkō species state is that amount: its initial condition is `(S0) * V`, and each species symbol in a formula becomes `(S / V)`. Keep the unit mode `UnitCheckAndConvertAllSpeciesToExtentUnits`: `apply` refuses a mode that breaks this rewrite.
- A `@Record` becomes a non-constant parameter, with the `output` tag when `output: true`.
- A `@TimeSwitcher` becomes a model event with a time trigger. A `period` of 0 or less fires once at `start`, as in Heta, and the report warns with `W_TRIGGER_PERIOD_NONPOSITIVE`.
- A `@CSwitcher` becomes a model event with a condition trigger.
- A `@Scenario` becomes one arm. Its `parameters` become overrides, rewritten as the model rewrote the component. Its `tspan` and `saveat` become the `tMax` and `tStep` of the arm, its `observables` the measures of the output set, and its `events_active` an override of the activation parameter of each gated switcher.
- The converter refuses `@DSwitcher`, `@StopSwitcher`, `@ReferenceDefinition`, `@TimeScale`, explicit namespaces, a `@Process` on a species, and a function with no exact Jinkō equivalent.
