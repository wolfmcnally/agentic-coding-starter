---
name: strategist
description: >-
  Query or steer repository strategy directly with a fresh independent
  strategist sub-worker: audit completed work and the remaining plan against
  project intent, scrutinize plan efficiency and architectural leverage,
  evaluate ready-phase parallelism and worktree merging, maintain durable
  reports under plan/strategy/, and apply bounded plan corrections. Lifecycle
  hooks (stamp with real phases, cold teach/learn retrofit, and post-kickoff
  delivery) invoke strategist automatically by default (toggle via
  strategist.auto_after_kickoff in kickoff.yaml), so users do not need to run
  it manually during setup or phase close. Invoke as /strategist [<prompt>] in
  Claude Code or Antigravity, or $strategist [<prompt>] in Codex.
argument-hint: "[<prompt>]"
last-reviewed: 2026-12-31
---

# Strategist — Inter-Phase Oversight and Plan Alignment

Launch a fresh, independent `strategist` sub-worker following [`.claude/agents/strategist.md`](../../agents/strategist.md) and [`policies/strategist.md`](../../../policies/strategist.md). Automatic lifecycle hooks invoke the strategist without user action after initial product plan creation (`stamp` with concrete phases or cold `teach`/`learn` retrofit) and after each `kickoff` finishes delivery. The primary reason an operator invokes `/strategist <prompt>` or `$strategist <prompt>` directly is to **query or steer the repository's strategy** (pressure-testing the roadmap against a new directive, evaluating a phase split or pivot, checking ready-phase concurrency, or requesting bounded `plan/` updates). The strategist remains read-only on product code and persists durable append-only reports and time-bound watch lists under `plan/strategy/`.

## Parse arguments

Raw arguments: `$ARGUMENTS`

- **Non-empty `<prompt>`:** Pass the operator's prompt verbatim to the new strategist sub-worker so it follows the strategist procedure to answer, audit, or implement the requested strategic analysis or plan adjustment.
- **Empty:** Run a standard strategic audit of the most recently completed work, the active watch list in `plan/strategy/`, and all remaining `ready` and upcoming phases in `plan/`.

## Step 1: Resolve strategist configuration

Run `./bin/kickoff-config show strategist` to inspect the repository's validated `strategist` configuration in `kickoff.yaml`:

- `auto_after_kickoff`: whether lifecycle hooks (`stamp` with real phases, cold `teach`/`learn` retrofit creating an initial product plan, and post-`kickoff` delivery) invoke this skill automatically (default `true`; operator-invoked calls always run regardless of this toggle).
- `model` and `effort`: the configured strategist model and reasoning effort (shipped default: `neon` at `high` effort).
- `role_timeouts.roles.strategist`: generous runaway-only hard and idle clocks (shipped default: `3600s` hard, `1200s` idle, `120s` first event; never a turn limit).
- `research_budgets.strategist`: originating-search query budget (shipped default: `12`).

Never silently downgrade the configured model or effort, and never impose a turn cap.

## Step 2: Launch a fresh independent sub-worker

Dispatch a **new sub-worker** (never reuse an implementer's or phase orchestrator's dirty context) using the resolved strategist model, effort, timeouts, and research budget:

1. **Prefer a supported cross-harness or native sub-worker launcher** per [`policies/role-models.md`](../../../policies/role-models.md#optional-cross-harness-coordination) that honors the configured strategist model, effort, working directory, and generous timeout budget:
   - When `strategist.model` resolves to `neon` (`agy`):
     - If the current host is Antigravity, launch a fresh independent sub-agent passing the explicit resolved model and effort selector (for example, `Gemini Neon (High)` for `neon` at `high` effort) — never pass `"inherit"` for an explicit pin, because inheriting silently drifts whenever the invoking session runs on a different model or effort.
     - If the current host is another harness with a supported external Antigravity launcher, launch a fresh independent `agy` worker on `neon` at the configured effort.
   - When `strategist.model` resolves to a direct CLI model (such as `gpt-6.3-astra`, `gpt-6.2-sol`, or `codex`):
     - Launch via a supported cross-harness launcher or `./bin/kickoff-config watch --role strategist ...` with the configured `role_timeouts.roles.strategist` clocks and `research_budgets.strategist`.
   - When `strategist.model` is `default`: launch a fresh independent native sub-agent on the current session's model (the only case where `"inherit"` is permitted).
2. **Fail honestly if the pinned venue is unreachable.** If the configured strategist model cannot be launched on the current host, report the exact missing venue/launcher and let the operator decide whether to adjust `strategist.model` via `./bin/kickoff-config set-strategist` or run on another host — never silently substitute another model.

## Step 3: Compose the sub-worker brief

Hand the new sub-worker:

- Exact instruction to read and follow `.claude/agents/strategist.md` and `policies/strategist.md`.
- The trigger (`operator-prompt` with `$ARGUMENTS` verbatim, `post-kickoff` with the completed phase ID, commit SHA, and any parked criteria, or `initial-plan` after `stamp` or cold `teach`/`learn` retrofit).
- Explicit custody boundaries: read-only on product code, write-enabled on `plan/` and `plan/strategy/<YYYY-MM-DD>-<slug>.md`, mandatory `./bin/multioperator validate --root .` + `./bin/check all` before committing and fast-forward pushing any `plan/` changes as a separate commit, and park for the operator on product code fixes or major scope/brief changes.
- Explicit requirement to scrutinize remaining phases for **plan efficiency and architectural leverage** (eliminating multi-phase rewrite churn via YAGNI-bound preparatory consolidation/parameterization, unlocking existing/upstream reuse, retiring duplicate implementations progressively, and promoting recurring drift checks into deterministic fitness functions — achieving the same goals and quality bar with less effort).
- Explicit requirement to evaluate ready-phase parallelism using shared-foundation-first ordering, semantic-vs-textual conflict and runtime-resource checks, and treating **isolated git worktrees + serial orchestrator merging onto the designated working branch** as a valid alternative to serialization.
- Explicit reminder to give every carried-forward watch item a target closing phase (expiration) and falsifying check, not to inherit any prior session's self-assessment, and not to write to a watcher's terminal output path.

## Step 4: Relay the strategist report

When the sub-worker completes, present its outcome to the operator in the [`plain`](../plain/SKILL.md) register:

- **Verdict:** `CONCUR`, `NON-CONCUR`, or `ADVISORY`, and the path to the durable report under `plan/strategy/`.
- **Key ground-truth findings** (with diff/churn evidence).
- **Plan-efficiency and architectural-leverage assessment** (rewrite churn, reuse/parameterization opportunities, progressive duplicate retirement, and fitness-function candidates).
- **Ready-phase parallelism and worktree-merge recommendation** (shared-foundation-first ordering, which ready phases can run concurrently in worktrees with serial merge order vs. which should run serially, and why).
- **Plan corrections applied** (and the separate commit SHA + push result, or `None`).
- **Time-bound watch list** (closed items and carried-forward open items with target closing phases).
- **Operator escalations** (any non-concurrence requiring product work, brief changes, or scope rulings).

## Canonical source

Edit `.claude/skills/strategist/SKILL.md`; `.agents/skills/strategist` is its directory symlink. See [`policies/cross-harness-parity.md`](../../../policies/cross-harness-parity.md).
