---
name: jinko-task-annotate-model
description: >-
  Use when the modeler asks to annotate an existing Jinkō model, or to tag its
  components by granularity, phenomenon, or readout from project evidence
  (References, Documents, or Extracts).
compatibility: >-
  Check set-up with the `jinko-sdk-setup` skill. Reading References needs
  `jinko-sdk[pdf]`. Needs one LLM provider: a `TYPESAFE_API_KEY` for Jev, a
  Claude Code or Codex subscription sign-in, or an `ANTHROPIC_API_KEY` or
  `OPENAI_API_KEY`. Saving the tags requires write permission on the model.
metadata:
  author: Nova In Silico
  requires_sdk: ">=1.26,<2.0"
license: MIT
---

# Annotate a model

> **PREREQUISITE:** This skill needs an initialized `jinko-sdk` connection
> and an SDK that satisfies its `metadata.requires_sdk` range. Run the
> `jinko-sdk-setup` skill, and proceed only once its check passes. If that
> skill is not found, install it from `novainsilico/jinko-skills`.

Only steps 3 to 5 use the SDK: run the check before step 3. Steps 1 and 2
proceed without it.

The command saves the tags as a new revision of the model. The modeler's
request to annotate covers that change.

Open with this explanation:

Each component in your model can receive at most one tag in each eligible category:

- **Granularity** groups compartments, species, and time-dependent variables by biological or spatial scale, such as a cell or an organ.
- **Phenomenon** identifies the mechanism or submodel a component belongs to.
- **Readout** identifies the observation level of a time-dependent quantity measurable in real life, such as a clinical endpoint.

1. Select the first available provider in this order, unless the modeler asks for another one. Never ask for a key in chat.
   - **Jev** (`jev`): `TYPESAFE_API_KEY` is set. Check with `test -n "${TYPESAFE_API_KEY:-}" || grep -qs '^TYPESAFE_API_KEY=.' .env`; it prints no key.
   - **A subscription**: Claude Code signed in with a Claude subscription (`claude-code`, when `claude auth status` reports `"authMethod": "claude.ai"`), or Codex signed in with a ChatGPT account (`codex`, when `codex login status` reports ChatGPT).
   - **An API key**: `ANTHROPIC_API_KEY` (`anthropic`) or `OPENAI_API_KEY` (`openai`), in the environment or `.env`.

   If none is available, offer to set `TYPESAFE_API_KEY` privately and recheck, or to sign in to a subscription client.

   For every provider except Jev, pass its smallest fast current model as `MODEL_ID`.
2. Name the provider that will receive the component definitions and evidence. Ask which evidence to share: all References and Documents in the project, only those directly in the model's folder, or specific Jinkō item links (References, Documents, or Extracts). Wait for the choice and any requested links.
3. When the selection has more than five sources or the command reports that the evidence exceeds the 400k-character limit, prefer passages over full items: search the selected sources for each component, ask the modeler to confirm the relevant text Jinkō Extract links, and run with `--scope links`. Jev automatically selects focused passages per batch when sources exceed 32k characters. Image-only Extracts without text or LaTeX are skipped with a warning.
4. Resolve `CATALOG` to the absolute path of this skill's [catalog](references/catalog-v1.json). Pass `--link URL` once per linked item. Pass `--replace` when re-running on an already-tagged model if you want abstentions to clear stale tags in eligible scopes. Report any unreadable item and ask for a revised selection. Run the command from the project folder. For session authentication, obtain a fresh session code for this command.

   ```sh
   python -m jinko.cli.annotate_model --model-sid "$SID" --provider "$PROVIDER" ${MODEL_ID:+--model-id "$MODEL_ID"} --scope "$SCOPE" --catalog "$CATALOG"
   ```

5. Report the fixed revision `url`, the `sid`, and the `revision` that the command prints. If `changed` is false, tell the modeler no new version was needed. If the save result is uncertain, inspect version history before retrying.
