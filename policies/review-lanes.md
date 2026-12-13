# Policy: Review Lanes and Proportional Follow-ups

Product work selects authority mode before review intensity. The primary mode and constrained delegated mode are governed by [four-canonical-agents.md](four-canonical-agents.md); venue selection is governed by [role-models.md](role-models.md). The initial lanes below describe which review stages run, not who owns acceptance. Both close gates remain required.

## Methodology improvements: primary one-shot, with delivery authority

Operator-ratified 2026-09-07. All authorized work on the methodology itself is implemented one-shot by the invoking primary. No delegated planner or coder, independent plan review, code critique, or phase-role loop is required or invoked. This applies across harnesses and capability tiers, in this template and derived repositories. It includes policies, briefs, skills, role definitions, configuration, workflow/evidence tooling, associated tests, and methodology knowledge transfer through `teach` and `learn`.

One-shot means one primary owns assessment, planning where useful, adaptation, implementation, self-inspection, corrections, tests, and delivery. It does not prohibit iteration after a failed test or require a single response. It is not the product lane named `one-shot`. Methodology work never creates product phase rows; ordinary product work cannot borrow this route by relabeling itself.

The primary has standing commit and fast-forward-push authority in each repository affected by authorized methodology work or transfer, after the checks the change could break pass and one full gate qualifies the push (`build-gates.md` § Targeted tests for local commits). No separate commit/push approval is required. Stage attributable paths only, inspect staged changes, verify delivery, and respect explicit operator restrictions. This grants no remote selection, destructive git operation, history rewrite, unrelated scope, or human acceptance. Existing staging, hook-refusal, divergence, and custody rules remain binding.

A direct methodology change the operator asked for in the current session needs one record, its close (operator-ratified 2026-11-10). The close states the authorized outcome in the operator's own words, the surfaces and the exclusions beside what was actually delivered, so the record still shows scope and result side by side; a departure from what was asked is named there. A separate scope record is written before implementation, through `bin/multioperator append --root . --writer <operator> --body <body.md> --at <observed-UTC>` as `METHODOLOGY SCOPE`, in three cases where the close alone could not show what was authorized: a `teach` or `learn` transfer, work that will span more than one session, and work the agent initiates under standing authority without a fresh request. A scope record, once written, is never rewritten to match the result. The primary self-checks the complete change against that record and applicable requirements. Before each local commit run the checks the change could break (`./bin/test --changed-from '@{upstream}'`, plus format, lint and any check the changed surface owns). After all tracked bookkeeping, run one bare `./bin/check all` on the exact tree about to be pushed; no tracked write follows its success.

**Retire what the old rule produced.** Ratifying a rule fixes what happens next, not what the previous rule already produced, and those leftovers still look authoritative. Before closing a change that adopts, corrects or retires a rule, search for the statements, tools and artifacts written under the old rule, by the concept as well as by the words that changed, and update, retire or keep each with a stated reason. Treat anything that still carries an active marker, such as a status arrow, an open ledger row, a pending queue entry or an accepted tool option, as a live instruction to do the old thing. Record the search and its dispositions in the close; a correction that leaves live artifacts of the old rule behind has not taken effect.

At close supply actual paths, scope departures, primary self-check, exact candidate, gates, remaining human criteria and explicit lessons to `bin/multioperator append-terminal` as described in [log discipline](log-discipline.md#follow-up-correction-format); the tool composes the terminal structure instead of an agent copying boilerplate. Record independent review as `not applicable — primary one-shot methodology work`. Do not fabricate role reports, reviewer approval, or an accepted kickoff run for this direct route. `teach` and `learn` retain recipient adaptation, privacy and tests, and cannot add independent review. A genuine new consequential decision still belongs to the operator.

**`teach` and `learn` keep one operator gate.** Each presents its concrete transfer plan and writes nothing to the recipient until the operator approves that plan, through plan mode where the harness offers it. Invoking the skill authorizes the assessment, not the transfer. The gate is the operator's own decision, asked once per plan; it is not independent review and no other model's assent stands in for it. (Restored by the operator 2026-10-06, after the 2026-09-07 routing change removed it.)

## Product lane interpretation

Primary mode plans and codes inline. A normal full lane obtains one advisory plan report and one advisory code report. A light or explicitly invoked product one-shot lane retains its documented stage omissions. Every stage that does run is advisory in primary mode, and the default two-pass limit applies across continuations; only the explicit single-use User exception in [orchestration-evidence.md](orchestration-evidence.md#single-use-owner-exception) can admit one extra code review. A changed candidate does not automatically require another advisory pass. In delegated mode the existing approval and convergence rules below apply. All remaining references to reviewer approval, required finding resolution, or coder delegation in the lane procedures refer to delegated mode only.

Finish every candidate edit before launching an advisory or independent pass, and keep the candidate frozen until it returns. While a reviewer runs, confine local work to reads and to artifacts outside the captured candidate — diagnostics, ignored comparison scripts, unrelated separately scoped work. Queue even a correct fix until the report arrives. Tests are candidate bytes too: adding a missing test during a dispatch moves the candidate exactly as a source edit does, and "it is only a test" is the form this mistake takes each time it recurs.

The evidence guard already refuses a dispatch whose candidate moved, and useful findings do not make that dispatch accepted evidence. The correct response to a refused dispatch is to keep the report as observations, adopt whatever it verified, and record the pass as failed — not to relabel it or to reset the allowance. In a donor project this cost three attempts across two phases and exhausted the configured allowance before any accepted review existed.

## The three initial lanes

| Lane | Pipeline | When |
|---|---|---|
| `full` (default) | planner → plan-reviewer → coder → code-critic | Any initial phase implementation that decides anything. When in doubt, this. |
| `light` | planner → coder → code-critic | Mechanical initial implementations only (eligibility below). Plan review (kickoff Step 4) is skipped. |
| `one-shot` | coder → code-critic | Invocation-only (§ The one-shot lane). Well-specified, isolated phases; the phase file is the binding contract and the human's invocation substitutes for plan review. Kickoff Steps 3–4 are skipped. |

There is no **initial phase implementation** lane with zero review. The code critic runs on the initial implementation in every lane, including `one-shot`. The planner runs in both planner-bearing lanes, because a file-level plan is cheap and the coder needs it; `light` removes only the initial plan-review stage. In `one-shot`, the phase file itself must already carry what a plan would have supplied — which is exactly what its eligibility bar tests. Later test- or user-driven corrections follow the proportional routing rule below and do not automatically repeat the coder → critic cycle.

## Declaration

The lane is declared in the phase file's YAML frontmatter:

```yaml
review_lane: light
```

Absent, or `review_lane: full`, means the full lane. The field is set by whoever drafts the phase file — the bootstrap sketch, the JIT sub-phase decomposition (kickoff Step 1a), or the human — and the human may change it any time before the phase starts.

**`one-shot` is invocation-only.** Frontmatter may declare `full` or `light`, never `one-shot`: the frontmatter drafter can be an agent, and skipping the planner is a decision only the human's own hand may make. The lane activates solely through the `one-shot` token on the `kickoff` invocation line, which takes precedence over the phase file's declared lane for that cycle. The orchestrator never selects it. A frontmatter `review_lane: one-shot` is invalid — the orchestrator refuses it and asks.

The orchestrator:

- **Reports the lane** in the opening report and records it in the END block, so the human always sees which intensity a phase ran at.
- **May upgrade** a declared `light` to `full` when the phase's actual deliverables look non-mechanical, and may refuse a `one-shot` invocation into the phase file's declared lane when eligibility fails — noting the upgrade or refusal and why. Safety is asymmetric: an unnecessary full lane costs minutes; a wrongly light lane can cost a defect.
- **Never downgrades** on its own — not `full` to `light`, and never into `one-shot` at all. Skipping review is a human-visible declaration, not an orchestrator optimization; a human's `one-shot` invocation is such a declaration, which is why honoring it is not a downgrade.

## Eligibility for `light`

A phase qualifies only when **both** lists hold.

The work is mechanical — every deliverable is one of:

- documentation-only changes (briefs, policies, READMEs, catalogs, comments);
- renames, path moves, and the call-site updates they force;
- catalog/index/cross-reference updates;
- cross-harness mirror or parity refreshes;
- applying an already-classified batch of AUTO ripples;
- dependency bumps that pass the existing gates unchanged;
- configuration plumbing that follows an established in-repo pattern.

And **none** of the following appear anywhere in the phase:

- new or changed public API surface;
- schema, data-format, or persisted-state changes;
- concurrency, locking, or ordering logic;
- security-sensitive surface (auth, credentials, input parsing, sandboxing);
- a new architectural decision, however small it looks;
- user-visible behavior changes beyond wording.

When a phase is borderline, it is not eligible. `light` is an optimization, never a requirement.

## The one-shot lane

The one-shot lane runs a well-specified, isolated phase directly from its phase file: coder → orchestrator vet → code-critic → the normal two-gate close. It exists for work whose decisions are already made — by the phase file, or by a human-approved plan the phase file embodies — where the four-role loop's remaining value is the independent code review, which the lane keeps. It is the in-`kickoff` sibling of the doctrine's goal-armed one-shot ([`../briefs/methodology.md`](../briefs/methodology.md) § Orchestration runtime doctrine): the doctrine form runs a standalone task outside the phase loop; this lane runs a phase inside it.

**Eligibility** — checked by the orchestrator at kickoff Step 1; a failed check refuses the lane (with a stated reason) and runs the phase file's declared lane instead. This bar is deliberately *not* the `light` mechanical list — a one-shot may create new surface; its bar is specification quality and isolation:

- **Binding-spec bar.** The phase file names its deliverables concretely, carries empirical acceptance criteria, and states its verification steps. A phase file that would leave the coder inventing scope is not a spec.
- **Isolation.** The write surface is bounded and does not rewire existing authority surfaces mid-flight. New, self-contained machinery qualifies; cross-cutting edits to live contracts do not.

**Evidence.** The initial role set is `role.code-review` in primary mode and `role.implement` + `role.code-review` in delegated mode (no planner attempt, no `orchestration.planning` stage — `bin/kickoff-evidence` derives both from the lane). Everything else is unchanged: candidate binding, finding ledger, implementation-gate records, and the post-bookkeeping handoff gate.

### One-shot escalation

Four triggers end a one-shot attempt: a fail-closed park, a write-set widening, a second gate failure, or the critic's `Escalate: full lane` verdict. Escalation cannot continue inside the same evidence run — a late planning stage would violate stage-order validation — so the orchestrator finalizes the one-shot run truthfully (paused, with its stages closed as they actually ended), re-inits a fresh full-lane evidence run, and carries the open findings forward in the revision packet. The planner then produces the plan as-built, plan review runs against it, and the phase finishes in the full lane. The END block records `one-shot → full (escalated: <reason>)`.

## The evidence lane — a parallel axis

`review_lane` chooses which roles run; **`evidence_lane`** chooses how much candidate-bound evidence ceremony binds them. The axes are orthogonal, declared side by side in the phase file's frontmatter:

```yaml
review_lane: full      # which roles run
evidence_lane: light   # how much ceremony binds them; absent or `full` = full
```

| Lane | Apparatus | When |
|---|---|---|
| `full` (default) | The complete candidate-bound apparatus: role registration, span joins, stage envelopes, per-record candidate binding, review convergence metrics, and the implementation gate ([`orchestration-evidence.md`](orchestration-evidence.md)); the handoff gate follows tracked close writes. | Any phase touching an authority surface, irreversible or external state, or a deploy seam. When in doubt, this. |
| `light` | Structural tests, the human gate, and the seal at close. The run directory, authority manifest, finding ledger, and gate ledger remain the durable record; role registration, span joins, and stage envelopes become *validated-if-present, never required* — the lane is recorded in the immutable run metadata and the END block, never silently. **The implementation seal is unchanged and mandatory:** `validate --level acceptance` still demands terminal findings and one successful final `./bin/test --changed-from '@{upstream}'` result for the current product, unchanged tree during execution and active manifest when present. The separate bare `./bin/check all` follows tracked bookkeeping. | Presentation-scale phases and self-contained new machinery. |

**Eligibility for `light` — fail-closed triggers.** A phase is ineligible when any deliverable touches:

- **authority surfaces** — `policies/`, schemas, agent definitions, skills, the evidence/gate tooling, `AGENTS.md`;
- **irreversible or external state** — deploys, cloud resources, data migrations, published URLs;
- **deploy seams** — anything a deploy pipeline consumes.

Borderline is ineligible, exactly as for review-lane `light`. Safety is asymmetric in the same direction: an unnecessary full apparatus costs minutes of ceremony; a wrongly light one can lose the evidence that would have caught a defect on a surface that mattered.

**Enforcement.** `bin/kickoff-evidence init` requires `--evidence-lane` and derives the run's requirements from both lanes; validation is lane-aware end to end. The orchestrator reads the declaration at kickoff Step 1, **may upgrade** `light` → `full` (never downgrades), refuses a `light` declaration whose deliverables hit a trigger, and reports the lane in the opening report and END block. **Plan review checks the declared lane against the plan's actual blast radius**: a `light` declaration over an authority, irreversible-state, or deploy surface is a blocking finding.

Motivating incident (cited per the doctrine's growth rule): in a donor project, a presentation-scale phase ran the complete apparatus and closed at twelve parks, roughly ten operator relays, and about forty-four hours — with much of that cost in ceremony the phase's blast radius never needed. The lane exists so the apparatus concentrates where authority, irreversibility, or deploy make it load-bearing.

## The critic guards the lane

In primary mode the critic reports evidence of a lane mismatch as advice. The primary checks the actual work against the lane criteria and applies the escalation rules when the scope no longer qualifies. In delegated mode the critic issues the verdict below.

In the light and one-shot lanes, the code critic receives the lane declaration along with its usual inputs, and gains one additional duty: **judge lane fit** — did the diff actually stay within the lane's scope (the mechanical list for `light`; the phase file's bounded write surface for `one-shot`)?

If it did not, the critic's verdict is `REVISE` and the first Required Change is:

```
Escalate: full lane — <one-line reason>
```

On escalation from `light`, the orchestrator runs the skipped plan review retroactively against the plan as-built (same venue rules as kickoff Step 4), routes its outcome through the normal revision loops, and the phase finishes in the full lane. The END block records `light → full (escalated: <reason>)`. Escalation from `one-shot` follows § One-shot escalation (there is no plan artifact to review retroactively — the planner runs late, in a fresh evidence run).

## Continue an approved plan after preparation

An expressly approved preparation/qualification sequence may continue in a fresh evidence run through the existing `full-cycle` follow-up route without repeating planning. This is a continuation of an independently approved plan, not an initial lane downgrade or a correction that pretends initial code critique already happened. Use it only when the exact approved plan and independent approval survive, the preparation stays within that plan, and the remaining implementation and qualification work is concrete and unchanged in consequential scope, design, interfaces, risk and proof obligations.

Close the preparation run truthfully parked, preserve its artifacts and candidate lineage, then capture the current authorities in a fresh run. Carry the approved plan and its hash, independent approval, complete authority diff, completed and remaining work, focused results and all unresolved findings into the continuation brief. Expected governing-prose changes must implement the approved contract; missing approval, lost continuity or a consequential change requires planning and independent plan review. Never rewrite an old authority hash or manufacture a planning attempt in the fresh run.

The coder completes the real remaining work. The first code-critic pass still reviews the complete resulting diff from HEAD, including prepared work and governing prose, against the preserved approved plan and current authorities; it also verifies that the continuation met this rule. A failed continuation claim returns to planning and review in a fresh run. Neither prepared work nor carried approval supplies implementation acceptance: all required focused checks, candidate-bound final review, the complete implementation-candidate sequence and the post-bookkeeping bare full gate remain mandatory. [Kickoff recovery](../.claude/skills/kickoff/recovery.md#planned-continuation) owns the execution procedure.

## Follow-up revisions are proportional

Operator-ratified 2026-10-25. A correction prompted by a build/test/acceptance failure or concrete user feedback is routed by its risk, size and the operator's ruling before implementation. Formal planning and reviews belong to phase work; they are not an automatic requirement for an inter-phase change.

Recommend an **inserted phase** when either dimension is high:

- **High risk:** the correction touches a public API, schema or persisted state, concurrency or ordering, security-sensitive behavior, an architectural boundary, or ambiguous product behavior; weak or missing test coverage also makes the correction high risk.
- **Large or cross-cutting:** the correction spans multiple subsystems or user-visible surfaces, forces a broad call-site update, or produces a diff too large to inspect confidently as one focused change.

The inserted phase should normally be an additional **sub-phase of the current phase**. A new major top-level phase is rare and requires a separately coherent major outcome. Present the bounded goal, likely write set, risk/size reason and falsifying checks with the recommendation. Do not insert the phase or start formal reviews before the operator chooses the route.

**Honor the operator's ruling.** If they choose a phase/sub-phase, create it through the ordinary phase-ledger procedure and perform its formal planning and reviews under the configured authority mode. If they choose **inter-phase implementation without formal review**, implement within that approved scope without a planner/reviewer/critic ceremony, even when risk or size motivated the phase recommendation. Record the recommendation and attributable ruling; do not ask for the same decision again or silently force a review loop. A small, low-risk correction may use already-authorized direct implementation without proposing a phase merely as ceremony. Implementation may be inline or delegated only within existing authority; the route grants no new worker or permissions.

The ruling changes review routing, not safety or proof. Every route preserves scope, validation/tests, candidate integrity, applicable build gates, permissions and original evidence/history. Re-run the failing check first, then focused and touched-surface checks; changed candidates invalidate earlier gate evidence. The changed-path selection and final bare full gate remain required for delivery under the repository's toolchain contract. Inter-phase work uses ordinary repository checks and truthful correction bookkeeping, not fabricated phase runs, reviews or acceptance records. Preserve prior reports, refusals and phase-wide pass accounting; choosing this route never refunds a consumed review or grants an extra invocation.

If a direct correction fails, recurs, grows, reveals a design question or lacks convincing validation, diagnose and renew the inserted-phase recommendation with the new evidence. Do not automatically turn that recommendation into mandatory formal review or override a still-applicable inter-phase ruling. A consequential scope change or genuinely missing safety/permission decision remains a concrete blocker to resolve with the operator. For work that stays in a phase, risk tags, truthful delta assessment, candidate-bound evidence and the phase's configured review requirements continue to apply.

**Evidence-run routes.** `kickoff-evidence init --follow-up-route` names the role attempts a phase's evidence run must record. `initial` is a phase's first implementation; an inserted phase or sub-phase uses it like any other phase. `full-cycle` continues an approved plan in a fresh run without repeating planning, and requires a code review and, in delegated mode, an implementation attempt. `direct-fix` requires no role attempt, and `coder-only` requires only a delegated implementation attempt. Use those two only when the operator has ruled that a correction made while its phase is still open proceeds without formal review: the run still binds the candidate, gates and acceptance. An inter-phase correction uses no evidence run at all.

Report the chosen route, recommendation and ruling where applicable, risk/size reason, changed files, actual validation and remaining limits. Preserve completed phase status and historical START/END records; an inserted phase gets its own record, while an inter-phase correction gets an append-only correction record.

## Scope and risk determine the lane

Lane eligibility and follow-up classification use the work’s actual decisions, boundaries and affected behavior. They do not follow model reputation or a count of first-cycle approvals. A coherent phase may span multiple surfaces while still requiring full independent review; smaller phases do not waive either gate. Outcome-based phase sizing is described in [methodology](../briefs/methodology.md) §6.

## Containment-claim review checklist

Whenever the work under review asserts an **isolation, containment, or firewall property** — a sweep can't reach X, a lane is self-contained, a surface is withheld — the critic reads the claim against this five-entry catalogue and, for each claim, asks which entry it is most likely to be. Every entry was observed surviving at least one real review in the donor project before being caught; several arrived through locally-correct work. (Graduated there from a three-occurrence lesson, owner-ratified 2026-08-17.)

1. **A fix aimed at availability silently spends isolation.** The fix's success criterion (it runs) and the property's (it contains) are different criteria — check both are being watched.
2. **It holds at the level it was checked.** The assertion tests the mechanism the author was thinking about, not the path the runtime takes (an env var asserted absent while a symlink reaches the same store). The repo's own policy prose is a review input here.
3. **It holds at the scale it was checked.** Controls that pass only at fixture size; wall time is a first-class gate result — a pass count over unbounded runtime is a verification that can only say "good."
4. **It holds at the top level and fails one level down.** State containment transitively (*no path reachable from the lane resolves outside it*) — that phrasing admits a test; "the directory is lane-owned" does not.
5. **A reordering turns a real control vacuous.** A control that names a guard must match *that guard's refusal*, not any refusal — `pytest.raises(SomeError)` without a message predicate is a control waiting to be reassigned by a correct refactor.

## Relationship to other policies

- [`four-canonical-agents.md`](four-canonical-agents.md) — the roles, tool stances, verdict headers, and cycle caps are unchanged. `light` skips one initial *invocation* of `plan-reviewer`; `one-shot` skips the initial invocations of `phase-planner` and `plan-reviewer`; formal reviews apply to phase work; an operator-selected inter-phase correction invokes none, without changing the canonical roles.
- [`role-models.md`](role-models.md) — lane and venue are orthogonal. In the light and one-shot lanes, the initial code critique (the only initial review that runs) still executes in the resolved venue with a separate review context. Cross-vendor selection is explicit; its incremental value is not presumed from the lane. The one-shot implementer resolves through the `coder` pin; there is no separate config role.
- [`phase-status.md`](phase-status.md) — `review_lane` and `evidence_lane` are phase properties, not statuses. They live in per-phase frontmatter; status and current owner fold only from `plan/events/`. `plan/INDEX.md` remains discovery context.
- [`human-in-the-loop.md`](human-in-the-loop.md) — the human may request a concrete correction after a phase closes without reopening its historical status; new scope requires the operator's explicit route/scope ruling, with an inserted sub-phase normally recommended.
