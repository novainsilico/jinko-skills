# Export a trial to NONMEM

Use the `jinko2nonmem` SDK extra. Keep the fetched trial, bundle, and logs
in a private folder outside Git. They can contain patient identifiers,
realized values, and measurement data.

1. Follow **Bundle license** in the skill. The NONMEM command writes the
   default all-rights-reserved license. If the user selects another license,
   stop and report that the command cannot apply it.
2. Fetch the completed trial and results with
   `python -m jinko2julia fetch <trial> --out <dir>/trial`. This step needs
   Jinkō access. It does not run Julia.
3. Export to a new folder with
   `python -m jinko2nonmem export <dir>/trial --out <dir>/bundle`.
   Check the warnings and the patient and arm mapping in `data/trial.json`.
   If coverage is unverified, fetch the missing results before checking.
   On refusal, report the error type. Preserve the patients, events,
   and requested outputs. Do not resample or refit.
4. Run `python -m jinko2nonmem check <dir>/trial <dir>/bundle` on the bundle
   you just generated. Use `--rscript PATH` to select R. The check needs
   `nonmem2rx`, `nlmixr2`, `rxode2`, and `jsonlite`. Delay equations need
   `nonmem2rx` 0.1.11 or later and `rxode2` 5.1.5 or later.
5. Report the current command's status. Use its `comparison.json` for
   coverage, event mismatches, and largest differences. A failed replay
   can leave results from an earlier run. Report `UNAVAILABLE` as an incomplete check.
   If only the export ran, say that the bundle is unchecked.
6. Hand over the whole bundle, including its `README.md`. For threshold
   monitors and delayed outputs, run `Rscript --vanilla replay.R` from the
   bundle folder before native execution to create `resolved.csv`. Repeat
   after any input change. Thresholds can set a marker but cannot change
   the equations. The observation grid must separate successive crossings.

Report R agreement separately from a licensed NONMEM run. Only claim native
execution with the listing and output tables from that run. Neither check
establishes regulatory validation.
