# SDK Surface

| Need | Typed method |
| --- | --- |
| Create a document from markdown text or a markdown file | `client.create_document_from_markdown(markdown_content=..., name=..., folder=..., description=..., version=...)`, or `markdown_file_path=...` in place of `markdown_content` |
| Retrieve a document | `client.get_document("do-...")` |
| Update a document | `document.update_markdown(markdown_text)`, `document.update_markdown_from_file(path)` |
| Inspect the exported markdown (not a lossless round trip) | `document.content()` |
| Export a LaTeX ZIP, only when a LaTeX archive is specifically wanted | `document.download_latex_zip()` |
| Upload an image to embed | `client.upload_image(image_file_path=...)` |
| Jinkō app URL of the document | `document.url` |
| File-manager URL of an image, for markdown image syntax | `image.url` |

- Write the exact upload payload to a new local path, and report its SHA-256. Never overwrite an earlier approved payload.
- For a historical revision, verify that the SDK/API returns revision-specific content before you rely on it: `revision=n` does not guarantee a historical content response.
