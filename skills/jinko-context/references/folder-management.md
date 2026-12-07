# Folder Management

Use `scripts/manage_folders.py` when a user needs to inspect a project's folders or create one. The script loads `.env` from the current folder when `python-dotenv` is installed, lists every folder, and renders a folders-only tree by default. Run it from the project folder, and call it with the full path of the `jinko-context` skill folder:

```bash
python scripts/manage_folders.py
```

Creating a folder changes the connected project. Confirm the target name and optional parent-folder SID with the user, even when they asked for the folder, then run either form. `--create` alone previews the creation; `--apply` creates the folder.

```bash
# Create a root folder.
python scripts/manage_folders.py --create "Analysis" --apply

# Create a direct child of an existing folder SID.
python scripts/manage_folders.py \
  --create "Figures" --parent-id "fo-..." --apply
```

The script refuses to create an exact duplicate below the requested parent, also in a preview.

To rename, recolor, or move a folder, call `folder.update(name=..., color=..., parent=...)` on a `Folder` returned by `client.get_folder(...)`, `client.get_folder_by_name(...)`, or `client.list_folders(...)`. Pass only the fields to change. `parent=None` moves the folder to the project root.

`folder.delete()` deletes the folder, all its descendant folders, and every project item they contain. When you only hold the folder ID, call `client.delete_folder(folder_id)` instead of resolving the `Folder` first; the effect is the same. Either way, show the user the folder tree with its project items and get explicit confirmation before you delete.
