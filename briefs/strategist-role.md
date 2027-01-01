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
- **Cross-phase drift and compounding rework.** Each intra-phase run inspects its target phase, its direct dependencies, and the immediately preceding completed phase. No single-phase role owns the multi-phase trajectory: whether consecutive phases are repeatedly rewriting the same core file or interface because an underlying seam was never factored out, whether upcoming phases are re-implementing something an existing or upstream component already provides if parameterized once, whether an upcoming phase has grown too large for one coherent checkpoint, or whether a promise made in Phase 2 is actually closed in Phase 4.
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
2. **Inspect ground truth and churn signals.** Examine actual git diffs, file trees, proofs, gates, and recent commit history (`git log --stat`) directly. Never rubber-stamp a phase from its summary report alone; check for duplicated implementations, hidden fallbacks, weakened gates, orphaned specifications, deferred obligations that should have closed, and behavioral **hotspots** or **temporal coupling** (files repeatedly rewritten across consecutive phases or unexpectedly coupled across module boundaries).
3. **Render a concurrence verdict (post-phase or audit passes).** Classify the audited work as `CONCUR` (aligned with both the letter and spirit of project intent), `NON-CONCUR` (substantive architectural drift, missing closure, or workaround requiring corrective follow-up), or `ADVISORY` (on-demand roadmap, planning, or analysis pass).
4. **Scrutinize plan efficiency and architectural leverage.** Ask explicitly whether the remaining plan can achieve the **exact same goals and quality/verification bar with materially less total effort**:
   - **Stop multi-phase rewrite churn (preparatory refactoring):** Following Kent Beck's and Martin Fowler's preparatory-refactoring maxim (*"make the change easy, then make the easy change"*), check whether consecutive upcoming phases will repeatedly rewrite the same core module, ABI, schema, or proof spine. When two or more concrete upcoming phases — or measured git churn across recent phases — prove repeated rework, insert a bounded preparatory foundation or parameterization phase first (never speculative refactoring, and never weakening acceptance criteria).
   - **Unlock existing or upstream reuse:** Check whether upcoming phases plan to re-implement or re-prove capabilities that an existing canonical or upstream component already supplies if parameterized cleanly once.
   - **Retire parallel implementations progressively (Strangler Fig):** Whenever a new canonical implementation replaces an older or unproved path, schedule explicit progressive retirement of the superseded modules inside each phase rather than carrying duplicate surfaces to the end of the roadmap.
   - **Promote recurring rules to architectural fitness functions:** When a structural boundary violation, duplicate surface, or drift pattern recurs — or threatens upcoming phases — recommend encoding it as a deterministic automated check (linter rule, import boundary, catalog/parity check, or negative test) in an upcoming phase rather than relying on prose reminders.
   - **Right-size phases against context degradation:** Split oversized or high-coupling unstarted phases along cohesive, independently verifiable seams so each phase stays tractable for single-pass review and gate execution.
5. **Evaluate ready-phase parallelism, shared foundations, and worktree merging.** Inspect every currently dependency-ready (`ready`) phase in `plan/`. Determine whether ready phases can run in parallel or should be serialized:
   - Check static overlap (files, modules, schemas, shared registries, build configuration), **semantic coupling** (whether Phase B depends on contracts, types, or invariants Phase A has not yet settled — conflicts that text merges do not catch), and **runtime/state collisions** (shared local ports, databases, caches, or lockfiles).
   - Apply the **shared-foundation-first** rule: if multiple ready phases need to alter the same shared schema, core interface, or registry, sequence or extract the shared foundation first, then fan out the independent lanes.
   - Treat **isolated git worktrees with serial orchestrator merging onto the designated working branch** (merge lane 1 → rebase/verify lane 2 → full gate after each integration) as a first-class alternative to serialization whenever ready phases have compatible designs and cleanly mergeable diff surfaces. Keep concurrent active lanes bounded to sustainable review bandwidth (typically 2–4 lanes unless explicitly widened).
   - Recommend serialization (and update `depends_on` edges in `plan/` when appropriate) only when genuine semantic dependency or high-conflict shared-file mutation makes concurrent worktree execution wasteful or risky; otherwise explicitly clear the ready phases for parallel worktree execution and state the merge order, isolation notes, and integration watch points.
6. **Reconcile the plan and time-bound watch list.** Apply any bounded `plan/` corrections warranted by ground truth (inserting preparatory-leverage or corrective phases, splitting oversized phases into coherent checkpoints, tightening acceptance criteria on unstarted phases, or updating dependency edges). Every carried-forward cross-phase watch item or temporary exception must name its **target closing phase (expiration boundary)** and **falsifying check**, retiring items proved closed by ground truth so deferrals never become permanent architecture.
7. **Persist the report and deliver cleanly.** Write one append-only report under `plan/strategy/` and present a concise summary to the operator in plain language. When `plan/` or `plan/strategy/` changed, run validation and the bare full gate (`./bin/check all`), then commit and fast-forward push the explicit paths as a separate post-kickoff commit.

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
- **Reaches the same goals with materially less effort.** Routine hotspot, reuse, and preparatory-leverage scrutiny eliminates multi-phase rewrite churn, unlocks parameterization of existing components, and retires parallel implementations cleanly — without weakening a single acceptance criterion.
- **Turns recurring oversight into automated guardrails.** Promoting repeated structural findings into deterministic architectural fitness functions prevents drift mechanically instead of relying on prose reminders.
- **Keeps the roadmap truthful and right-sized.** Splitting oversized phases into independent checkpoints and giving every deferred obligation a concrete target closing phase prevents wasted multi-hour runs and permanent workarounds.
- **Unlocks safe concurrency.** Routine evaluation of ready phases — pairing shared-foundation-first ordering with isolated git worktrees and serial orchestrator merge queues — accelerates delivery without semantic conflicts or avoidable merge thrash.
- **Preserves oversight across every transition.** Moving between machines, harnesses, models, or operators no longer resets architectural memory; every strategic ruling, watch item, and concurrence audit stays versioned in `plan/strategy/`.
- **Lowers operator cognitive load.** The operator receives an independent, evidence-backed concurrence read, plan-efficiency audit, and clear go/no-go recommendations after every phase instead of manually auditing every diff and dependency edge alone.

## 7. Sources

- Kent Beck and Martin Fowler, *Preparatory Refactoring* ("make the change easy, then make the easy change") and evolutionary design principles (`martinfowler.com`; As of 2026-12-31, Retrieved 2026-12-31).
- Neal Ford, Rebecca Parsons, and Patrick Kua, *Building Evolutionary Architectures* — automated architectural fitness functions for guarding structural invariants across evolutionary change (As of 2026-12-31, Retrieved 2026-12-31).
- Adam Tornhill, *Your Code as a Crime Scene* and *Software Design X-Rays* — behavioral hotspot analysis (complexity × churn) and temporal-coupling analysis from git history paired with Strangler Fig incremental migration (`adamtornhill.com`; As of 2026-12-31, Retrieved 2026-12-31).
- Production agentic engineering reports (2025–2026) on multi-phase planner-executor separation, governance-before-generation with time-bound exceptions, git worktree isolation with shared-foundation-first decomposition, semantic-vs-textual conflict checking, and serial merge queues bounded by human review bandwidth (As of 2026-12-31, Retrieved 2026-12-31).
