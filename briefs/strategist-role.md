---
title: The Strategist Role — Inter-Phase Oversight and Plan Alignment
date: '2026-12-31'
status: implemented
scope: Defines the strategist role, its inter-phase oversight procedure, its repo-backed stateless continuity contract, its ready-phase parallelism and worktree-merge evaluation, and its operational benefits.
---

# The Strategist Role — Inter-Phase Oversight and Plan Alignment

## 1. The gap between phases

The four intra-phase roles (`phase-planner`, `plan-reviewer`, `phase-coder`, and `code-critic`) are deliberately scoped to one phase at a time. That narrow focus keeps planning, implementation, and review tractable, yet it leaves an inter-phase blind spot that recurs across multi-phase engineering work:

- **Letter versus spirit.** A phase can satisfy every literal acceptance criterion and pass every automated gate while quietly drifting from the project's architectural intent — for example, unpacking a temporary workaround into a parallel tree instead of consolidating into a single source of truth, deferring a proof boundary that downstream phases silently rely on, or duplicating abstractions instead of parameterizing the canonical implementation.
- **Cross-phase drift.** Each intra-phase run inspects its target phase, its direct dependencies, and the immediately preceding completed phase. No single-phase role owns the multi-phase trajectory: whether the remaining DAG still reflects ground truth, whether an upcoming phase has become too large for one coherent checkpoint, or whether a promise made in Phase 2 is actually closed in Phase 4.
- **Concurrency blindness at the phase boundary.** A dependency DAG can mark two or more phases `ready` simultaneously even when they mutate overlapping files, shared proofs, or coupled interfaces — or conversely, an over-cautious plan may serialize genuinely independent work that could run concurrently in isolated git worktrees and merge cleanly onto the designated working branch.
- **Session-memory fragility.** When the human operator holds strategic oversight in one long-lived chat thread, switching machines, harnesses, models, or effort levels discards that accumulated judgment. Relying on worker memory contradicts the methodology's core rule that durable project knowledge lives in the repository.

The **strategist** is the fifth first-class canonical role in the methodology, operating above and between phases to close all four gaps without weakening intra-phase accountability or human authority.

## 2. Role, custody, and authority boundaries

The strategist is an independent, repo-backed oversight worker that audits actual repository ground truth against the operator's briefs and architectural intent, assesses the remaining plan, and publishes a durable report.

- **Read-only on product code.** The strategist never edits deliverable source code, tests, or product configuration. Code changes belong to `kickoff` (or an explicit operator-authorized inter-phase route). Keeping the strategist out of product code preserves the clean separation between strategic diagnosis and implementation custody.
- **Write-enabled on `plan/` and strategy reports.** The strategist may record its append-only report under `plan/strategy/` and apply bounded, structurally valid corrections to unstarted plan definitions, dependency edges, phase splits, and ordering under `plan/`. Whenever it modifies `plan/`, it validates the ledger and catalogs, runs the repository's full gate (`./bin/check all`), and commits and fast-forward pushes those plan adjustments as a separate post-kickoff commit — never mutating an already-delivered phase commit and never blocking phase close.
- **Human-in-the-loop escalation.** Non-concurrence that requires product code fixes, major scope changes, brief rewrites, or contested architectural direction always parks for the operator with concrete evidence and recommended next steps. The strategist never silently expands product scope, alters completed phase history, or overrides human judgment.
- **Independent fresh worker.** Whether invoked automatically after `kickoff` completes or explicitly by the operator through the `strategist` skill, each pass runs in a fresh worker context bound to the strategist's configured model, effort, research budget, and generous execution clocks — never inheriting the implementer's self-assessment narrative as ground truth.

## 3. Process

### 3.1 When the strategist runs

1. **Default post-kickoff pass.** After `kickoff` completes delivery (after the phase's handoff gate, commit, push, and resource disposition), the orchestrator invokes the strategist automatically by default. Running *after* delivery rather than inside phase close ensures strategic review never blocks or invalidates a gate-proved phase commit and keeps strategic adjustments cleanly separated in git history. Projects may disable automatic invocation with a boolean toggle placed beside the strategist model pin in `kickoff.yaml` (`strategist.auto_after_kickoff: false`).
2. **On-demand operator invocation.** The operator may invoke the `strategist` skill directly at any time with an explicit prompt (for example, to audit a completed milestone, evaluate a proposed phase split, pressure-test the roadmap against a new directive, or analyze ready-phase concurrency). Bare invocation performs a full standard strategic review of recent work and the remaining plan.

### 3.2 Ground-truth audit procedure

Every strategist pass reconstructs state from repository artifacts rather than chat memory:

1. **Read strategic authorities.** Load `AGENTS.md`, active project briefs under `briefs/`, `plan/INDEX.md`, active phase definitions and lifecycle events under `plan/`, recent immutable log entries under `log/entries/`, and the latest prior report under `plan/strategy/` (if any) to pick up open cross-phase watch items.
2. **Inspect ground truth.** Examine actual git diffs, file trees, proofs, gates, and recent commits directly. Never rubber-stamp a phase from its summary report alone; check for duplicated implementations, hidden fallbacks, weakened gates, orphaned specifications, or deferred obligations that should have closed.
3. **Render a concurrence verdict (post-phase or audit passes).** Classify the audited work as `CONCUR` (aligned with both the letter and spirit of project intent), `NON-CONCUR` (substantive architectural drift, missing closure, or workaround requiring corrective follow-up), or `ADVISORY` (on-demand roadmap, planning, or analysis pass).
4. **Evaluate ready-phase parallelism and worktree merging.** Inspect every currently dependency-ready (`ready`) phase in `plan/`. Determine whether ready phases can run in parallel or should be serialized:
   - Check static overlap (files, modules, schemas, shared proofs, build configuration) and semantic coupling (whether Phase B's design depends on interfaces settled during Phase A).
   - Treat **isolated git worktrees with orchestrator merging onto the designated working branch** as a first-class alternative to serialization whenever two ready phases have compatible designs and bounded, cleanly mergeable diff surfaces.
   - Recommend serialization (and update `depends_on` edges in `plan/` when appropriate) only when genuine semantic dependency or high-conflict shared-file mutation makes concurrent worktree execution wasteful or risky; otherwise explicitly clear the ready phases for parallel worktree execution and state the merge order and integration notes.
5. **Reconcile the plan and watch list.** Apply any bounded `plan/` corrections warranted by ground truth (splitting oversized phases into coherent checkpoints, inserting corrective follow-up phases, tightening acceptance criteria on unstarted phases, or updating dependency edges). Carry forward unresolved cross-phase watch items and retire any watch item proved closed by ground truth.
6. **Persist the report and deliver cleanly.** Write one append-only report under `plan/strategy/` and present a concise summary to the operator in plain language. When `plan/` or `plan/strategy/` changed, run validation and the bare full gate (`./bin/check all`), then commit and fast-forward push the explicit paths as a separate post-kickoff commit.

## 4. Stateless, multi-operator continuity

A core principle of this methodology is that project state survives moving across machines, harnesses, models, and operators because durable knowledge lives in the repository rather than inside a single conversation.

- **One conflict-free append-only surface.** Each strategist run writes one new Markdown file under `plan/strategy/` (named with UTC date and unique slug, e.g., `plan/strategy/2026-12-31-<slug>.md`). Because runs never append to a single shared file, multiple operators and branches merge without conflict — matching the append-only design of `plan/events/` and `log/entries/`.
- **Self-contained handoff.** Each report carries the trigger, audited scope/commit, verdict, ground-truth evidence, plan adjustments made, ready-phase parallelism and worktree-merge assessment, and the current active watch list (explicitly noting which prior watch items were closed or carried forward). The next strategist worker — running on any machine, harness, or model — reads only the latest strategy report alongside `briefs/` and `plan/` to recover full strategic continuity.

## 5. Execution budgets and model routing

- **Generous runaway guards, no turn caps.** Strategic audits inspect whole diffs, cross-reference briefs and multi-phase plans, and may rewrite and validate multiple plan files. Per-invocation timeouts for the strategist are generous hang guards (`hard_timeout_seconds: 3600`, `idle_timeout_seconds: 1200` by default) designed solely to stop stuck processes, never to bound normal runtime. Consistent with the rest of the methodology, no invocation carries a turn limit.
- **Originating research permitted.** Like `phase-planner`, the strategist may originate research within its configured query budget (`research_budgets.strategist: 12` by default) to verify architectural tradeoffs, platform contracts, or external dependencies.
- **Single-source configuration.** The `strategist` section in `kickoff.yaml` owns `auto_after_kickoff`, `model`, and `effort` in one place, validated and edited by `bin/kickoff-config` without duplicating pins across dormant delegated harness tables. Default role routing uses OpenAI and Gemini models (`neon` at `high` effort for the strategist by default).

## 6. Benefits

- **Catches spirit-level drift early.** Stopping a shadow implementation, an orphaned proof, or a misaligned abstraction immediately after one phase prevents compounding debt across the next five phases.
- **Keeps the roadmap truthful and right-sized.** Splitting oversized phases into independent checkpoints and tightening downstream acceptance criteria before `kickoff` begins prevents wasted multi-hour runs.
- **Unlocks safe concurrency.** Routine evaluation of ready phases — explicitly weighing isolated git worktrees and orchestrator merges alongside serialization — accelerates delivery without causing avoidable merge thrash.
- **Preserves oversight across every transition.** Moving between machines, harnesses, models, or operators no longer resets architectural memory; every strategic ruling, watch item, and concurrence audit stays versioned in `plan/strategy/`.
- **Lowers operator cognitive load.** The operator receives an independent, evidence-backed concurrence read and clear go/no-go recommendations after every phase instead of manually auditing every diff and dependency edge alone.
