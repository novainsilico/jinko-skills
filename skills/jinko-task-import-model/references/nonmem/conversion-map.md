# What each NONMEM construct becomes

## Model structure

| NONMEM | Jinkō | Notes |
| --- | --- | --- |
| `$SUBROUTINES ADVAN{n} TRANS{m}` | explicit ODEs | The library is written out |
| `$MODEL` + `$DES` | explicit ODEs | `DADT(i)` is the right-hand side |
| `A(n)` | a mutable parameter carrying an ODE, with a mass unit | Not a species: NONMEM supplies no compartment, volume, or molar mass. Volumes stay ordinary parameters |
| `S{n}` | `scale{Compartment}` | The observed prediction is `A(n) / S{n}` |
| `F{n}` | `bioavailability{Compartment}` | Multiplies the dose in the event |
| `ALAG{n}` | `lagTime{Compartment}` | Shifts the dosing event's first trigger |
| `R{n}` / `D{n}` | `infusionRate{Compartment}` | A rate term in the ODE, switched by a pair of events |
| `$MODEL COMP=(X,DEFOBS,DEFDOSE)` | which compartment is observed and dosed | Both default to compartment 1, *not* to declaration order |

A letter can stand for the compartment number: `SC` is the scale of the central compartment, and `S0`/`SO` that of the output compartment. `SC=V` means what `S2=V` means under `ADVAN2`.

When a `$DES` model writes its own prediction, such as `conc = A(2)/v`, that expression wins over the `DEFOBS` of `$MODEL`, and the report states the disagreement.

`RATE` becomes a zero-order input, not a bolus at its start time. A positive `RATE` is the rate; `-1` means that `R{n}` holds it; `-2` means that `D{n}` holds the duration. Each dose adds its rate at its start and removes it at its end, so overlapping infusions accumulate as in NONMEM. A `RATE` that neither `R{n}` nor `D{n}` resolves is a reported gap, never a bolus.

Under `TRANS4`, assignments of `K`, `K23`, and `K32` are ignored, as in NONMEM (the rates come from `CL`/`V2`/`Q`/`V3`), and flagged as dead.

## Abbreviated code

- The double-precision intrinsics of Fortran (`DEXP`, `DLOG`, `DSQRT`, `DABS`, `DMAX1`, and the rest) resolve to the plain forms.
- A known parenthesised option on a line of its own, such as `$ERROR (OBSERVATION ONLY)`, is dropped, and the statements read as written. Any other parenthesised line is a syntax error.
- Bytes that are not UTF-8, in a control stream or a data set, are read anyway.
- A `$PK` line that the kinetics cannot reach, such as `IF(AMT.GT.0) BTIME=TIME` or `TAD=TIME-BTIME`, is dropped and listed.
- Each NONMEM symbol yields one Jinkō parameter: a reassignment or a branch of `$PK` becomes a conditional. `KA = TVKA*EXP(ETA(9))` then `IF (MEAL.EQ.1) KA = TVKA*EXP(ETA(10))` becomes `absorptionRate = mealStatus == 1 ? typicalAbsorptionRate * exp(etaTen) : typicalAbsorptionRate * exp(etaNine)`.

## Reserved data items

| NONMEM | Jinkō | Notes |
| --- | --- | --- |
| `TIME`, `$DES`'s `T` | `time` | Simulation time, which a formula can reference |
| `AMT` | the dose parameter | For `DOSE = AMT`, bare or guarded (`IF(AMT.GT.0) DOSE = AMT`) |
| `DV`, `EVID`, `MDV`, `CMT`, `RATE`, `II`, `ADDL`, `SS` | nothing | Record-level facts a simulated model has no equivalent for |

## Parameters and random effects

| NONMEM | Jinkō | Notes |
| --- | --- | --- |
| `THETA(n)` | `pop{Name}` parameter | Named from the `;` label when there is one |
| `ETA(n)` | `eta{N}` parameter, tagged `i::vpop` | Sampled by the vpop |
| `EPS(n)`/`ERR(n)` | `eps{N}` parameter, tagged `i::vpop` | One draw per patient: see `references/nonmem/residual-error.md` |
| `$OMEGA` | normal marginals + pairwise correlations | Exact; see below |
| `$SIGMA` | `sigma{Role}` parameters | Carried so the error model is not lost |
| covariates | parameters tagged `i::vpop` | Default to the observed median |

The unit of a THETA is solved from the dimensional balance of the formula that uses it, not from its position: `THETA(2)` is a volume in `TVV = THETA(2) * WGT`, and `THETA(3)` a fraction in `TVV = TVV * (1 + THETA(3))`.

A log-parameterised formula such as `KA = EXP(THETA(1) + ETA(1))` is dimensionless, and Jinkō would reject it. The emitted formula carries a unit literal, `(exp(popKa + etaOne)) * u(1/h)`: the number is unchanged.

In the default ETA mode, the target `$OMEGA` converts exactly: normal marginals with the pairwise Pearson coefficients `Ω_ij / sqrt(Ω_ii · Ω_jj)` are the `ETA ~ MVN(0, Ω)` of NONMEM. Jinkō ignores declared correlations unless `optimize_correlation` is on: the commands set it when there are any.

With `--vpop-mode parameters`, the marginals go on the derived parameters, with the correlation of two jointly lognormal variables, `r_ij = (exp(Ω_ij) − 1) / sqrt((exp(Ω_ii) − 1)(exp(Ω_jj) − 1))`: an ETA-scale correlation of 0.500 becomes a natural-scale Pearson of 0.484.

## Dosing

The dosing records become one parameterised event in the model, plus the `dose`, `doseInterval`, and `doseCount` parameters tagged `i::protocol`. The protocol design has one arm per distinct schedule, weighted by its subject count.

- `II`/`ADDL` map to `time_trigger_every` and `time_trigger_count`. `ALAG{n}` shifts `time_trigger_first_time`. Trigger times accept formulas, so a per-patient lag time works.
- The event reads `doseInterval` and `doseCount` even when the data set does not repeat: otherwise the platform reports `UNUSED_COMPONENT` and discards the arm overrides of both.
- The trigger count is the number of occurrences, the first one included: the trigger takes `doseCount`, the number of doses (`ADDL + 1`). An interval of 24 h with a count of 3 doses at 0, 24, and 48 h; `doseCount - 1` gives one dose too few.
- Each arm pins all three values, an interval of zero included: the model defaults come from the first dosing record of the data set.
- For doses that are not evenly spaced, the arm gives a single dose, and the report names what was lost.
- `SS` is a hard error that names the records.

## Naming

The Jinkō naming conventions reject `V2`, `K23`, `S2`, and `A(1)`: no ordinal suffix as the only differentiator, no unexpanded single letter, no compartment marker. Parameters and events are in `lowerCamelCase`, states and ODEs in `PascalCase`, the model in `UpperCamelCase`. A concentration takes a derived name, not a state name.

A vocabulary table covers the standard PK and covariate terms, and the ADVAN decides whether `V2` is the central or the peripheral volume. A name outside the table comes from the modeller's `;` label, and is reported when there is no usable one.
