# Collaborative Knowledge Curation

Preserve the chain `Reference → Extract → Highlight`, and its links, when you connect curated knowledge to a document or a model. `jinko-context`, "Domain Language", defines the three terms.

## Knowledge Objects

- `reference.bibliography`, and `reference.doi` after PDF upload: the bibliography metadata of a Reference.
- `extract.source`: the Reference of an Extract.
- `extract.highlights`: the pieces of evidence of an Extract. Each `highlight.url` links directly to that highlight in its source Reference: give it when a reader must verify the exact location.
- `extract.formulation`: the stored wording, if present. Keep it distinct from what was selected in the original PDF. `extract.set_description(text)` sets both the description and the formulation.

## Human Review and Classification

Classify evidence only after reviewing the source and record why the selected level is appropriate. The SDK accepts:

- `Statement`: scientific information asserted by the source.
- `Hypothesis`: a proposed explanation based on limited evidence.
- `Data`: experimental values, parameters, figures, or tables.

The optional classification levels are `Weak`, `Medium`, `Strong`, and `Excellent`. A classification type without a level is unevaluated; a `Hypothesis` cannot use `Excellent`. The SDK defines these values, not a scientific scoring rubric: ask the user for their evidence grid or review criteria when none is established.

```python
for extract in reference.iter_extracts(
    kind="Textual",
    classification_type="Statement",
    classification_level="Strong",
):
    print(extract.sid, extract.formulation)
```

## Linking Knowledge to Project Work

Use a Reference or Extract Jinkō URL when documenting an assumption, parameter, equation, or observed datum. For model component metadata, use the relevant model workflow.
