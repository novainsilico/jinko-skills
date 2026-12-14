---
name: jinko-sdk-setup
description: >-
  Use when the user wants to connect to Jinkō, install the SDK, set up
  credentials or a .env file, check that a JINKO_API_KEY works, choose the
  JINKO_PROJECT_ID, tell a project key from an organization key, choose
  between JinkoClient and JinkoOrgClient, or debug ConfigurationError,
  AuthenticationError, or AuthorizationError. Authenticates and configures
  access to a Jinkō project through the jinko-sdk. Do not use it to create
  models, vpops, protocols, output sets, or trials.
compatibility: >-
  Requires Python 3.11+ and network access. The validation script diagnoses
  missing or outdated SDK installations, credentials, and optional
  python-dotenv support.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.27,<2.0"
license: MIT
---

# Jinkō SDK Setup

Prove that Python authenticates against Jinkō and reads one project item list
before any model, vpop, protocol, output-set, or trial work.

**SDK VERSION PREREQUISITE:** Before any credential or connection check, read `metadata.requires_sdk` from
the skill that sent you here, or from this skill when called directly. Set
`REQUIRES_SDK` to that exact range and run this in the task's Python environment:

```bash
python -c 'import sys; from importlib.metadata import version; from packaging.specifiers import SpecifierSet; sys.exit(version("jinko-sdk") not in SpecifierSet(sys.argv[1]))' "${REQUIRES_SDK:?Set the range from skill metadata}"
```

On failure, stop and offer `pip install "jinko-sdk${REQUIRES_SDK}"` in the same environment,
then repeat the check. For a skill that needs only the package, stop here
on success. It needs no Jinkō credentials.

## Credentials

Do this before the connection check. `JinkoClient()` reads credentials from
the environment only. The `python -m jinko.cli.*` commands, except
`create_document_from_markdown`, also load a local `.env` when `python-dotenv`
is installed (it is not a dependency of `jinko-sdk`). For that command or your
own script, export the variables of `.env` first
(`set -a; source .env; set +a`), or install `python-dotenv` and call
`from dotenv import load_dotenv; load_dotenv()` before `JinkoClient()`.

### Choose the credential

1. If `JINKO_API_KEY` is set in the environment or `.env`, use it: a key
   serves every SDK process of the session.
2. Otherwise, ask the user to add `JINKO_API_KEY` to `.env`, as in this
   sample, and to keep `.env` out of version control. Never ask for a key in
   chat.

   ```dotenv
   JINKO_API_KEY=YOUR_API_KEY
   JINKO_PROJECT_ID=
   JINKO_BASE_URL=https://api.jinko.ai
   JINKO_URL=https://jinko.ai
   ```

   `JINKO_PROJECT_ID` can stay empty with an organization key: see "Choose the project".

### Choose the project

An organization key reaches several projects, so `JINKO_PROJECT_ID` is not
always set.

1. If `JINKO_PROJECT_ID` is set, or the user named a project, use it.
2. Otherwise, run `python -m jinko.cli.check_jinko_connection` without
   `JINKO_PROJECT_ID`: it lists the projects the key can see. Show the list
   and ask the user which project to use. Do not guess a project.
3. Export the chosen id as `JINKO_PROJECT_ID` for the SDK processes of the
   task. For work across several projects, use `JinkoOrgClient` and
   `org.project(project_id)` instead (see "Choosing a client").

## Workflow

After the version check, run the connection check and follow its diagnostic:

```bash
python -m jinko.cli.check_jinko_connection
```

The command:

- Without `JINKO_PROJECT_ID`, lists the projects visible to the key with
  `JinkoOrgClient().list_projects()`. This list does not show the key scope,
  so the command does not report the key type.
- With `JINKO_PROJECT_ID`, constructs `JinkoClient()`, calls
  `client.auth_check()`, then
  `client.search(limit=1, show_table=False, show_table_hint=False)` to prove
  minimal read-only project-item access. On success, it prints minimal
  output, with the key type.
- With `--show-config`, prints presence and redacted values, never the full
  API key. Use it only to debug local setup.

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

Both clients accept a project key and an organization key: choose by task.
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
