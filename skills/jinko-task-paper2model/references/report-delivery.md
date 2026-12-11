# Report delivery

The renderer builds the layout, checks card URLs against recorded SIDs, refuses
a bare SID in its output, and binds visual evidence to measured targets. Do not
rebuild that by hand.

## Report shape

One title: the supplied paper title, or the generic "Reproduction report",
never one derived from a SID. Then created artifact cards, then source
Reference cards, each an unversioned SDK `.url` alone in a paragraph. Then
findings: outcome, confidence, key agreement or failure, and scope, with every
required target's status, predeclared metric, and tolerance. Then active
decisions with their defense. Evidence matrices, binding tables, and superseded
decisions stay in the local audit, or in an appendix that the user asked for.
Revision links use `url_with_fixed_revision(...)` with normal Markdown labels.

Without tools, reproduce this layout directly, with no wrapper heading before
the title. With no receipts, findings start after the title. Omit empty
sections.

## Claims that must come from evidence

Never infer target independence, absence of source conflicts, completed hashes,
or absence of biological variability from a reviewed source or a missing band.
Keep unprovided independence and provenance claims pending.

Preserve inherited target independence unless recorded selection evidence makes
the target non-independent; document that change. With no supplied value, write
`unknown` or omit the label, and say **required target** everywhere else. Never
clear the stored Boolean: unknown in a handoff does not mean absent in the
stored specification.

Copy `solve_status` from the execution receipt into every section. A failed
comparison after a passed solve is not a failed solve; this rationale is
sufficient: "The model executes, but the required target fails its declared
tolerance." A passed solve, a failed target, a missing measurement, or an RMSE
value never establishes independence or qualitative reproduction: check the
report for unsupported uses of "independent" and "qualitatively reproduced"
before delivery.

## Visual evidence

Plot publication data and actual results on matching axes with units, arm and row
identity, and source locators, showing the predeclared metric and tolerance.
Include failed comparisons and missing curve segments. Describe reported
variability and digitization uncertainty separately, and state when either is
unavailable. Never infer a confidence band from deterministic points, fabricate
a plot, or insert a placeholder image.

Embed with `![caption](path)`: a bullet holding the path does not display it.
Record image and comparison data in `artifacts` with hashes. The renderer embeds
what you supply and does not check its science: review it against retained
data. If plotting fails, say why in `limitations` and keep the metrics. Omit
image records for blocked work. Upload through `jinko-document`, which validates
local paths; never invent a hosted image URL.

## Renderer commands

Without `--profile`, `render` writes the `concise` profile.

```bash
python -m jinko_skills.paper2model_report render --spec reproduction-spec.json \
  --profile audit --out reproduction-audit.md
python -m jinko_skills.paper2model_report render --spec reproduction-spec.json \
  --profile jinko --out reproduction-report.md
python -m jinko.cli.create_document_from_markdown \
  --name "Reproduction report: <paper short title>" \
  --markdown-file reproduction-report.md \
  --output-markdown reproduction-report.upload.md \
  --folder <model-folder-id> --asset-root .
```

The document command previews only: no images uploaded, no hosted URLs returned.
Repeat with `--apply --confirm-digest <preview-digest>` after review. For a later
comparison round, update the same document: pass `--document-sid do-...`,
`--baseline-markdown` set to the last retained upload payload, and a new
`--output-markdown` path, since the command refuses to overwrite one.

## Blocked reports

Use only: title, outcome and confidence, one sentence on the access gap, the
frozen unavailable target, and the source request. State that visuals are
unavailable. Keep schema and pending-operation detail in the local note.

Preserve access results literally: a denial stays `inaccessible`, not
`not_found`. Given only a combined failure, repeat that fact without inventing
routes, URLs, dates, or hashes.

## Source access request

After publisher, repository, and linked-source attempts fail, ask:

> I could not retrieve [exact title, DOI, and supplement filename or primary
> paper]. I tried [URLs and access results]. It is needed for [equation, table,
> parameter, or target]. Do you have access and can you upload it or provide an
> accessible link? I will continue with [independent sources] meanwhile.
> Access status: `awaiting_user_source`.

Add an `awaiting_user_source` retrieval record with the known URL, the requested
source in `purpose`, empty `source_ids`, and the request and affected work in
`note`. With no known URL, record the request in `limitations` until one exists.
This is an access state, not a scientific outcome: `blocked_evidence` stays
reserved for a blocked implementation.
