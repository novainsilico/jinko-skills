# The equivalence report

`check --report-out` renders it from the measured metrics, never from prose. Its verdict is PASS only when the platform solve ran and passed within tolerance.

- `--series-out` draws the two solves and their difference next to the report (needs matplotlib).
- `--items` links the converted items as cards, from the `--json-out` of `convert`. Pass it, so that the report links every item that exists.
- `--conversion-report` appends the report that `convert` wrote.

The report covers the structural model, with every random effect at zero. Population equivalence is a separate claim and needs separate measured evidence (see `references/nonmem/validation.md`).

## Publishing it

Publish the report with `jinko-document` (`python -m jinko.cli.create_document_from_markdown`), in the folder of the converted items. It uploads the plot and asks for approval of a digest before it writes.
