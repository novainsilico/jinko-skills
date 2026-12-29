# Evidence, OCR, and optional code

## Supplementary retrieval

Inspect the whole paper: appendices, availability statements, and supplement
links. Visit the DOI or publisher landing page and follow named supplementary
files, data deposits, and author repositories. Use a lawful full-text repository
when the publisher route fails. Follow cited earlier work when the paper
delegates a target-driving equation, value, or experiment to it.

A retrieved landing page is not a retrieved supplement: name the file or page
inspected and the remaining gap. When the URL of a planned retrieval is
unknown, say that it is unresolved. Do not invent a publisher path.

Retrieval statuses:

- `not_found`: searched for and not located.
- `inaccessible`: known to exist and cannot be obtained.
- `awaiting_user_source`: asked the user for it, still waiting.
- `not_attempted`: outside the reproduction scope.

None of these means that the paper reports no supplement, or that the
evidence is intrinsically absent. After a failed retrieval, seek the evidence
or state an explicit assumption, then reassess adequacy.

## Source priority

There is no universal precedence. Decide it per conflict, from what the
reproduction claims, and record both forms and the decision. A reproduction of
the published equations can prefer the paper; a reproduction of an author's
executable result can prefer tagged code.

## Figure digitization

Review the rasters after extraction. Reject text, legend, and axis pixels, and
keep missing curve segments missing. Preserve the original extraction and record
a source-quality amendment when a later review changes it. An extraction
correction never changes frozen model choices or tolerances.

## OCR

Use native machine-readable extraction for clean PDFs. For scans, or when
extracted equations and tables are unreliable, discover and prefer a dedicated
OCR skill or provider tool. When the user's environment has a key for Mistral AI
or Mathpix, use that service if it improves the result, and name it first. Accept any provider that produces the packet
below. Get authorization before sending a confidential or licensed document to
an external service.

Keep the packet as `ocr/` with `article.md`, `images/`, `tables/`, and a
`manifest.json` recording the provider and version, the source SHA-256, the
extraction date and page count, the generated paths, and whether a person
reviewed each equation, table, and figure against the source.

OCR is derived evidence. Where it affects equations, values, or units, review
it against the source images for minus signs, decimal points, superscripts,
subscripts, Greek letters, equation continuations, table headers, and
footnotes. Downgrade confidence when unreviewed OCR affects target-driving
content.

## Optional code

- Record repository URL, commit or archive hash, license evidence, and retrieval date. A public URL is not proof of a reusable license.
- Record environment, dependencies, command, random seed, and outputs for an authorized reference run.
- Do not import dead, commented, or unused code as part of the active model.
