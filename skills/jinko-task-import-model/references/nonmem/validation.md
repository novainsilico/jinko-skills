# Checking a conversion

## 1. Read the report

It lists every inferred unit and its basis, every renamed symbol and why, every refused construct with its record and line, and every stated approximation. Most conversion errors show here: a wrong unit raises no error downstream.

## 2. Did it read the control stream correctly?

```bash
python -m nonmem2jinko check run1.mod \
  --ext run1.ext --check parse
```

It compares the reading of the converter with `nonmem2rx`, an independent NONMEM parser, across THETA, OMEGA, and the compartment structure. A disagreement names where. Without R and `nonmem2rx`, it reports unavailable. A command whose only requested check is unavailable exits nonzero.

## 3. Does the Jinkō model reproduce what was read?

```bash
python -m nonmem2jinko check run1.mod \
  --ext run1.ext --check solve --model-sid cm-1234-5678 --time-unit h
```

It solves the same equations locally and compares them point-wise with Jinkō. It also reports Cmax and AUC, but point-wise agreement is the gate: a structural error can leave the exposure intact.

`--reference` picks what Jinkō is compared against:

| `--reference` | Solves | Agreement covers | Needs |
| --- | --- | --- | --- |
| `scipy` (default) | this converter's own IR, with scipy | the platform only | nothing |
| `rxode2` | nonmem2rx's independent translation, with rxode2 | reading, emitting and platform | R |
| `nonmem` | nothing: reads PRED/IPRED from a `$TABLE` the run already wrote | everything, against the reference implementation | the output file |

- `scipy` catches emitter and platform faults, such as a rate declared `1/h` and applied per second, or a concentration emitted as a constant parameter. An agreement says nothing about the reading: run the parse check too.
- `rxode2`: a disagreement does not say which of the reading, the emitting, and the platform is at fault. Run `scipy` to localise it. It refuses a model that needs covariate overrides: use `nonmem` for such a model.
- `nonmem` needs no licence. Point `--nonmem-table` at a `$TABLE`: the check compares with NONMEM's own PRED or IPRED for one subject (`--subject`), and interpolates the solved series onto the observation times of the table. Use it whenever the `.lst` or a `$TABLE` file holds `PRED`/`IPRED`, and when the numbers matter: it is the only check against the reference implementation.

The check passes the final THETA estimates to both solves. It reads the dose schedule, the dosing compartment, the infusion duration, and every covariate default off the created model, and takes the time grid from the platform. For a reference solve of your own, do the same: a data set can dose another compartment than the `DEFDOSE` of `$MODEL`, and a covariate defaulted to zero can zero a volume.

The relative-error floor is 1e-5 of the reference peak. The check also reports the worst absolute difference and that peak.

The check is read-only: it never versions the model, and it uses the stored solving window of the model. If that window does not cover the reference observations, adjust it yourself before the check.

### Expected agreement

Below `1e-3` maximum relative error. A converted 2-compartment oral model agrees to around `5e-6` (solver tolerances). A model with an absorption lag sits nearer `1e-4`, at the lag boundary. An error above `1e-3` at a meaningful concentration is a bug, not noise.

## 4. Does the population match, not just the typical individual?

The structural model and the population fail independently. A check with every random effect at zero cannot see a descriptor on the wrong component, a variance read as a standard deviation, or a dropped correlation. `check` does not make the claims below. Before you call a population equivalent, establish all three, weakest to strongest:

- **Distributional.** The two populations share a median, a CV, and a 95% interval. Necessary but weak: two different populations can share all three.
- **Per-patient.** With the same drawn random effects, every patient's curve agrees: download the generated vpop and replay it. This catches a descriptor wired to the wrong parameter. Report a histogram, not one number: one badly wired patient is an outlier that leaves the median and the bands untouched.
- **Covariance.** The realised population carries the requested `$OMEGA`. Measure it: Jinkō reaches a requested correlation matrix iteratively. Compare on an absolute scale (a variance fixed at zero has no relative error), with a tolerance of three standard errors at the sample size, `3 · σ² · √(2/(n−1))`.
