# Troubleshooting a Subsampling Design

Propose these remedies to the user. The choice of targets, filters, and options stays theirs.

## Design diagnostics errors

`design.diagnostics.errors().explain()` relates each error to its target or filter and to its source-Trial descriptor.

- **A target or filter refers to a descriptor or arm that the source Trial does not expose**: make it refer to a descriptor and arm of `trial.descriptors`. A bigger source Vpop does not fix a reference error.

## A failed generation

`design.generate_vpop(...)` raises a `jinko.JinkoError` subclass. A `jinko.ValidationError` carries the reason of the platform: read it before you change anything.

- **`num_samples` is not below the filtered Vpop size**: the platform requires fewer samples than the patients that pass the filters. Options: lower `num_samples`, loosen a filter, or simulate a larger source Vpop with `jinko-trial`.

## A poor match

A clean design and a successful generation do not prove a good match. `design.generated_vpops.list_with_details()` returns the raw `subsampling_fitness` of each generated Vpop; it is not a pass/fail verdict. Compare the matched distributions with the targets.

- **A target outside the range of the source Vpop**: subsampling only selects existing patients, so annealing options cannot reach it. Options: widen the Vpop design with `jinko-vpop` and run the source Trial again with `jinko-trial`, or revise the target when the data supports a looser one.
