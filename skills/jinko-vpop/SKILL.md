---
name: jinko-vpop
description: >-
  Use when the user wants to upload a Jinkō virtual population (vpop) from CSV
  or a pandas DataFrame, create a vpop design from marginal distributions or
  from a model, generate a vpop from a vpop design, inspect vpop content or
  statistics, or edit an existing vpop design.
compatibility: >-
   Check set-up with the `jinko-sdk-setup` skill. Needs the `jinko-context` skill. Creating vpops or vpop designs requires write access to the Jinkō project. DataFrame creation requires pandas.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Jinkō Vpop SDK Workflows

Read `assets/distrib.json` before adding or changing marginal distribution shapes. Defer deeper distribution design to a dedicated distribution skill when one is available.

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.
> Use `JINKO_API_KEY` when it is set. Only without a key, call
> `get_session_code` again before this skill's own SDK process, because a
> session code can be exchanged only once.

## Core Rules

- `model.create_vpop_design_from_model()` (or `client.create_vpop_design_from_model(model)`) pre-fills a design from the `i::vpop` inputs of a model. Its marginals are placeholders, not evidence: replace each one with a distribution from the source data before generating.
- Check `design.diagnostics` (or `design.get_sanity()`) and fix its errors before `design.generate_vpop()`.
- A generated or uploaded Vpop is not edited in place: edit the vpop design, then generate a new Vpop.
- Edit a design through `design.descriptors` (`create*`/`set_distribution*`) and `design.correlations`, not by replacing the raw payload.
- Require explicit confirmation or script `--apply` before creating or updating project items.
- Descriptor IDs in CSV headers and marginal designs must be the model's component IDs, not biological labels such as `age` or `weight`, when the vpop drives that model.
- Reject a marginal list with a duplicate descriptor ID: a mapping would silently drop the earlier entry.
- Follow "Project folder hygiene" of `jinko-context`.

Read `references/vpop-design.md` for the SDK calls that create a design, check its diagnostics, edit it, and generate a vpop.

## SDK Scripts

Prefer these scripts to long Python in chat. Run them from the project folder. `vpop.csv` and `design.json` are files that you write: `assets/toy_marginals.json` shows the shape of `design.json`.

- `jinko.cli.create_vpop_from_csv`: uploads a CSV, or goes through a pandas DataFrame with `--method dataframe`. Run it without `--apply` first: it validates the CSV header and row count.
- `jinko.cli.create_vpop_design_from_design`: takes a list of unique `{ "id": ..., "distribution": ... }` entries, such as `assets/toy_marginals.json`, and converts it to the mapping of `client.create_vpop_design_from_design(marginal_distributions=...)`. `--generate` then generates a vpop once diagnostics pass.
- `jinko.cli.inspect_vpop`: prints the content, description, or statistics of a vpop.
- `jinko.cli.edit_vpop_design`: updates or adds descriptors one at a time, reports the IDs already applied if a later edit fails, and runs diagnostics after the edits before it reports success.

```bash
python -m jinko.cli.create_vpop_from_csv --csv vpop.csv --folder 2026-06-15-vpop-study --create-folder --apply
python -m jinko.cli.create_vpop_design_from_design --design design.json --model-sid cm-... --apply --generate
python -m jinko.cli.inspect_vpop --vpop-sid vp-... --statistics --correlations
python -m jinko.cli.edit_vpop_design --vpop-design-sid vd-... --design design.json --apply
```

## CSV Upload

One row per patient: `patientIndex` first, then one column per descriptor.

```csv
patientIndex,Dose,k_elim
1,1.0,0.08
2,1.2,0.12
```

`Dose` and `k_elim` match the toy model of `python -m jinko.cli.create_minimal_model`.

- `client.create_vpop_from_csv(csv_file_path=..., name=..., folder=folder)`, or `csv_content=...` in place of the path.
- `client.create_vpop_from_dataframe(df, name=..., folder=folder)`: serializes to CSV internally.

## Log-scale distributions

These rules apply to every `LogUniform`, `LogNormal`, or `LogNormalTruncated` payload, including one set through `design.descriptors`.

`LogUniform` samples between `base**lowBound` and `base**highBound`. Physical values in these fields are wrong: 0.001 to 10 with `base: 10` gives values between about 1 and 1e10. The design diagnostics accept this payload, so the error shows up only in the generated Vpop.

| Field | Scale | Physical range 1e-4 to 1e-2, `base: 10` |
|---|---|---|
| `LogUniform` `lowBound`, `highBound` | `log_base(value)` | `-4`, `-2` |
| `LogNormal`, `LogNormalTruncated` `mean`, `stdev` | `log_base(value)` | median 1e-3: `mean: -3` |
| `LogNormalTruncated` `posLowBound`, `posHighBound` | physical value | `1e-4`, `1e-2` |

Write each log-scale payload in this order:

1. Write down the physical range or median in the descriptor unit, from the source.
2. Compute the log-scale parameters with code, not by hand: `math.log(value, base)`, or `math.log10(value)` for `base: 10`. A physical bound of 0 or less has no logarithm: use a positive lower bound or a different distribution.
3. Convert back and state the physical result in your reply before you create the design: "`LogUniform(lowBound=-4, highBound=-2, base=10)` samples 1e-4 to 1e-2."
4. Stop if the round trip does not give the source range. A typical sign of physical values in log fields: `lowBound` and `highBound` are both positive for a parameter smaller than 1.
5. After you generate the Vpop, read the descriptor statistics with `python -m jinko.cli.inspect_vpop --vpop-sid vp-... --statistics`, and compare the minimum, maximum, and median with the range of step 1.

```json
[
  {"id": "k_on", "distribution": {"tag": "LogUniform", "lowBound": -4, "highBound": -2, "base": 10}},
  {"id": "k_elim", "distribution": {"tag": "LogNormalTruncated", "mean": -1, "stdev": 0.3, "posLowBound": 0.01, "posHighBound": 1, "base": 10}}
]
```

A CMA-ES prior keeps physical `min_bound` and `max_bound` (`jinko-calibration-cmaes`): convert bounds before you copy them between a calibration prior and a vpop design.

## Mixture distributions

Each `mixture` item is a `[weight, distribution]` pair. The weights are relative, not probabilities: Jinkō normalizes them, so they do not have to sum to 1. Use positive round integers: `2` and `1` for a 2:1 split, not `0.6666667` and `0.3333333`; `27` and `173` for a published 13.5% subgroup, or `1` and `6` if that precision is enough.

```json
{"id": "k_elim", "distribution": {"tag": "Mixture", "mixture": [
  [2, {"tag": "LogNormal", "mean": -1, "stdev": 0.2, "base": 10}],
  [1, {"tag": "LogNormal", "mean": -0.5, "stdev": 0.2, "base": 10}]
]}}
```

Each component follows its own scale rules, including the log-scale rules above.
