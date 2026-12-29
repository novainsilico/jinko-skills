---
name: jinko-setup
description: >-
  Use when the user wants to connect to Jinkō, install the SDK, set up
  credentials or a .env file, check that a JINKO_API_KEY works, choose the
  JINKO_PROJECT_ID, tell a project key from an organization key, choose
  between JinkoClient and JinkoOrgClient, connect through Jinkō MCP, or debug
  ConfigurationError, AuthenticationError, or AuthorizationError. Authenticates
  and configures access to a Jinkō project. Do not use it to create
  models, vpops, protocols, output sets, or trials.
compatibility: >-
  The MCP path requires a connected Jinkō MCP server. The SDK path
  requires Python 3.11+ and network access. The validation script diagnoses
  missing or outdated SDK installations, credentials, and optional
  python-dotenv support.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.27,<2.0"
license: MIT
---

# Jinkō setup

## Choose how to connect

1. **SDK.** If you can run Python, check the SDK version. For tasks that need
   Jinkō access, run the API key and access checks below. Once access is
   verified, use the SDK and diagnose later errors there.
2. **MCP.** If Python is unavailable or SDK setup stays blocked, follow
   [the MCP steps](references/mcp.md) only if the session exposes Jinkō MCP
   tools. Otherwise, explain the SDK blocker. If SDK setup stops because
   the key is missing, follow [Load the API key](#load-the-api-key) first.
   Most skills show SDK examples. Read the requested skill to identify the
   operations you need, then use the matching MCP tools when available.

Mention MCP to the user only when the session exposes Jinkō MCP tools or the
user asks about MCP.

## Check the SDK version

**SDK VERSION PREREQUISITE:** Before checking SDK credentials or access, read `metadata.requires_sdk` from
the skill that sent you here, or from this skill when called directly. Set
`REQUIRES_SDK` to that exact range and run this in the task's Python environment:

```bash
python -c 'import sys; from importlib.metadata import version; from packaging.specifiers import SpecifierSet; sys.exit(version("jinko-sdk") not in SpecifierSet(sys.argv[1]))' "${REQUIRES_SDK:?Set the range from skill metadata}"
```

On failure, offer `pip install "jinko-sdk${REQUIRES_SDK}"` in the same environment,
then repeat the check.

## Load the API key

Do this before the connection check. `JinkoClient()` reads credentials from
the environment only. The `python -m jinko.cli.*` commands, except
`create_document_from_markdown`, also load a local `.env` when `python-dotenv`
is installed (it is not a dependency of `jinko-sdk`). For that command or your
own script, export the variables of `.env` first
(`set -a; source .env; set +a`), or install `python-dotenv` and call
`from dotenv import load_dotenv; load_dotenv()` before `JinkoClient()`.

1. Use `JINKO_API_KEY` from the environment or `.env`.
2. If the key is missing, ask the user to add it to `.env` and wait for their
   reply. Keep `.env` out of version control and keep the key out of chat.
   If they cannot add it, explain that the SDK needs the key to proceed.
   Offer MCP only if the session exposes Jinkō MCP tools. Wait for their
   agreement before using the connector.

   ```dotenv
   JINKO_API_KEY=YOUR_API_KEY
   JINKO_PROJECT_ID=
   JINKO_BASE_URL=https://api.jinko.ai
   JINKO_URL=https://jinko.ai
   ```

## Verify SDK access

Use the connection check in the task's Python environment.

```bash
python -m jinko.cli.check_jinko_connection
```

1. For a task in one project, use the project ID the user selected. If they
   gave no project, use `JINKO_PROJECT_ID` when it is set.
2. To find a project ID, prefix the command with `JINKO_PROJECT_ID=`.
   It lists visible projects. Use an unambiguous match for the user's project
   name, or show the choices and ask which project to use. A listed project
   can be outside the key scope.
3. Export the chosen ID as `JINKO_PROJECT_ID` and run the check. It verifies
   the key and reads project items. On success, it reports the key type.
   If it fails, follow its diagnostic before proceeding. Use `--show-config`
   to inspect redacted settings when debugging.

For work at the organization level or across projects, see
[Choosing a client](#choosing-a-client). To check project discovery without
selecting a project, run the command with `JINKO_PROJECT_ID=`.

## After Validation

Once the check passes, explore the project with `client.search(...)`: browse
what exists, find an item by name or free text, or orient the user before a
model, protocol, vpop, or trial workflow.

```python
from jinko import JinkoClient

client = JinkoClient()
client.search(limit=20, columns="compact")
```

## Reading SDK signatures

Import only `JinkoClient` and/or `JinkoOrgClient`, and optionally the
exceptions, from `jinko`. The SDK has no `jinko.model` or `jinko.models`
module. Get every other object from the client, then read its signature and
docstring with `help()` when needed:

```python
model = client.get_model("cm-...")
help(client.get_model)
help(type(model))  # every method of the returned object
help(model.simple_solve)
```

Import a class from `jinko.domain` only to name it in a type annotation, for
example `from jinko.domain import Model`. Avoid searching the installed
package source for signatures.

## Choosing a client

`JinkoClient` accepts a project key and an organization key. `JinkoOrgClient`
needs an organization key: the organization routes reject a project key.
Use `JinkoClient()` for work in the project that `JINKO_PROJECT_ID` names.
Use `JinkoOrgClient` when `JINKO_PROJECT_ID` is unset or the task spans
several projects. It reads `JINKO_API_KEY` and `JINKO_BASE_URL` only:

```python
from jinko import JinkoOrgClient

org = JinkoOrgClient()
for project in org.list_projects():
    print(project.id, project.name)

client = org.project(project.id)  # a JinkoClient for that project
```

`org.auth_check()` reads the key's declared scope without a project ID.
`list_projects()` can include projects outside that scope: in a multi-project
workflow, call `client.auth_check()` on each project client and catch
`AuthenticationError` to skip an out-of-scope project. Then request a project
resource to verify actual access. Authentication responses without key
metadata receive a credential check only.

## Troubleshooting

Run the check again and act on its diagnostic. Do not replace it with ad hoc
checks or ask the user to share secrets.
