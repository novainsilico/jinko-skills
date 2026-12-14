# Running and Polling

## Sanity

```python
report = calibration.get_sanity()  # raw dict
report["sanityChecks"]["model"]["sanity"]["errors"]
```

`sanityChecks` has one key per input: `model`, `protocol`, `outputSet`, `scorings`, `dataTables`, `parameters`, `options`, `solvingTimes`.

## Run, stop, status

```python
calibration.run()  # no return value
calibration.stop()
calibration.status()  # {"status": ..., "stoppingReason": ...}
```

`JobStatus`: `completed` | `running` | `not_launched` | `stopped` | `error`.

`StoppingReason` variants (factual: no interpretation or diagnosis):

| Variant | Payload |
|---|---|
| `MaxNumberOfIterations` | `numIterations` |
| `WeightedScoreReachedThreshold` | `optimizationWeightedScore` |
| `WeightedScoreStagnates` | `lowestValue`, `highestValue` |
| `SigmaTooSmall` | `sigma` |
| `NonPositiveEigenValue` | `smallestEigenValue` |
| `IllConditionedCovarianceMatrix` | `conditionNumber` |
| `NotProgressing` | — |

## Poll to completion

`calibration.wait_until_completed(timeout=3600, poll_interval=5.0, raise_on_error=True)` polls until `status` is `completed`, `stopped`, or `error` (or `isRunning` flips false), and raises `TimeoutError` past `timeout`. With `raise_on_error=True`, an `error` status raises `RunError`, and `error.status` holds the final status dict; a `stopped` run returns. Pass it when the next step reads results. Without it, the wait returns the `error` status.
