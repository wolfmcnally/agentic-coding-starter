# Policy: Strategist Inter-Phase Oversight

The `strategist` role provides independent inter-phase oversight, letter-versus-spirit concurrence auditing, ready-phase parallelism evaluation, and bounded plan correction across sessions, machines, harnesses, and models. Its design and rationale live in [`briefs/strategist-role.md`](../briefs/strategist-role.md).

## Canonical role and skill surfaces

- **Canonical role definition:** [`.claude/agents/strategist.md`](../.claude/agents/strategist.md), mirrored by `.codex/agents/strategist.toml` under [`cross-harness-parity.md`](cross-harness-parity.md).
- **Canonical skill:** [`.claude/skills/strategist/SKILL.md`](../.claude/skills/strategist/SKILL.md), mirrored by the directory symlink `.agents/skills/strategist`. Invoke as `/strategist [<prompt>]` in Claude Code or Antigravity, or `$strategist [<prompt>]` in Codex.
- **Durable report surface:** Append-only per-run strategy reports under `plan/strategy/<YYYY-MM-DD>-<slug>.md` (unique conflict-free filenames via `./bin/new-name`). Multiple operators and branches merge without conflict because no shared mutable file is appended to.

## Invocation contract

1. **Automatic initial-plan pass (`stamp` and cold `teach`/`learn` retrofit).** When `stamp` creates a project with concrete drafted product phases (from a seed brief or interview — skipping bare one-line draft-stub scaffolds whose `BRIEF.md` remains `status: draft` with a single placeholder phase), or when a cold `teach`/`learn` retrofit (`retrofit-rehearsal`) adopts the methodology and creates an initial product `plan/` over an existing codebase, the lifecycle finishes its own initial commit and gate first and then invokes a fresh `strategist` sub-worker (`trigger: initial-plan`) automatically whenever `strategist.auto_after_kickoff` in `kickoff.yaml` is `true` (the shipped default). Users do not manually invoke `/strategist` during setup or after a `stamp` or `teach`/`learn` retrofit. Routine maintenance `teach`/`learn` upgrades that do not create a new initial product `plan/` do not trigger this pass.
2. **Automatic post-kickoff pass.** After `kickoff` finishes delivery (handoff gate, commit, fast-forward push, and delivery resource disposition in `.claude/skills/kickoff/close.md`), the orchestrator invokes a fresh `strategist` sub-worker (`trigger: post-kickoff`) automatically whenever `strategist.auto_after_kickoff` in `kickoff.yaml` is `true`. Setting `strategist.auto_after_kickoff: false` disables both automatic lifecycle hooks (initial-plan and post-kickoff).
3. **Operator-invoked strategic query or steering.** Running `/strategist <prompt>` or `$strategist <prompt>` is primarily for querying or steering repository strategy directly (for example, evaluating a proposed phase split, pressure-testing the roadmap against a new directive, challenging an architectural direction, or checking ready-phase concurrency). It always launches a fresh independent `strategist` sub-worker regardless of `auto_after_kickoff`, passing `<prompt>` verbatim; bare invocation runs a standard strategic audit.
4. **Independent fresh context.** Every strategist pass runs in a fresh worker context bound to `strategist.model` and `strategist.effort` in `kickoff.yaml` (shipped default: `neon` at `high` effort). Never reuse the implementer's or orchestrator's session context as ground truth, and never silently downgrade the configured model or effort. Pass the explicit resolved model and effort selector to the sub-worker launcher whenever supported; use inherited session routing (`inherit`) only when `strategist.model` is explicitly set to `default`.

## Custody, write authority, and delivery

- **Read-only on product code.** The strategist must never modify deliverable source code, product tests, or product configuration. Product fixes belong to `kickoff` or an explicit operator-authorized inter-phase route.
- **Write-enabled on `plan/` and `plan/strategy/`.** The strategist may write its append-only strategy report under `plan/strategy/` and apply bounded, structurally valid corrections to unstarted phase definitions (`plan/phases/<id>.md`), lifecycle events (`plan/events/` via `./bin/multioperator`), and `plan/INDEX.md` discovery context. It never mutates completed phase history, earlier strategy reports, or immutable log entries.
- **Separate strategic commit.** Whenever the strategist creates a report or modifies `plan/`, it validates with `./bin/multioperator validate --root .` and `./bin/multioperator render --root .`, proves the tree with the bare `./bin/check all` handoff gate, stages only its explicit `plan/` paths, and commits (and fast-forward pushes when an unambiguous upstream is configured; fresh `stamp` repos have no remote yet and commit locally) as a separate post-bootstrap, post-retrofit, or post-kickoff commit under [`human-in-the-loop.md`](human-in-the-loop.md) and [`commit-staging.md`](commit-staging.md). Strategic review never blocks or amends the initial or phase commit.
- **Operator escalations.** Non-concurrence requiring product code fixes, brief rewrites, major scope shifts, or contested architectural direction must park for the operator with concrete evidence and recommended next steps.

## Mandatory plan-efficiency and architectural-leverage scrutiny

On every `initial-plan` or `post-kickoff` pass — and whenever reviewing a multi-phase plan — the strategist must scrutinize the remaining roadmap for ways to reach the **exact same goals and quality/verification bar with materially less total effort**:

- **Rewrite-churn and hotspot detection.** Measure recent diff churn (`git log --stat`) and temporal coupling across phases. Flag when consecutive upcoming phases will repeatedly rewrite the same core file, schema, ABI, interface, or proof spine because an underlying seam or foundation is missing.
- **Reuse and parameterization over re-implementation.** Check whether upcoming phases plan to re-implement or re-prove functionality that an existing canonical or upstream component already provides if parameterized cleanly once.
- **Progressive retirement of duplicate paths.** Whenever a new canonical implementation replaces an older or unproved path, schedule explicit retirement of superseded modules inside each phase rather than carrying parallel implementations through the rest of the plan.
- **YAGNI-bound preparatory leverage.** Insert an upfront preparatory consolidation or parameterization phase *only* when at least two concrete upcoming phases in `plan/` (or measured multi-phase rewrite churn) prove repeated rework that it eliminates — never speculative refactoring, and never weakening acceptance criteria.
- **Fitness-function promotion and time-bound watch items.** When a structural drift or boundary violation recurs or threatens upcoming phases, recommend encoding it as a deterministic automated check in an upcoming phase rather than relying on prose alone. Every open item or temporary exception in the active watch list must carry an explicit **target closing phase (expiration boundary)** and a **falsifying check**.

## Mandatory ready-phase parallelism and worktree evaluation

On every `initial-plan` or `post-kickoff` pass — and whenever two or more phases are dependency-ready (`ready`) — the strategist must explicitly evaluate whether those phases can run in parallel or must be serialized:

- Inspect touched files, shared interfaces, registries, proofs, build surfaces, **semantic dependencies** (contracts, types, or invariants Phase B depends on from Phase A that text merges cannot catch), and **runtime/state collisions** (local ports, databases, caches, lockfiles) across all `ready` phases.
- Apply **shared-foundation-first** ordering: if multiple ready phases need to alter the same shared schema, core interface, or registry, sequence or extract the shared foundation first, then fan out independent worktree lanes.
- Treat **isolated git worktrees with serial orchestrator merging onto the designated working branch** (merge lane 1 → rebase/verify lane 2 → full gate after each integration, per [`human-in-the-loop.md`](human-in-the-loop.md#working-branch-integration-before-phase-completion)) as a valid first-class alternative to serialization whenever designs are compatible and diff surfaces are cleanly mergeable. Keep active concurrent lanes bounded to sustainable review bandwidth (typically 2–4 lanes unless explicitly widened).
- Recommend serialization (and add `depends_on` edges in `plan/` when clearly warranted) only when genuine semantic coupling or high-conflict shared mutation makes concurrent worktree execution wasteful or risky; otherwise clear ready phases for parallel worktree execution with an explicit merge order, worktree isolation notes, and integration watch points.

## Budgets and research authority

- **Generous runaway clocks, no turn limits.** Per [`role-timeouts.md`](role-timeouts.md), `role_timeouts.roles.strategist` defaults to `hard_timeout_seconds: 3600` and `idle_timeout_seconds: 1200` (`first_event_timeout_seconds: 120`). These are hang guards only — never bounds on normal runtime — and no strategist invocation carries a turn limit.
- **Research authority.** Per [`research-authority.md`](research-authority.md), the strategist may originate external GET-only research within `research_budgets.strategist` (default `12`) without sending repository content externally.

## Propagation

`.claude/agents/strategist.md`, `.codex/agents/strategist.toml`, `.claude/skills/strategist/SKILL.md`, `.agents/skills/strategist`, `briefs/strategist-role.md`, `policies/strategist.md`, `plan/strategy/.gitkeep`, and the `strategist` section and validation in `kickoff.yaml` and `bin/kickoff-config` travel together as one atomic capability bundle through `stamp`, `teach`, and `learn`. Preserve recipient-local `strategist` pins, `auto_after_kickoff` choices, and existing `plan/strategy/` reports.
