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

- `generated_vpops.list()` returns only Vpop items. `list_with_details()` adds the generator options, the source design revision, and the optional raw `subsampling_fitness` payload: an OpenAPI model or raw dict, not a scientific pass/fail verdict.
- Inspect the Vpop itself with `jinko-vpop`.
- Both methods list the Vpops of the current design revision only. An edit creates a new revision, so the list is empty until the next generation.
- A previous revision: `design.diagnostics_at(revision)` and `design.generated_vpops.list_with_details_at(revision)`. The revision is that of the design, not of the Vpop.
- A Vpop generated before an edit: `design.generated_vpops.list_all_with_details()` (or `list_all()`) lists every revision, most recent first. It is slow on a design with many revisions: one request per revision, and one per Vpop.
- Every list holds at most ten Vpops per revision: a revision that generated more is incomplete.
