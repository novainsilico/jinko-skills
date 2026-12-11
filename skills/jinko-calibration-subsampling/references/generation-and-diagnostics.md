# Diagnostics and Vpop Generation

## Validate first

`design.diagnostics` is the design sanity check: a fresh, typed view that can be filtered and rendered with source-Trial context.

```python notest
diagnostics = design.diagnostics
if diagnostics.errors():
    raise RuntimeError(diagnostics.errors().explain())
print(diagnostics.warnings().explain())
```

A clean design confirms only that the platform can interpret its references, not that the input population covers the targets or that the match is scientifically acceptable.

## Generate

The default algorithm is simulated annealing (GNU Scientific Library). At each iteration, it swaps patients in or out of the candidate subset to minimize the weighted sum of Kolmogorov–Smirnov distances between target and subsampled marginals, plus the difference between target and achieved correlations. The filtered Vpop must already cover the target distributions.

```python
vpop = design.generate_vpop(
    num_samples=100,
    seed=42,
    num_iterations=100,
    iters_fixed_temperature=10,
    replacement_rate=0.01,
    boltzmann_constant=1e-3,
    folder=folder,
    name="matched-vpop",
)
```

Set all six algorithm arguments explicitly:

| Argument | Meaning |
| --- | --- |
| `num_samples` | Number of patients; below the filtered Vpop size. |
| `seed` | Random-number seed, for reproducibility. |
| `num_iterations` | Total simulated-annealing iterations; minimum 1. Ask the user to choose it for the workflow: recommend no value. |
| `iters_fixed_temperature` | Iterations at each temperature level; at most `num_iterations`. |
| `replacement_rate` | Proportion of samples swapped per iteration, between 0 and 1. |
| `boltzmann_constant` | `kT` in the acceptance probability `p = exp((Ea - Eb) / kT)`: how readily an uphill (worse-cost) move is accepted. |

To change a generated Vpop, adjust the design and generate a new one.
