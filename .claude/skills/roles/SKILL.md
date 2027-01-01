---
name: roles
description: >-
  Pin a model/harness to any canonical kickoff role (planner, reviewer, coder,
  critic) or configure the strategist role (model, effort, and
  auto_after_kickoff toggle), or show the current pins. Updates kickoff.yaml
  while preserving human comments and other sections. Orchestration and build
  gates always stay on the current session's model. Invoke as /roles in Claude
  Code or Antigravity, or $roles in Codex; arguments show, set, reset, or
  apply a preset to the pins.
argument-hint: "[<harness>] <role>: <model> [effort <level>], ... | strategist [auto_after_kickoff=true|false] [model=<m>] [effort=<e>] | preset <quality|balanced|economy> [same-harness|cross-vendor] | reset"
allowed-tools: Bash
last-reviewed: 2026-12-31
---

# Roles — Pin models/harnesses to the canonical roles

## Workflow selection

Product defaults are `workflow.mode: auto` with OpenAI and Gemini models (`agy: neon`, `codex: gpt-6.3-astra`) and cross-vendor advisory preference (`gpt-6.3-astra` advises Antigravity work; `neon` advises Codex work). An eligible primary plans/codes inline; a constrained primary uses delegated roles. `./bin/kickoff-config show workflow` shows the configured authority and role execution. `set-workflow --file <json>` updates the complete workflow section atomically; `reset workflow` restores defaults. Existing `quality`/`balanced`/`economy` presets configure OpenAI/Gemini role bundles (`gpt-6.3-astra` and `gpt-6.2-sol`, with `neon` for cross-vendor Codex advice). Do not describe dormant planner/coder pins as active in primary mode. Use explicit deployment targets for managed backends; preserve credential/handling restrictions. Kickoff consults optional usage tooling before model preflight.

For external Neon advice configure `workflow` (`adviser_models` + `allowed_harnesses`), not a direct CLI pin in `role_models`. Follow [`policies/role-models.md`](../../../policies/role-models.md#external-antigravity-advice).

The `strategist` role lives in its own top-level `strategist` block in `kickoff.yaml` (`auto_after_kickoff: true`, `model: neon`, `effort: high`) so it applies in both primary and delegated modes. Legacy Anthropic selectors remain supported in `bin/kickoff-config` for existing configurations, but are deprecated and excluded from shipped defaults and presets.

Methodology changes to this configuration are primary one-shot, without independent review, with commit/push authority after required checks.

This skill is a thin wrapper over the deterministic `bin/kickoff-config` manager — the parse, validate, round-trip-safe section update, and atomic write are mechanical (per [`policies/mechanistic-vs-intelligence.md`](../../../policies/mechanistic-vs-intelligence.md)), so this skill only translates the request and echoes the result. The rules the orchestrator obeys live in [`policies/role-models.md`](../../../policies/role-models.md) and [`policies/strategist.md`](../../../policies/strategist.md).

## Vocabulary

- **Harness sections** (which harness is orchestrating): `default` (base layer, applies under every harness), `agy`, `codex` (plus supported-deprecated `claude`).
- **Intra-phase roles (`role_models`):** `planner` → `phase-planner`, `reviewer` → `plan-reviewer`, `coder` → `phase-coder`, `critic` → `code-critic`.
- **Inter-phase role (`strategist`):** `strategist` → `.claude/agents/strategist.md`, configured via `set-strategist` (`auto_after_kickoff=true|false`, `model=<model>`, `effort=<effort|default>`).
- **Models (OpenAI and Gemini):**
  - `default` — native: the orchestrator's own session model (no CLI).
  - `neon` — Antigravity (`agy`) / `gemini-4-neon` (used for `agy` primary, external `codex` cross-vendor advice, and `strategist`).
  - `codex` — `codex` CLI, its configured default model.
  - `gpt-6.3-astra` — `codex --model gpt-6.3-astra` (default OpenAI lead/strong pin).
  - `gpt-6.2-sol` — `codex --model gpt-6.2-sol` (balanced/economy OpenAI pin).
  - `astra` — `codex --model gpt-6-astra`; `sol`, `luna` — `codex --model gpt-6.1-sol|gpt-6-luna`; `terra` — `codex --model gpt-5.6-terra`.
  - For an approved [exact deployment](../../../policies/role-models.md#selecting-an-exact-session-model), use its declared selector. Only an explicitly configured Codex target listing `persistent` accepts that role effort. Set primary effort in the invoking session.
- **Reasoning effort:** a separate optional field, validated against the selector-specific supported subset in [`policies/role-models.md`](../../../policies/role-models.md#human-editable-configuration). Native `default` rejects explicit effort; `ultra` is not enabled. Omission retains configured effort.

Resolution for an intra-phase role under harness `H`: `H`'s section, else the `default` section, else native. The shipped/reset workflow uses auto authority and cross-vendor preference.

## Parse arguments

Raw arguments: `!{ARGUMENTS}`

- **Empty** → show current pins, strategist configuration, and resolved view: run `./bin/kickoff-config show`.
- **`strategist ...`** → translate to `./bin/kickoff-config set-strategist [auto_after_kickoff=true|false] [model=<model>] [effort=<effort|default>]`, or `./bin/kickoff-config show strategist` when no fields are given.
- **`reset [strategist|models|workflow|all]`** (or `--reset`) → restore shipped defaults for the named scope (`models` if omitted): run `./bin/kickoff-config reset <scope>`. Timeout calibration and data under `extensions` remain untouched unless `all` is requested.
- **Preset request** (`quality`, `balanced`, or `economy`, optionally prefixed by `preset`) → run `./bin/kickoff-config apply-preset <name> [--review same-harness|cross-vendor]`. Omitted review mode is `same-harness`.
- **One or more intra-phase role assignments**, optionally preceded by a **harness token** (`default`/`agy`/`codex`) → translate to field-path assignments and run `./bin/kickoff-config set-models <harness> <role>.model=<model> [<role>.effort=<effort>] ...`. With no harness token, use `default`. Use `<role>.effort=default` to remove an explicit effort field.

If the request is vague or uses a synonym (e.g. "turn off auto strategist", "put the coder on gpt-6.2-sol"), resolve it to concrete fields using the vocabulary above, state the mapping you chose, then run the manager. If genuinely ambiguous, ask rather than guess.

## Run

Invoke the script with the resolved arguments, e.g.:

```bash
./bin/kickoff-config set-models codex coder.model=gpt-6.2-sol coder.effort=high
```

Strategist examples:

```bash
./bin/kickoff-config set-strategist auto_after_kickoff=false
```

```bash
./bin/kickoff-config set-strategist model=neon effort=high auto_after_kickoff=true
```

Preset examples:

```bash
./bin/kickoff-config apply-preset balanced
```

```bash
./bin/kickoff-config apply-preset quality --review cross-vendor
```

The manager validates the complete document, updates only its target section, preserves comments, ordering, quoting, and data under `extensions`, then atomically replaces the file and prints the resolved view. A non-zero exit means nothing was written — surface its error message verbatim and do not retry with the same bad value.

## Report

Echo the script's output so the user sees the config and the resolved view. When any role resolves to a non-`default` model, add a one-line reminder:

> These take effect on the next `kickoff` or `strategist` run. Fail-closed preflight aborts before phase mutation if a required external CLI, authentication path, or model is unavailable; a later runtime failure preserves evidence and follows governed recovery without silently changing model or effort.

Once `./bin/kickoff-config show` validates the edited configuration, commit that one file by explicit path and non-force-push it ([`policies/human-in-the-loop.md`](../../../policies/human-in-the-loop.md)). The change is small, mechanically validated, and exactly what the user asked for; park delivery and report instead if validation fails, if `git status` shows a path this skill did not touch, or if the upstream is missing or ambiguous.

## Notes

- The config file is `kickoff.yaml` at the repo root and is deliberately human-editable. `roles` is a convenient validated editor for its role and strategist sections, not its owner.
- `roles` is universal — carried into every project `stamp` derives.
