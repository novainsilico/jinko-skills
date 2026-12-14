# Commands and flags

## Model only

```bash
python -m nonmem2jinko convert run1.mod --model-only \
  --ext run1.ext --data data.csv --drug Warfarin
```

Add `--folder <id-or-name> --create-folder --json-out import/model.json --apply` to create it and record the model SID.

Estimates come from `--ext` when given. For a `.lst` with no `.ext`, they come from the `FINAL PARAMETER ESTIMATE` block of the listing. Without either, the `$THETA` initial estimates are used, and the report says so.

## Whole trial

```bash
python -m nonmem2jinko convert run1.mod \
  --ext run1.ext --phi run1.phi --data data.csv --drug Warfarin \
  --population phi --eps-clones 20 \
  --folder "2026-09-04-nonmem-import" --create-folder \
  --json-out import/trial.json --apply --run
```

`--delete-on-error` removes a model that the platform rejects. Off by default: the diagnostics of a rejected model are readable in the UI. Turn it on for an unattended run.

## Numerical check

```bash
python -m nonmem2jinko check run1.mod \
  --ext run1.ext --model-sid cm-1234-5678 --time-unit h \
  --json-out reports/comparison.json --series-out reports/series.csv \
  --report-out reports/equivalence.md --conversion-report reports/conversion.md \
  --items import/trial.json
```

`--check parse` and `--check solve` select one layer; both run by default. `--series-out` writes the two compared time courses as CSV: it shows where they differ. `--report-out` renders the equivalence report: see `references/nonmem/reporting.md`.
