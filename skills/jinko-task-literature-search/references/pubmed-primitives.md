# PubMed Query Primitives

Use at least one tag of this table in every angle. A bare keyword query is a last resort.

## Field tags

| primitive | use |
|---|---|
| `term[mh]` | MeSH heading with explosion (all narrower descendants). Default for an entity with a clean MeSH home. |
| `term[mh:noexp]` | Exact MeSH heading, when the hierarchy is broader than the question: `"Diabetes Mellitus, Type 2"[mh:noexp]` keeps T1D-related papers out. |
| `term[mh:major]` | Major topic only. For an orientation Knowledge query, not a Data search, where every mention may carry a usable table. |
| `term[tiab]` | Title or abstract. Use when MeSH coverage is incomplete (new term, broad concept, brand name), and as a complementary angle to `[mh]`: MeSH indexing lags new papers by weeks to months. |
| `term[ti]` | Title only, for exact-title fallbacks (trial acronyms, model names). |
| `Type[pt]` | Publication type, a hard filter: a wrong one (`Review[pt]` on a Data search) silently drops relevant trial publications. Common values: `Review[pt]`, `Randomized Controlled Trial[pt]`, `Clinical Trial, Phase III[pt]`, `Clinical Trial, Phase II[pt]`, `Clinical Trial, Phase I[pt]`, `Meta-Analysis[pt]`, `Practice Guideline[pt]`, `Observational Study[pt]`. Combine several with `OR` inside parentheses. |
| `Lastname FN[au]` | Author, first initial only. Use in a user-approved follow-up, after the first pass surfaces relevant authors, unless authoritative seeds were supplied. |
| `Journal Title[ta]` | Journal abbreviation, for high-impact venues: `Nat Rev Drug Discov[ta]`, `Lancet[ta]`, `N Engl J Med[ta]`, `Annu Rev *[ta]` (the trailing `*` matches the *Annual Review of …* family). Usually after the first pass surfaces relevant journals, unless authoritative seeds were supplied. |
| `("YYYY"[PDat] : "YYYY"[PDat])` | Date range. `"3000"` as the upper bound means "up to now": `("2015"[PDat] : "3000"[PDat])`. Default to the last 10 years for Knowledge reviews; loosen for landmark or historical evidence. |
| `english[lang]` | On by default for human-scale Knowledge and Data; drop when the user explicitly wants non-English literature. |
| `humans[mh]` | On by default for human-scale Knowledge and Data; drop for basic-biology pathway searches and for animal or in-vitro Data branches. |
| `NOT (animals[mh] NOT humans[mh])` | Excludes animal-only studies and keeps mixed translational papers that mention humans. Default for Models searches (route animal models to Data, animal studies); also for human Knowledge searches that keep mixed-species reviews. Never plain `NOT animals[mh]`: it removes every paper indexed under any animal MeSH descendant. |

## Combining clauses

- Combine clauses with `AND`, `OR`, `NOT`, and parentheses.
- Inside an entity clause, join the synonym set of the Entity Table with `OR`: `("ASCVD"[tiab] OR "atherosclerotic cardiovascular disease"[mh] OR "atherosclerosis"[mh])`.
- Between clauses, use `AND` to compose entity, publication-type, date, and species constraints. Run distinct angles separately so provenance is preserved.
