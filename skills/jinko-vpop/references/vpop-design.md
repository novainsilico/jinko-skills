# Vpop Design From Marginal Distributions

## Create From Marginals

`client.create_vpop_design_from_design(model=model, marginal_distributions={"Dose": {...}}, folder=folder)` takes a mapping from descriptor ID to distribution. It also accepts `correlations` (a `{(x, y): coefficient}` mapping) and `marginal_categoricals`. For a raw JSON payload, use `client.create_vpop_design_from_json()`.

## Design From a Model

Jinkō builds the design from the model inputs tagged `i::vpop`:

- Each numeric parameter, compartment, or species gets a placeholder marginal.
- Each categorical parameter gets equal weights on all its levels.
- Inputs without the tag get no marginal, and the design has no correlations.

```python
design = model.create_vpop_design_from_model(folder=folder, name="Vpop design")
design.descriptors  # edit the placeholder marginals here
```

## Checking Design Sanity

```python
diagnostics = design.diagnostics  # or design.diagnostics_at(revision)
if diagnostics.has_errors():
    print(diagnostics.errors().explain())
```

## Editing an Existing Design

```python
design = client.get_vpop_design("vd-...")
design.descriptors.get("k_elim").set_distribution({
    "tag": "NormalTruncated",
    "mean": 0.1,
    "stdev": 0.02,
    "lowBound": 0.01,
    "highBound": 0.3,
})
design.descriptors.create("Dose", {"tag": "Uniform", "lowBound": 0.8, "highBound": 1.2})
design.correlations.create(
    "Dose", "k_elim", 0.3
)  # or .set(...) to update an existing pair
```

These mutations are sequential API calls, not an atomic batch. If one fails, report which descriptor IDs were already applied. After the final edit, fetch and print fresh design diagnostics, and report success only when they contain no errors.

- `design.get_model()`, `design.set_model(model)`, and `design.clear_model()` link or unlink the design's computational model.
- `design.generated_vpops.list_with_details()` lists the vpops generated from the current revision only: it is empty after an edit. `list_with_details_at(revision)` lists those of an earlier revision. `list_all_with_details()` lists every revision, with one request per revision and one per vpop. Every list holds at most ten vpops per revision.

## Generation

`vpop = design.generate_vpop(size=10, seed=42, variance_reduction=False, folder=folder)`
