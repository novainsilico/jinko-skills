# Data Search Recipe

## Angles

Use the strongest available identifiers:

- trial or study acronym;
- generic, brand, and research-code drug names;
- known authors;
- population plus outcome or endpoint;
- population plus intervention and severity, comorbidity, or sampling details.

Use `humans[mh] AND english[lang]` for human evidence, `animals[mh]` for animal
evidence, or `"in vitro techniques"[mh]` for in-vitro evidence. Treat
publication type as a post-search signal, not a hard filter, so that older
trials and substudies are not silently excluded.

## Priority

Inspect title, abstract, and available full-text excerpt for evidence matching
the requested variable:

- endpoint values, timepoints, arms, dose/regimen, population, or sample size;
- tables, figures, supplementary material, units, summary statistics, or distributions;
- PK/PD measures such as Cmax, AUC, Tmax, half-life, clearance, concentration time courses, or dose response;
- biomarker or clinical-outcome trajectories.

Set `verification_passed` only when the inspected text supports a relevant data
signal. State exactly what was observed in `verification_note`; otherwise
downgrade priority rather than claiming extractable data.

Use `--fetch-pmc-fulltext` selectively for candidates with a PMCID when the
abstract is insufficient.
