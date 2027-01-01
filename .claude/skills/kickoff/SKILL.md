---
name: kickoff
description: >-
  Orchestrate a single phase of plan/ end-to-end: pick up the next phase,
  plan, review plan, implement, review code, build/test, append phase events and immutable log entries; route later test- or user-driven
  corrections by risk, size and the operator's phase/inter-phase ruling. Language- and surface-agnostic; the project's
  AGENTS.md and phase file declare which build gates to run.
  Invoke as /kickoff in Claude Code or $kickoff in Codex (selects the operator’s next phase); append "phase <id>" for explicit selection.
last-reviewed: 2026-12-13
---

# Kickoff: Single-Phase Session

## Authority routing

Methodology work, including teach/learn, never enters phase orchestration: the primary implements one-shot with commit/push authority and required checks, without delegated roles or independent review. See `policies/review-lanes.md`.

For product work, preflight freezes the authority mode. In primary mode this instance plans, implements and decides how to use independent advice. In delegated mode separate roles plan and implement under approval gates. Read only the matching Steps 3–6 below. Check optional `llm-usage` before any model-backed preflight or phase mutation.


Orchestrate one independently acceptable phase under `plan/`: plan → independent plan review → implementation → independent code critique → candidate gate → accepted evidence close → bookkeeping → handoff gate → delivery. This is the entry point; the adjacent resources carry the execution procedure. Read `AGENTS.md`, the phase and its named authorities. The invoking session owns orchestration, logs, telemetry and both close gates; the primary owns inline implementation in primary mode; the coder owns it in delegated mode. Do not proceed to another phase without authorization.

## Parse arguments

Before selecting work, apply [methodology routing](../../../policies/review-lanes.md#methodology-improvements-primary-one-shot-with-delivery-authority): all authorized methodology improvements run directly outside this skill, including teach/learn.

Raw arguments: `$ARGUMENTS`

- Empty: run `./bin/multioperator select --root . --owner <operator>` and verify the selected work and external custody.
- `phase <id>`: select the permanent slug explicitly with the same command plus `--phase <id>`. An active phase needs explicit resume and its current claim; do not infer custody from a marker or directory.
- `one-shot`: invocation-only request under [review-lanes.md](../../../policies/review-lanes.md); check eligibility before skipping planning. Never select it autonomously or declare it in frontmatter.
- Concrete feedback or a build/test failure after initial critique, or an approved preparation/qualification continuation: use the corresponding route in [recovery.md](recovery.md).
- Other text: match a canonical phase definition; unresolved ambiguity goes to the operator through recovery's input-park procedure.

Inspect the current branch, canonical phase events and relevant recent log directly. Report missing files, command failures and invalid ledgers explicitly; never default a failed status probe to a benign state.

## Required resources and order

**Read each directly linked resource before executing its stage or branch.** This applies to every initial, follow-up, escalation, recovery and resumed path. Discovery and links are not evidence that a resource was loaded. A missing or unreadable resource stops that branch; do not reconstruct it from memory.

| Execution condition | Direct resource | Load requirement |
|---|---|---|
| Initial or delegated work; phase/lane selection, startup, fresh capture | [preflight.md](preflight.md) | Read before preflight or phase entry; Steps 0a–2. |
| Any role invocation, retry, resume or native dispatch | [dispatch.md](dispatch.md) | Read before dispatch; use generated contracts and registrations. |
| Primary mode, inline work and independent advice | [primary.md](primary.md) | Read before any applicable Step 3–6. |
| Delegated planning or plan review, including escalation | [planning.md](planning.md) | Read before Steps 3–4. |
| Delegated implementation, critique or correction | [implementation.md](implementation.md) | Read before Steps 5–6. |
| Any executable acceptance or accepted evidence close | [acceptance.md](acceptance.md) | Read before Steps 7–8c. |
| Close preparation, status/ripple/lessons, reports, handoff or delivery | [close.md](close.md) | Read before preparing the END block or Steps 9–14. |
| Follow-up classification, failure, operator wait, park or resume | [recovery.md](recovery.md) | Read before entering any recovery or follow-up branch. |

After preflight, follow the frozen mode and review lane, then acceptance and close. Full initial review covers plan and code. Light skips plan review only. An eligible operator-invoked one-shot skips planning and plan review. Every initial implementation receives independent code critique. The evidence lane changes reporting requirements separately. Both gates always apply. Load recovery first for follow-ups. On resume or escalation verify custody, mode and required stages again and load the applicable resources before acting.

## Essential controls

- Prefer available supported cross-harness launch and communication capabilities under [role-model policy](../../../policies/role-models.md#optional-cross-harness-coordination). Missing optional capabilities retain the direct native/watched-CLI path; no new dependency, grant or delegation authority follows. Read dispatch's transport selection before launching.
- Resolve per-role venue/model/effort from `kickoff.yaml`; live preflight precedes phase mutation. Freeze runtime selection with the run. No silent substitution or permission changes. Retain configured timeouts, self-resume limits and recursion guard. [Role authority](../../../policies/role-models.md) governs admissible recovery.
- Keep coherent outcomes intact. Decompose only at an authorized consequential decision, independently accepted prerequisite, deployment/migration/human seam or demonstrated coherence limit. Surface count and missing child files are not boundaries. Planning settles consequential interfaces; ordinary implementation choices and approved deletions belong to the coder.
- Mark major work `🚧` before whole-file authority capture. Approved governing-prose preparation ends in a truthful park; a fresh run captures final authority before real remaining qualification work. Later authority changes require a new park/rebind. Never edit hashes or normalize unrelated ledgers.
- Use fresh opaque run directories and the pinned tools after initialization. Shared checkout work is sequential with one implementation writer. No worktrees by default. Each role attempt is immutable, generated and trace-bound; read each refusal before continuing.
- First reviews discover broadly and batch source-backed blockers. Optional advice is not an unresolved finding. Preserve stable finding IDs, evidence and causal revisions; rebase when authority, scope, risk or continuity changes. Use the advisory schema in primary mode. Exact verdict headers and blocking findings belong to delegated mode.
- In delegated mode preserve the 600-line ceiling, greater-than-one-third growth refusal, second-growth stop, stalled/oscillating review stops and ten-cycle backstop. Remove repetition before proposing a split; unsupported new premises go to the operator. See [four-canonical-agents.md](../../../policies/four-canonical-agents.md).
- Focused checks precede critique. An unavailable coder toolchain means `not-run`; the orchestrator runs the exact focused sequence. Approved preparation mismatches stay explicitly unresolved until fresh qualification; they never establish a green phase.
- After the applicable review and decision, run command zero. End the implementation sequence with the changed-path selection `./bin/test --changed-from '@{upstream}'` against unchanged bytes. Validate and finalize evidence; materialize accepted close before captured status changes. Validate and bind prospective child completion; parent completion requires separate acceptance.
- Complete status, ripple, lessons, END/report writes, then run the one **bare `./bin/check all`** on the handoff tree; its receipt qualifies the push. No tracked write follows success. Every gate remains independent; [orchestration-evidence.md](../../../policies/orchestration-evidence.md) governs identities and custody.
- Only gate-proved work is committed and fast-forward-pushed by the orchestrator, using explicit paths and live staged-diff verification. User restrictions persist for their named scope. Destructive git operations, ambiguous ownership/upstream, refused hooks, divergence and residual dirt retain their hard stops. Delivery never claims manual or subjective acceptance.
- Every terminal outcome is truthful and append-only, with a Lessons witness, preserved evidence and exact timing where measured. Every unrun User Demo stays parked for the operator. End with the actual outcome, never a promise to dispatch later.
- After delivery completes (Steps 13–14), invoke a fresh `strategist` sub-worker by default when `strategist.auto_after_kickoff` is `true` in `kickoff.yaml` (see [close.md](close.md) Step 15 and [strategist.md](../../../policies/strategist.md)); any bounded `plan/` updates land in a separate post-kickoff commit.

## Canonical source

Edit `.claude/skills/kickoff/`; `.agents/skills/kickoff` is its directory symlink. Resources retain the same root-relative link depth as this entry. Transfer the whole directory and inspect every branch, not only `SKILL.md`. Root/entry UTF-8 budgets and structural delivery are governed by [cross-harness-parity.md](../../../policies/cross-harness-parity.md#instruction-delivery). They do not prove live injection, adherence or model performance.
