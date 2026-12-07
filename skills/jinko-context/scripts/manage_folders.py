#!/usr/bin/env python3
"""List a Jinkō project's folders, render its tree, and create a folder with --apply."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from jinko import JinkoClient


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--create",
        metavar="NAME",
        help="Create a folder with this name after the read-only folder inventory.",
    )
    parser.add_argument(
        "--parent-id",
        metavar="SID",
        help="Optional parent folder SID for --create.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Create the --create folder. Without it, only preview the creation.",
    )
    args = parser.parse_args()
    if args.parent_id and not args.create:
        parser.error("--parent-id requires --create")
    if args.apply and not args.create:
        parser.error("--apply requires --create")
    return args


def print_folder_inventory(client: "JinkoClient") -> None:
    folders = client.list_folders(recursive=True)
    print("Folders:")
    if not folders:
        print("  <none>")
    for folder in sorted(
        folders, key=lambda item: ((item.parent_id or ""), item.name, item.id)
    ):
        parent = folder.parent_id or "<root>"
        print(f"  {folder.id}\tparent={parent}\t{folder.name}")

    print("\nFolder tree:")
    tree = client.folder_tree(include_project_items=False, return_as_str=True)
    print(tree or "  <none>")


def create_folder(
    client: "JinkoClient", name: str, parent_id: str | None, apply: bool
) -> None:
    siblings = client.list_folders(parent=parent_id, name=name)
    if any(folder.name == name for folder in siblings):
        location = parent_id or "the project root"
        raise SystemExit(
            f"Refusing to create duplicate folder {name!r} below {location}; "
            "use the existing folder SID from the inventory."
        )

    if not apply:
        location = parent_id or "the project root"
        print(f"Would create folder {name!r} below {location}. Run again with --apply.")
        return
    created = client.create_folder(name, parent=parent_id)
    print(f"Created folder: {created.name} ({created.id})")


def main() -> None:
    args = parse_args()
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None
    try:
        from jinko import JinkoClient
    except ImportError as exc:
        raise SystemExit(
            "jinko-sdk is required; run the jinko-sdk-setup skill before this example."
        ) from exc

    if load_dotenv is not None:
        load_dotenv(".env")
    client = JinkoClient()
    print_folder_inventory(client)
    if args.create:
        create_folder(client, args.create, args.parent_id, args.apply)


if __name__ == "__main__":
    main()
