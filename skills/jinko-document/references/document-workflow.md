# Document Workflow Notes

## Supported authoring path

Markdown in, Jinkō document out: headings, bullet and task lists, tables, code blocks, emphasis, inline or standalone links, and markdown image syntax.

Equations are markdown content that the user supplies: inline between single dollar signs, for example `$C(t) = C_0 e^{-kt}$`, and display in a fenced code block labelled `mathBlock` (example in `assets/example_document.md`). Preserve the mathematical content exactly. Do not claim that the skill can derive equations from PDFs or notebooks.

## Fetching a document back out

`document.content()` can normalize rich document structures. Observed: blank or changed table headers, altered multiline rows, changed equation syntax, and code-styled link labels that become code-wrapped markdown links. Before its output goes into `update_markdown()`, compare headings, tables, equations, links, and expected result/history sections with the approved source.

When no payload exists locally, the export is the only starting point for a mirror. Repair it before the first update from it: besides the normalizations above, a bare Jinkō link comes back as `[url](url)`, which no longer renders as a card, and an uploaded image comes back with its Jinkō file URL in place of the local path. Compare the repaired file with the rendered document, and ask the person when the intended form is not clear.

## Jinkō rendering rules

Image: standard markdown image syntax with a Jinkō image URL, `![alt](https://.../file-manager/<uuid>)`, or with a public external image URL that Jinkō can reach.

## Extracts in documents

The importer reads extract (`as-...`) URLs line by line:

| Markdown line | Result |
| --- | --- |
| URL alone on its line | The highlighted PDF text (or the figure), then the extract badge |
| `Sentence. <URL>` | The sentence, then the badge |
| `Sentence. <URL-A> <URL-B>` | The sentence, then both badges side by side |

- Reword: edit the sentence text, and keep the bare URL at the end of the same line.
- Merge: write one sentence, and put all the URLs at its end, separated by spaces. Do not re-create extracts for this.
- Keep each sentence and its URLs on one line. A line break before a URL splits the paragraph, and a URL alone on its line inserts the highlighted text again.
- `document.content()` exports side-by-side badges on separate lines. Put those URLs back on the sentence line before you send the markdown again.
- `extract.set_description(text)` (`jinko-reference`) changes the formulation stored on the extract itself. It does not change the text of existing documents or the text that a URL alone inserts.

## Local images

The script owns the local images. In the preview, before it constructs a client, it checks each declared image:

- The path resolves relative to the markdown file and must stay in that directory, also after symlinks resolve. `--asset-root` authorizes a deliberately shared directory. Filesystem and home directories are rejected as too broad.
- The extension and the signature must identify a GIF, JPEG, PNG, SVG, or WebP image.

With `--apply`, it uploads each image with `client.upload_image(image_file_path=...)` and replaces the target with the returned Jinkō file URL. Leave no unresolved local path in the markdown sent to Jinkō.

## References and bibliography

Link a citation label or a bibliography entry to the URL of an existing Jinkō Reference. Plain in-text citations such as `[1]` and `[2]` stay plain markdown text unless the bibliography links them to project items.

Each manifest entry identifies an existing Reference with exactly one `sid` or `url`. A title is display metadata, not identity: this workflow never searches by title, and never creates a Reference from a PDF.
