# Vpop Design From Marginal Distributions

Use vpop designs when the user wants to generate a vpop from descriptor marginal distributions.

## Marginal List Format

The skill scripts use this list format:

```json
[
  {"id": "Dose", "distribution": {"tag": "Uniform", "lowBound": 0.8, "highBound": 1.2}},
  {"id": "k_elim", "distribution": {"tag": "NormalTruncated", "mean": 0.1, "stdev": 0.02, "lowBound": 0.01, "highBound": 0.3}}
]
```

Each `id` must occur exactly once. The scripts reject duplicates instead of
silently overwriting an earlier marginal while converting the list to a mapping.

The script converts the list to the mapping expected by:

```python
folder = client.get_folder_by_name("2026-06-15-vpop-study", exact_match_only=True)
design = client.create_vpop_design_from_design(
    model=model,
    marginal_distributions={
        "Dose": {"tag": "Uniform", "lowBound": 0.8, "highBound": 1.2},
        "k_elim": {
            "tag": "NormalTruncated",
            "mean": 0.1,
            "stdev": 0.02,
            "lowBound": 0.01,
            "highBound": 0.3,
        },
    },
    folder=folder,
)
```

`create_vpop_design_from_design()` also accepts `correlations` (a `{(x, y): coefficient}` mapping) and `marginal_categoricals`. For a raw JSON payload instead of the structured design, use `client.create_vpop_design_from_json()`.

## Design From a Model

`model.create_vpop_design_from_model()` asks Jinkō to build a design from the
model inputs tagged `i::vpop`:

- Each numeric parameter, compartment, or species gets a placeholder
  marginal.
- Each categorical parameter gets equal weights on all its levels.
- Inputs without the tag get no marginal, and the design has no correlations.

```python
design = model.create_vpop_design_from_model(folder=folder, name="Vpop design")
design.descriptors  # edit the placeholder marginals here
```

Equivalently, use `client.create_vpop_design_from_model(model, ...)`.

These marginals are placeholders, not evidence. Replace each one with a
distribution from the source data before you generate a vpop.

## Distribution Shapes

Read `assets/distrib.json` before adding or changing distribution payloads.

Follow "Log-scale distributions" in `SKILL.md` before you write or edit a log-scale marginal, including through `design.descriptors`.

## Checking Design Sanity

Before generating, check the design for validation errors:

```python
diagnostics = design.diagnostics  # or design.diagnostics_at(revision)
if diagnostics.has_errors():
    print(diagnostics.errors().explain())
```

Print the diagnostics and do not call `generate_vpop()` while errors remain.

## Editing an Existing Design

Edit descriptors and correlations through the design's mutator services rather than replacing the whole payload:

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

These mutations are sequential API calls, not an atomic batch. If one fails,
report which descriptor IDs were already applied. Fetch and print fresh design
diagnostics after the final edit, and only report success when they contain no
errors.

`design.get_model()`, `design.set_model(model)`, and `design.clear_model()` link or unlink the design's computational model. `design.generated_vpops.list_with_details()` lists the vpops generated from the current revision of this design only: it is empty after an edit. Use `design.generated_vpops.list_with_details_at(revision)` for an earlier revision. `design.generated_vpops.list_all_with_details()` lists every revision, with one request per revision and one per vpop. Every list holds at most ten vpops per revision.

## Generation

After creating (or editing) a design, generate a Vpop with:

```python
vpop = design.generate_vpop(
    size=10,
    seed=42,
    variance_reduction=False,
    folder=folder,
)
```

Generated Vpops are not edited directly. Update the Vpop design and regenerate.
