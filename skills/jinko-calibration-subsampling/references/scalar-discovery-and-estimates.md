# Scalar Discovery and Candidate Law Estimates

## Retrieve Per-Patient Values

A descriptor identifies the output to target; it holds no per-patient value. Retrieve the values only for an analysis that the user specifies:

```python
download = trial.results.scalars({"Tu.tend": ["HighDose"]})
dataframe = download.to_dataframe()
```

Do not choose a scientific target distribution from these values.

## Obtain Candidate Law Estimates

Platform-fitted candidate laws and compatible target forms for a scalar:

```python
estimate = design.estimate_distributions("Tu.tend", arm="HighDose")

print(estimate.lawEstimates)
print(estimate.priorMarginal)
```

Read-only. It needs a persisted design: the estimate is evaluated against the design's source-Trial snapshot and filters. `lawEstimates` and `priorMarginal` inform a target that the user or an expert specifies; they are neither an automatic target selection nor an acceptance criterion.
