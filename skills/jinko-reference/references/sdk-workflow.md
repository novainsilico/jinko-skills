# Reference SDK Workflow

## Retrieve PDFs and Extracts

```python
reference = client.get_reference("so-EXAMPLE")
reference.file.save_content_to_file("downloads/nova-study.pdf")
pdf_bytes = reference.file.content()
```

- `save_content_to_file` takes an authorized file path, not a directory, and creates missing parent directories. Use `reference.file.content()` only when bytes are needed in memory.
- Inspect `reference.bibliography`, `reference.doi`, and `reference.iter_extracts()` before you create a duplicate. Filter `iter_extracts` by kind or classification on a large collection.

```python
extract = client.get_extract("as-EXAMPLE")
extract_payload = extract.content()
print(extract.formulation)
for highlight in extract.highlights:
    print(highlight.url, highlight.text)
```

`highlight.file` is the image of a rectangular, formula, data table, or plot highlight, as a file like `reference.file`. It is `None` without an image, as for a textual highlight. Save it with `highlight.file.save_content_to_file(path)`.

## Create a Reference

`client.find_references_by_doi` returns a list of References. It ignores case, a `doi:` prefix, and a `https://doi.org/` prefix. It does not return deleted References or References without a DOI. It reads each Reference of the project, so call it once per DOI and keep the result.

```python
reference = client.create_reference_from_pdf(
    pdf_file_path="papers/nova-2021.pdf",
    name="Nova 2021",
    folder="literature",
)
```

`client.create_reference_from_doi("10.1000/example")` needs no PDF: the API fetches the bibliography from Crossref.

Attach the PDF later to a Reference that has none. A Reference that already has a PDF raises `ConflictError`: Jinkō cannot replace it.

```python
reference.attach_pdf(file_path="papers/nova-2021.pdf")
```

Either method takes `auto_extract_from_ocr=True`: Jinkō then creates figure and table extracts from the PDF, as rectangular extracts. List them with `reference.list_extracts(kind="Rectangular")` before you create a manual one, and reuse a match.

## Textual Extracts

Copy a distinctive quote from the PDF's native text layer. `page_hints` accepts a one-based page number or a sequence of pages.

```python
extract = reference.create_extract_from_pdf_quote(
    "Tumor volume was assessed every two weeks.",
    page_hints=4,
    classification_type="Data",
    classification_level="Strong",
    name="Tumor-volume assessment schedule",
)
print(extract.sid)
```

The matcher tolerates common encoding and whitespace differences and can bridge page breaks or intervening table content. It can locate many mathematical expressions, but complex formatting may still fail.

## Manual, Formula, and Rectangular Extracts

Use `assets/manual-anchors.example.json` as the payload shape. Anchors use one-based `page` values and top-left-origin `x`, `y`, `width`, and `height`: several anchors for multi-line text, one for a rectangular crop.

```python notest
text_extract = reference.create_extract(
    anchors=anchors,
    text="The study-reported statement.",
    classification_type="Statement",
)

figure_extract = reference.create_extract(
    anchors=rectangular_anchors,
    name="Figure 2",
)
```

Quote matching can also create a formula, data-table, or rectangular extract: pass `latex` (with optional `mathjs`), `data_table`, or `kind="Rectangular"`. Provide at most one of `text`, `latex`, and `data_table`.

## Edit an Extract

- `extract.rename(name)`, `extract.move_to_folder(folder)`, `extract.delete()`.
- `extract.set_description(text)` also replaces the formulation.
- `extract.set_classification(classification_type, classification_level=None)`: see [knowledge curation](knowledge-curation.md) for the values.
- The API cannot change the highlighted text of an existing extract.

## Failure Handling

- **Missing PDF extra:** install `jinko-sdk[pdf]` in the environment that runs the SDK.
- **Quote not found:** use a longer distinctive quote from the native text layer, then add page hints.
- **Ambiguous quote:** use a longer quote or narrow the one-based page hints; do not choose an occurrence arbitrarily.
- **Scanned PDF:** quote matching cannot OCR it. Obtain user-approved anchors or use a separately approved OCR workflow.
