# Inspecting a Subsampling Design and Its Outputs

```python
design = client.get_subsampling_design("sd-...")
print(design.content())
print(design.diagnostics.explain())
print(design.source_trial.sid)

for generated in design.generated_vpops.list_with_details():
    print(generated.vpop.sid, generated.revision)
    print(generated.options)
    print(generated.subsampling_fitness)
```

`generated_vpops.list()` returns only Vpop items.
Use `list_with_details()` to retain the generator options, source design revision, and the optional raw `subsampling_fitness` payload.
That payload is returned as an OpenAPI model or raw dict and is not a scientific pass/fail verdict.
Inspect the Vpop itself with `jinko-vpop`.

Both methods list the Vpops of the current revision of the design only.
An edit of the design creates a new revision, so the list is empty after an edit, until the next generation.
To inspect a previous revision, use `design.diagnostics_at(revision)` and `design.generated_vpops.list_with_details_at(revision)`.
The revision refers to the subsampling design, not the generated Vpop.
To find a Vpop generated before an edit, use `design.generated_vpops.list_all_with_details()` (or `list_all()`): it lists every revision, most recent first.
It is slow on a design with many revisions: one request per revision, and one per Vpop.
Every list holds at most ten Vpops per revision, so a revision that generated more is incomplete.
