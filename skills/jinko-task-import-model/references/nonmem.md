# NONMEM

`python -m nonmem2jinko` converts a NONMEM run into a Jinkō trial, and runs its own numerical check. Of `SKILL.md`, only "Every route" applies here: not the sanity check, nor the comparison.

```bash
pip install "jinko-sdk[nonmem2jinko]"
```

The extra adds scipy, for the reference solve. Without it, every command still runs, but `--check solve` raises a message that names the extra. The parse check needs R with `nonmem2rx` and `rxode2`: without them, it is unavailable, not passed.

Use `JINKO_API_KEY` when it is set. Without one, call `get_session_code` again before each command: a session code works once (`jinko-sdk-setup`).

## Core Rules

- Never hand-translate `$PK`: only the output of the commands is verified.
- Always check the numbers, and report the measured agreement. Never claim that a conversion succeeded without one, and never publish a report whose verdict has no result in it.
- Say which `--reference` the numbers came from: `scipy`, `rxode2`, or `nonmem`. They are not interchangeable: see `references/nonmem/validation.md`.
- A blocking error means stop. Do not pass `--allow-issues` without telling the user what is lost.
- Read the report before `--apply`: units and names are inferred. Confirm the amount, volume, and time units against the data set. A wrong time unit changes the kinetics silently: Jinkō accepts any time unit, but solves and returns results in seconds.
- Compare on the time grid of the platform: request the `Time` series. A recorded event inserts its own points, so a grid rebuilt from `tMin`/`tStep` pairs values with the wrong times.

## Commands

- `convert`: NONMEM run to model, vpop, protocol design, output set, and trial. `--model-only` stops after the model.
- `check`: the numerical check. Not optional.

Project writes are dry-run by default and gated by `--apply`. Local outputs are explicit path arguments, and an existing file is replaced only with `--overwrite`.

## Orchestration

1. Ask for `.ext`, `.phi`, and the data set: each improves the conversion, and the control stream alone is enough to start. Match companion files to the same fit. Record which engine produced the estimates and predictions: an NM-TRAN stream with an nlmx fit supports an nlmx comparison, and its file extensions do not establish a NONMEM run.
2. Convert dry-run. Resolve what the report raises: `--time-unit`, `--amount-unit`, `--volume-unit` (the three base units), `--unit SYMBOL=unit` (one component), `--rename NONMEM=jinkoId` (one generated name), `--drug` (the stem of every state name). All repeatable where it makes sense. The report prints the full rename and unit tables: audit them against the control stream.
3. Apply, then run.
4. Check numerically, with the same `--time-unit` as the conversion. A skipped solve is a failure, not evidence.
5. Render the equivalence report (`check --report-out`) whenever someone other than the person who runs the conversion will rely on the model, and offer to publish it next to the model with `jinko-document`.

`convert` takes `--folder NAME --create-folder`, which keeps the items of one run together, and `--json-out FILE`, which gives the next step the SIDs and URLs: do not scrape them from the prose. `--parent-folder NAME` nests that folder in another one: when a project holds several conversions, use a folder named for the day, with one subfolder per model.

## Decisions

**Population** (`convert`). `--population design` (default) is editable in Jinkō afterwards. `phi` replays the fitted subjects. `sampled` draws from the full multivariate normal of `$OMEGA`.

**Random effects** (`convert`). `--vpop-mode etas` (default) represents the target `$OMEGA` covariance through ETA marginals and correlations. A generated population only samples that target: its realised covariance has sampling error, so measure it, and do not call it exact. `parameters` puts marginals on the derived parameters instead: it reads better in the UI, but is equivalent only without covariate effects.

**Dosing** (`convert`). With `--population phi`, the default replays each fitted subject's own schedule. Otherwise `--dosing auto` (the default) uses arms when the data set has an arm structure, and per-patient slots when it has none.

- `--dosing per-patient` puts each patient's own dose times and amounts in the vpop as numbered slots (`doseAmountOne`, `doseTimeOne`, …), sized to the busiest subject; unused slots dose zero. It needs `--population phi` or `sampled`. Use it when every subject has an individualised history, and for irregular start times or durations that differ between subjects.
- With `--population sampled`, a patient takes its covariates and its schedule from one resampled observed subject.
- For a positive `RATE`, check the duration of each arm against `AMT/RATE`. Each fitted subject keeps their own dose times, amounts, and duration. A duration that changes within one subject, or a reset event, is refused with the source record.
- Switching from per-patient dosing to arms assigns every regimen to every subject. The default model solve checks one regimen.

**Uncertainty** (`convert`). `--eps-clones N` gives a per-patient predictive cone, not a VPC: see `references/nonmem/residual-error.md`. It needs `--population phi` or `sampled`.

**Refused, with the record named:**

- steady-state (`SS`) dosing, `$MIX`, nested random effects, `$PRED`-only models, and `$OMEGA`/`$SIGMA` as SD, correlation, or Cholesky;
- abbreviated code that cannot be read (`MPAST`, an `ETA()` subscripted by a variable through `$ABBR REPLACE`, a `CALL` to user Fortran, the NM-TRAN `include` directive): an itemised error with its record and line, and the rest of the model is still reported;
- a parameter that the kinetics need and that reads a record-level data item such as `DV` or `EVID`;
- `IF(AMT.GT.0) TDOS = TIME`: a formula cannot hold the time of the last dose, and simulation time in its place looks right but silently gives zero time-since-dose.

**Reported, not refused:** `$PRIOR` and `$NONPARAMETRIC` shaped the estimation, not the forward model: the estimates convert as given.

**Converted with a stated approximation:** `DOSE = AMT` points at the dose parameter of the model, so a subject whose doses differ in amount reads only the first; time-varying covariates keep their baseline only; a covariate that selects which random effect applies cannot be one vpop marginal. For a weighted residual, check which outputs the report lists before you request clones: see `references/nonmem/residual-error.md`.

Generic mechanics belong to the lower-level skills: `jinko-model`, `jinko-vpop`, `jinko-protocol`, `jinko-trial`, `jinko-data-table`, `jinko-trial-viz`, and `jinko-document`.
