# Residual error and the uncertainty cone

## What NONMEM says

The converter recognises these `$ERROR` forms however they are spelled. Diagnostic statements, such as an `IWRES` or a `SIGMA(i,j)`-weighted `W`, do not change the classification.

```
Y = F + F*ERR(1) + ERR(2)     combined
Y = F*(1 + ERR(1))            proportional
Y = F*EXP(EPS(1))             exponential
Y = F + ERR(1)                additive
```

## What the converted model does

`sigma{Role}` parameters carry the standard deviations, `eps{N}` parameters carry the draws, and an observed output combines them:

```
cDrugCentralObserved = cDrugCentral * (1 + epsOne) + epsTwo
```

The additive EPS carries the unit of the prediction, not `dimensionless`.

For `Y = IPRED + W*EPS(1)`, read the weight diagnosis. For example, `W = SQRT(θp²*IPRED² + θa²)` combines proportional and additive variance through one EPS. When the report says “without residual error,” compare the structural output against `PRED` or `IPRED` with matching covariates, dosing, and ETAs. Do not use that output to validate noisy observations or a VPC.

## The approximation, stated plainly

NONMEM draws EPS afresh at every observation record. A Jinkō parameter is constant for a whole simulation. So `--eps-clones N` expands each patient into N clones that share its structural parameters and differ only in their EPS draw. The envelope across clones is the **predictive cone**: how far a whole profile could sit from its prediction.

Use the cone to show the spread around individual predictions. Do not present it as simulated observations. It is not per-timepoint residual noise or a visual predictive check (both need a fresh draw at each observation), nor a simulated data set to re-fit and recover SIGMA from.

## Choosing a clone count

The count sets how well the envelope is resolved, not how wide it is: 20 gives a readable band, and 50 a smooth one. Cost is multiplicative: 90 patients at 50 clones across 3 arms is 13,500 simulations.
