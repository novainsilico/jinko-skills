# Folder Management

To inspect the folders of a project, run `python -m jinko.cli.manage_folders` from the project folder: it loads `.env` from the current folder when `python-dotenv` is installed, lists every folder, and renders a folders-only tree by default.

Creating a folder changes the connected project. Confirm the target name and the optional parent-folder SID with the user, even when they asked for the folder, then run either form. `--create` alone previews the creation; `--apply` creates the folder.

```bash
# Create a root folder.
python -m jinko.cli.manage_folders --create "Analysis" --apply

# Create a direct child of an existing folder SID.
python -m jinko.cli.manage_folders \
  --create "Figures" --parent-id "fo-..." --apply
```

The script refuses to create an exact duplicate below the requested parent, also in a preview.

To rename, recolor, or move a folder, call `folder.update(name=..., color=..., parent=...)` on a `Folder` returned by `client.get_folder(...)`, `client.get_folder_by_name(...)`, or `client.list_folders(...)`. Pass only the fields to change. `parent=None` moves the folder to the project root.

`folder.delete()` deletes the folder, all its descendant folders, and every project item they contain. With only the folder ID, `client.delete_folder(folder_id)` has the same effect. Before either call, show the user the folder tree with its project items and get explicit confirmation.
