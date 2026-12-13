# Plan discovery — Starter

This is a linked index and handwritten context for this repository's product plan. [Phase definitions](phases/) describe the work, dependencies and rational order; [lifecycle events](events/) are authoritative for state and ownership. Do not maintain status markers or a competing state table here. The [phase policy](../policies/phase-status.md) owns selection, custody and completion.

From the repository root, inspect current event heads:

```sh
./bin/multioperator status --root .
```

Generate disposable local views under `.collaboration-views/`:

```sh
./bin/multioperator render --root .
```

## Phase definitions

- [Adopt the template for your project](phases/starter-template-adoption.md) — `starter-template-adoption`.

Keep a relative link and title here for every actual definition when authorized work is added. If there are no definitions in a new/adopted project, say so and explain how to add authorized definitions through `multioperator add` and link them here; do not invent a phase to populate the index. Dependency rationale and critical-file navigation belong here, while definition metadata and events remain their own authorities.

## Reading protocol

1. Read this index for discovery and cross-cutting context.
2. Select work through the existing `multioperator select` procedure and verify actual custody before starting.
3. Read the selected `plan/phases/<id>.md`, its actual parent, declared dependencies and relevant preceding completed phase.
4. Read its brief references, required pinned documentation, root instructions and applicable policies. Do not infer dependencies from old numbers or load every phase indiscriminately.
5. Capture these authorities before phase work; a later link/context edit is not a status update and cannot silently change a captured authority.

## Methodology work is not phase work

This repository's product surface is `project/`. The linked phase is the template-adoption placeholder; a receiving project replaces its narrative with its actual outcome under the normal bootstrap procedure. A source template does not supply the recipient's accepted history.

Improving the methodology — instructions, policies, briefs, skills, role definitions, orchestration and their proofs — follows primary one-shot methodology routing with normal checks and qualified commit/push authority, not a product phase or independent role loop. See [review lanes](../policies/review-lanes.md). Product briefs and permanent phase definitions refine the work; [root invariants](../AGENTS.md) and applicable policies govern it. Context here is not a second copy of those authorities.

## Historical planning context

The following dated retirement record retains its original wording. Numeric phase references, renumbering and old `LOG.md` terminology describe the pre-migration layout, not current instructions or lifecycle state. The [collaboration manifest](../collaboration/manifest.json) maps the imported source identity; current definitions and events above remain authoritative.

Retirement record, 2026-09-05 (operator-directed): phases 2, 3 and 4 were removed. Drafted 2026-09-04 to implement the [Astra-era development workflow](../briefs/astra-era-development.md), all three carried methodology work — routing configuration, kickoff and root instructions, canonical role definitions, policies and their proofs — and none touched `project/`. They were phase-shaped because "methodology is this template's product" was mistaken for "methodology is phase work". The route was corrected in policy on 2026-09-05, one day after the phases were drafted, but the rows survived the correction and Phase 3 still held `🚧`; this record closes that gap. The three rows ended differently and the record should not flatten them. Phase 2 closed with an END block and its work is delivered. Phase 3's implementation is delivered and was closed under the direct-implementation route, not under the phase workflow its own PARK record was written for. Phase 4 never started; its qualification and evaluation batches are prepared, unrun and separately priced, and they are listed under "What remains explicitly pending" in the [Astra-era development workflow](../briefs/astra-era-development.md) brief, which is now their home. `LOG.md` is append-only and unedited — no completed work was reverted and no completed phase was merged. In notes dated before 2026-09-05, "Phase 2", "Phase 3" and "Phase 4" refer to those retired methodology rows, not to any product phase a reader will find in this table.

## Critical-Files Map

Kickoff navigation: [entry](../.claude/skills/kickoff/SKILL.md), [phase entry](../.claude/skills/kickoff/preflight.md), [dispatch](../.claude/skills/kickoff/dispatch.md), [primary work](../.claude/skills/kickoff/primary.md), [delegated planning](../.claude/skills/kickoff/planning.md), [delegated implementation](../.claude/skills/kickoff/implementation.md), [acceptance](../.claude/skills/kickoff/acceptance.md), [close](../.claude/skills/kickoff/close.md), [recovery](../.claude/skills/kickoff/recovery.md). Read each resource before its branch. Coherent phases need no children unless a consequential boundary justifies an authorized split.

Shipped files are linked. A file a future phase will create may also appear, as plain text annotated with its phase — e.g. `daemons/watch/` (Phase 6) — so the map is a forward-looking contract, not just an index of what exists.

| Concern                              | Location                                                  |
|--------------------------------------|-----------------------------------------------------------|
| Entry-point brief                    | [`../briefs/BRIEF.md`](../briefs/BRIEF.md)                |
| Methodology                          | [`../briefs/methodology.md`](../briefs/methodology.md)    |
| Incremental orchestration            | [`../briefs/incremental-orchestration.md`](../briefs/incremental-orchestration.md), [`../policies/orchestration-evidence.md`](../policies/orchestration-evidence.md) |
| Bootstrap a new project              | [`../briefs/agentic-bootstrap.md`](../briefs/agentic-bootstrap.md) |
| Top-level agent guidance             | [`../AGENTS.md`](../AGENTS.md)                            |
| Pinned third-party documentation     | [`../docs/README.md`](../docs/README.md), [`../policies/docs.md`](../policies/docs.md), [`../bin/check-catalogs`](../bin/check-catalogs) |
| Activity log                         | [`../log/README.md`](../log/README.md)                                  |
| Lessons and maintenance flywheel     | [`../briefs/harness-self-improvement.md`](../briefs/harness-self-improvement.md), [`../policies/lessons.md`](../policies/lessons.md), [`../bin/lessons`](../bin/lessons), [`../bin/check-catalogs`](../bin/check-catalogs), [`../.claude/skills/sweep/SKILL.md`](../.claude/skills/sweep/SKILL.md) |
| Toolchain contract                  | [`../bin/setup`](../bin/setup), [`../bin/test`](../bin/test), [`../bin/check`](../bin/check), [`../bin/check-receipt`](../bin/check-receipt), [`../bin/mutate`](../bin/mutate), [`../bin/python`](../bin/python), [`../policies/build-gates.md`](../policies/build-gates.md) |
| Proof-estate reset and governance   | [`../briefs/test-suite-value-governance.md`](../briefs/test-suite-value-governance.md), [`../policies/test-suite-governance.md`](../policies/test-suite-governance.md), [`../tests/proof-estate.yaml`](../tests/proof-estate.yaml), [`../bin/test-governance`](../bin/test-governance), [`../reports/test-governance/starter-reset-summary.json`](../reports/test-governance/starter-reset-summary.json) |
| Optional tracked hooks              | [`../.githooks/pre-push`](../.githooks/pre-push), [`../bin/install-hooks`](../bin/install-hooks) |
| Phase orchestrator                   | [`../.claude/skills/kickoff/SKILL.md`](../.claude/skills/kickoff/SKILL.md) |
| Candidate and evidence managers      | [`../bin/kickoff-tree-id`](../bin/kickoff-tree-id), [`../bin/kickoff-evidence`](../bin/kickoff-evidence) |
| New-project bootstrapper             | [`../.claude/skills/stamp/SKILL.md`](../.claude/skills/stamp/SKILL.md) |
| Methodology skill                    | [`../.claude/skills/methodology/SKILL.md`](../.claude/skills/methodology/SKILL.md) |
| `phase-planner` agent (canonical)    | [`../.claude/agents/phase-planner.md`](../.claude/agents/phase-planner.md) |
| `plan-reviewer` agent (canonical)    | [`../.claude/agents/plan-reviewer.md`](../.claude/agents/plan-reviewer.md) |
| `phase-coder` agent (canonical)      | [`../.claude/agents/phase-coder.md`](../.claude/agents/phase-coder.md) |
| `code-critic` agent (canonical)      | [`../.claude/agents/code-critic.md`](../.claude/agents/code-critic.md) |
| Codex mirrors                        | `../.codex/agents/*.toml`, `../.agents/skills/*` (directory symlinks) |
| Deliverable artifact (self-contained)| `../project/` (per [`../policies/project-isolation.md`](../policies/project-isolation.md)) |
| Example Python package               | `../project/example/`                                     |
| Example test suite                   | `../project/tests/`                                       |
| Project runtime + metadata            | [`../project/.python-version`](../project/.python-version), [`../project/pyproject.toml`](../project/pyproject.toml), [`../project/uv.lock`](../project/uv.lock) |
