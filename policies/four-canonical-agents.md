# Policy: The Four Canonical Agents

## Authority before roles

Operator-ratified 2026-09-07. Product development normally uses a configured eligible SOTA primary instance for orchestration, planning and implementation. Independent reviewer and critic instances advise; the primary owns dispositions and acceptance. Constrained primary models use the delegated workflow described below. Capability is explicit configuration, not a model's self-assessment. Provider diversity and review authority are separate choices.

In primary mode each required review stage gets one comprehensive independent pass. A second pass requires a concrete cause recorded by the primary before launch and is the default maximum across continuations, resumes and provider switches. Only an explicit User instruction for the exact additional code review can use the single-use owner-exception procedure in [orchestration-evidence.md](orchestration-evidence.md#single-use-owner-exception); no agent may infer or expand it. Severity describes consequence: critical, high, medium, low, informational. Advisory reports have no APPROVED/REVISE verdict, blocking severity, mandatory correction or reviewer-controlled state. Report source evidence, affected locations, consequence and a suggestion. Only the primary chooses changes or another pass; reviewer dissatisfaction grants no authority.

The primary separately records adopt, decline or defer decisions. Material advice needs a concise rationale; adopted work needs verification. Minor advice can be grouped or left as optional observations. A real unmet requirement remains unmet regardless of its label, and consequential scope/authorization decisions remain with the operator. Passing gates and truthful primary acceptance are required; adviser agreement is not. At least one usable independent report is needed at each required stage; if two attempts yield none, park for the operator. A failed invocation consumes a pass once launch begins; deterministic parsing of existing output does not.

Keep the first review context independent of the primary's self-assessment. A second pass may reuse that adviser's context with its prior observations and the actual delta. Preserve the reviewed candidate separately from the final primary-accepted candidate; do not claim the adviser saw subsequent corrections. The primary assesses and tests those corrections without a mandatory additional review.

All methodology work, including `teach` and `learn`, instead uses the primary's one-shot route with commit/push authority and no delegated roles or independent review, per [review-lanes.md](review-lanes.md). This exception applies even under constrained models.

## Scope and simplicity duties

Planners and coders MUST avoid scope creep and violations of DRY (don't repeat yourself), YAGNI (you aren't gonna need it) and KISS (keep it simple). This binds inline primary planning/implementation as well as delegated roles. Keep the authorized outcome fixed, reuse existing solutions, and omit speculative behaviors and unjustified complexity; apply [simplicity and consolidation](simplicity-and-consolidation.md) to the concrete choices. Plan reviewers and code critics MUST sweep the whole authorized plan or code change for these violations and flag concrete scope creep, duplicated solutions, speculative behaviors and unjustified complexity. Each finding must identify the affected location and the simpler in-scope alternative that preserves requirements and invariants. Use the existing finding/report contract: advisory in primary mode and approval-gated in delegated mode. This duty creates no new approval mechanism, review pass or authority to expand scope.

## Delegated product workflow

The approval verdicts, role delegation, stable blocking-finding ledger and convergence limits in the remainder of this policy govern delegated product work. They do not reinstate veto authority in primary mode or require reviews for methodology work.

The methodology's orchestrator (`kickoff`) delegates one phase of work to four specialist agents. All authorized methodology work instead uses [primary one-shot implementation](review-lanes.md#methodology-improvements-primary-one-shot-with-delivery-authority). Their names are load-bearing: `kickoff` invokes them by name. A typo silently breaks the orchestration.

## The four intra-phase roles (and the fifth canonical role)

The four intra-phase roles below operate inside a single phase's `kickoff` cycle. A fifth canonical role, **`strategist`** (`.claude/agents/strategist.md`, mirrored by `.codex/agents/strategist.toml`), operates *between* phases — invoked automatically after `kickoff` finishes delivery by default (toggleable via `strategist.auto_after_kickoff` in `kickoff.yaml`) and on demand via `/strategist [<prompt>]` or `$strategist [<prompt>]`. See [`strategist.md`](strategist.md) for its custody boundaries, ready-phase parallelism and worktree-merge assessment, and durable report contract under `plan/strategy/`.

| Role            | Canonical file                                        | Tools allowed                                     | Writes code |
| --------------- | ----------------------------------------------------- | ------------------------------------------------- | ----------- |
| `phase-planner` | `.claude/agents/phase-planner.md`                     | Read, Grep, Glob, WebSearch, WebFetch             | No          |
| `plan-reviewer` | `.claude/agents/plan-reviewer.md`                     | Read, Grep, Glob, WebSearch, WebFetch, AskUserQuestion | No      |
| `phase-coder`   | `.claude/agents/phase-coder.md`                       | Read, Write, Edit, Grep, Glob, Bash, WebFetch     | Yes         |
| `code-critic`   | `.claude/agents/code-critic.md`                       | Read, Grep, Glob, WebFetch                        | No          |

The Codex mirrors live at `.codex/agents/<role>.toml`. See [`cross-harness-parity.md`](cross-harness-parity.md) for the parity contract.

## Execution venue

The roles, names, tool stances, and verdict headers above are fixed. The **execution venue** — which model and implied harness runs a role — is not, and is governed by [`role-models.md`](role-models.md): `kickoff.yaml`'s harness-aware `role_models` section (edited directly or via `roles`) resolves any role to separate model and optional effort fields, scoped by which harness orchestrates. A role resolving to a CLI runs there while reading the same canonical role file and honoring the same contract; only where it executes changes. The shipped pins use same-harness roles on each provider's lead coding model, with quality, balanced, economy and explicit cross-vendor options defined by that policy. Independent review contexts remain required whichever model is selected.

Launch/communication transport is separate from the resolved execution venue. Prefer supported optional cross-harness coordination under [role-model policy](role-models.md#optional-cross-harness-coordination); the direct native/watched-CLI paths remain supported when unavailable. This preference changes no role, authority, model, independent-context, access, budget or evidence requirement and creates no extra coordinator role.

Each invocation or revision round is also bounded by the role-specific first-event, idle-progress, and hard-deadline values in [`role-timeouts.md`](role-timeouts.md). Those guards limit one run; the convergence rules below limit the number of runs.

Research is a second role-bound axis governed by [`research-authority.md`](research-authority.md). Planner and reviewer may originate search and retrieval; coder and critic may retrieve approved authorities but may not originate discovery. Installed MCP servers and plugins are available by default unless a project or phase explicitly narrows them.

So do **not** assume any role runs as an in-harness subagent on the session model when reasoning about orchestration — check the resolved venue. The one invariant: **orchestration and build gates always run on the invoking session's model** and are never pinnable.

Every lane closes with two orchestrator-owned gates. The **implementation-candidate gate** follows code-critic approval and binds the unchanged reviewed implementation. The bare **handoff gate** follows every tracked status, ripple, lesson, END, and report write; no tracked write follows it. Delivery — the ordinary commit and non-force push of gate-proved work ([`human-in-the-loop.md`](human-in-the-loop.md)) — is likewise orchestrator-only: it happens after the handoff gate, and no delegated role ever commits or pushes.

## Execution cadence: review lanes

Whether *both* reviewer roles run on a phase's initial implementation is governed by [`review-lanes.md`](review-lanes.md). The default `full` lane runs all four roles; a `light` lane (mechanical phases only, declared in the phase file's frontmatter) skips the initial `plan-reviewer` invocation and gives `code-critic` one additional duty — judging whether the work actually stayed mechanical, with an `Escalate: full lane — <reason>` Required Change when it did not. The code critic runs on every initial implementation. Later corrections follow the operator-routed distinction in [`review-lanes.md`](review-lanes.md): recommend an inserted sub-phase for high-risk or large/cross-cutting work; honor a ruling to implement inter-phase without formal review. Formal reviews belong to phase work, and the canonical roles do not create a review obligation outside it.

## What each role does

- **`phase-planner`** — Reads the phase file, the briefs it references, the policies, and the existing repo, and produces a concrete file-level implementation plan. Does not write code. Output: a markdown plan with named files, consequential interfaces and cited definitions, an Implementation Order, a Build Gate Sequence, Open Questions, and Process Observations.

- **`plan-reviewer`** — Reads the same authorities plus the planner's output and may independently research uncertain or volatile claims. Issues a single verdict (`APPROVED` or `REVISE`) at the top of its response and records Process Observations separately from phase findings. May call `AskUserQuestion` to escalate decisions only the human can make.

- **`phase-coder`** — Reads the approved plan and implements it. May retrieve resources the plan or briefs identify, but does not originate research. Runs focused iteration and revision-close checks; the orchestrator owns both close gates. Reports files created/modified, the build-status block, Process Observations, and — on revision rounds — root-cause Failure Analysis in both its human report and Change Evidence.

- **`code-critic`** — Reads the approved plan, the briefs and policies it cites, and the code diff. May retrieve those authorities and their same-host structural neighbors, but does not originate research. Issues a single verdict (`APPROVED` or `REVISE`) and records Process Observations separately from code findings. Does not rewrite the implementation; only reviews it.

## Planning and review boundaries

Plans settle intended behavior, exclusions, invariants, consequential interfaces, prerequisites, acceptance and human stops. Every cited identifier is read at its definition; proposed consequential interfaces are named. Ordinary private helpers and local implementation choices belong to the coder, who may execute explicitly approved deletions but may not alter consequential scope or acceptance. Pseudocode and exhaustive internal naming are not prerequisites to approval.

Initial review discovers broadly across the authorized outcome before classifying observations. Batch real required changes separately from optional advice. Each required finding names its violated requirement, concrete consequence, source evidence and testable resolution. Inspect search matches in context: examples, quotations and negative fixtures can contain a forbidden pattern without violating the rule, and a proxy can invert the meaning. Optional suggestions stay outside the unresolved finding ledger; approval carries no unresolved required finding. Revision findings retain their original identity, authority, evidence and required outcome as specified below; new objections get new ids.

Independent review, the declared lane, empirical acceptance and both close gates remain mandatory regardless of model selection. Byte counts, link checks and first-cycle approval are evidence for their named structural or review properties, never proof of model capability or instruction adherence.

## A role never writes its own output file

The orchestrator gives an external venue a file to receive that role's last message, and it is the same path the role is told its report goes to. The venue writes that file when the turn ends. A role that writes its report there during the turn has it overwritten by the terminal summary — typically a few lines linking to the file the summary just destroyed.

So the report is the role's terminal message, not a file the role writes. Role prompts state this explicitly, because nothing about the path itself reveals that the harness owns it, and a role that helpfully saves its work to the location it was given destroys that work.

Three sightings in a donor project across two weeks, each losing a complete handoff report, one of them 10.7 KB. All three were noticed only because the orchestrator had read the report minutes before it vanished; read after turn completion instead, the loss is silent and the change evidence is unrecoverable. Recovery cost a resume dispatch to a distinct output path and worked only because the provider session was still resumable.

Whether the watcher should additionally *refuse* such a write, rather than relying on the instruction, is an open operator decision recorded in the human-only action queue. Until it is settled, the instruction is the whole control, which is why it is stated in every role definition rather than only here.

## Verdict headers

Both reviewers (`plan-reviewer` and `code-critic`) end with a verdict block whose first line is exactly one of:

```markdown
## Verdict: APPROVED
```

or

```markdown
## Verdict: REVISE
```

Followed in the `REVISE` case by a `### Required Changes` section listing specific, actionable changes.

`kickoff` parses the verdict by matching the first occurrence of one of those two strings. Any deviation — different casing, a missing colon, a wrapped section — breaks orchestration.

## Revision loops

The first review batches every blocking finding. Plan-review findings receive stable `PLAN-FNNN` ids; code-review findings receive `CODE-FNNN` ids. Their states and candidate identities live in the finding ledger governed by [`orchestration-evidence.md`](orchestration-evidence.md).

`kickoff` keeps iterating a review or fix loop only while it is **converging on approval**, and escalates to the human the moment it stalls or diverges. After each cycle the orchestrator evaluates exact finding transitions rather than reconstructing continuity from prose:

- **Converging — continue.** At least one blocking finding advances from `open` toward `closed`, open severity or uncertainty falls, and no closed finding reopens at equal or greater severity.
- **Stalled or diverging — escalate.** A finding returns to `open`, a fix creates an equal-or-higher-severity regression, the loop oscillates, a finding rests on unresolved product/architecture authority, or two consecutive rounds reduce neither open severity nor uncertainty. Surface the ledger history and sticking point to the human.

**A finding that reopens at a new site names a class.** When one finding reopens a second time at a different site with the same failure sentence, stop routing "fix this site". Restate the finding as an invariant over the touched surface, apply it at every site, and return an audit marking each site converted or sound, with the reason. Change the instruction this way before spending another cycle and before escalating as stalled: each earlier fix was correct, and the loop was converging on members of a class the reviewer could name only one at a time. The rule is not confined to a review loop. A repair to a contract found unsatisfiable for one kind of case is not finished until one such case has been taken through the whole contract, because the report that prompted the repair names the clauses it met, not the clauses that share the assumption. *(Graduated from `rugged-gharial`, 5 occurrences across two projects — `lessons-archived/rugged-gharial.md`: in one, a single finding about unreadable directories reopened at four traversals and an audit then found eleven; in the other, a codified fix to a reset contract repaired the two constants the first report quoted and left two further refusals for the next new repository to meet.)*

After the first full pass, a revision reviewer receives the prior ledger, the candidate-bound revision packet, mapped verification, and the new candidate id. It resolves prior findings first and then checks the causal change surface. New findings are classified `introduced-by-revision`, `newly-exposed-by-resolution`, or `missed-in-full-pass`. A prior finding that remains actionable keeps the evidence it was opened with; a reviewer that sees a further defect once the stated one is repaired opens a new id under one of those three classifications rather than re-aiming the old one, and `bin/kickoff-evidence` refuses the substitution. (Observed across three projects in one month: a stable id carrying a different objection in each of four rounds, every round classified `initial`, so the ledger showed one persistent finding where there were four consecutive misses.) A finding that rests on a decision only the operator can make — a product, architecture, authorization, or custody call — enters the ledger as `blocked-owner` and routes to the operator; sending it back to the planner as `REVISE` loops until someone notices.

### Failure-backed scope and the outward-spiral stop

A defensive requirement, refusal, guard, compatibility behavior, or mandatory proof is in scope only when at least one authority names its basis: an observed failure with preserved incident evidence, an explicit operator decision, or a contract of a platform and operating mode the project actually targets. A reviewer's statement that something *could* happen is a proposal, not a blocking requirement. Put it in Open Questions or `blocked-owner`; do not make the planner or coder satisfy it merely to make review pass.

On every revision pass, the reviewer or critic makes a qualitative judgment before opening a new finding:

1. What documented failure or requirement justifies this change?
2. Is it inside the authorized actors, platforms, concurrency model, and deployment mode?
3. Does it move the fixed target closer, or move the target outward?

If the answer depends on expanding an unsupported premise, stop the loop and route that premise to the operator as `blocked-owner` before another implementation pass. Finding counts and path counts are evidence about the loop; they never substitute for judgment. After any divergence, a request to extend the loop states the disputed premise in ordinary language; finding ids or counts alone are insufficient.

This rule does not forbid a reviewer from discovering a real defect in the authorized target. It separates deeper discovery inside the target from an outward spiral that invents a larger target. (Observed in a derived project: a local, single-writer preview repair for three paths widened across successive reviews into Windows compatibility and arbitrary concurrent-filesystem mutation defenses, although the supported environments were single-writer macOS development and static read-only Linux deployment. Defensive machinery and blocking finding classes grew until the operator removed the unsupported premises.)

The code loop adds four rules of the same kind, each from the month's code-review record:

- **The threat model is an authority, not a reviewer's imagination.** A critic may require the code to withstand only the actors, failures, and capabilities a phase file, brief, or policy names. A defense against anything else — the repository's own code forging its evidence, a same-user process ignoring the protocol lock — is an owner question recorded as `blocked-owner`, never `blocking`. (Five blocking findings of this shape survived attempts up to nine in one derived project before the owner amended the threat model and all five were superseded.)
- **A non-finding is not a finding.** "None required", "optional", and "outside this phase" belong in Process Observations or a follow-up note; the batch carries only findings with a required change.
- **The coder may refuse with evidence.** A finding the coder can refute returns as `rejected-with-evidence` with the refuting observation; the critic accepts it or reopens with counter-evidence. In 328 findings over a month the transition was used zero times while coders implemented non-requirements to make findings go away.
- **No unverified handoff.** The coder's Change Evidence states whether the plan's focused sequence ran (`gate_status`); when it did not, the orchestrator runs it natively before the critic is dispatched. Code whose focused gate never ran anywhere is not reviewed. Authority/scope drift, a new risk class, public API or persisted-state changes, security, concurrency, irreversible-state boundaries, broad change dispersion, an invalidated acceptance claim, or lost trustworthy continuity rebases to a complete review.

The same judgment governs the full review loops:

- **Plan review** (planner → reviewer): continue while the reviewer's objections are narrowing; escalate when they stall.
- **Code review** (coder → critic): continue while findings shrink in count and severity; escalate on recurrence or whack-a-mole.
- **Full-cycle build-gate failure** (coder → critic → gate): converging means each fix knocks down failures and review findings; stalled means the same failure recurs or each fix trades one break for another.

Low-risk, bounded corrections may be implemented directly under existing authority. A failure or larger/higher-risk change calls for diagnosis and an inserted-phase recommendation, usually a current-phase sub-phase, rather than automatic review escalation. Honor an operator-selected inter-phase route without formal review; retain validation, safety, permissions and original evidence/accounting. Formal phase loops alone use the review/convergence procedures above; see [`review-lanes.md`](review-lanes.md).

**Runaway backstop.** Independent of the convergence read, no single loop runs past **10 cycles** without surfacing to the human. This is a circuit breaker against runaway iteration, not a work quota: a healthy converging loop almost never reaches it, and a loop that does has by definition failed to converge. When the backstop trips, escalate exactly as for a stall. (Raised from 5 by operator directive in a derived project, 2026-08-13: a loop should stop only when it is not converging in a way that seems reasonable and tractable and root-cause attempts are not yielding breakthroughs — that judgment call belongs to the supervising authority below the ceiling; the ceiling exists solely to stop runaway iteration. Motivating case: the 5-cycle trip landed one cycle before the genuine root cause, though the trip also forced the register change that found it.)

**Convergence-lease grants.** When the operator extends a loop beyond its defaults, the extension is scoped by convergence invariants, not cycle counts. Counts measure effort spent, not whether the loop is still healthy, so count-scoped grants expire mid-convergence and page the operator to re-authorize work that never stopped working. A lease reads: *continue while every cycle strictly shrinks the open-finding set, no closed finding reopens at equal or worse severity, no new defect class appears, and touched paths stay inside a named surface; park immediately on any violation, any guard trip, or at a hard ceiling.* An out-of-band supervisor may judge the lease's convergence invariants, and below the hard ceiling the supervisor's discretion decides whether another cycle is worth the effort — the criteria are convergence tractability and whether root-cause attempts are yielding breakthroughs, not counts; the hard ceiling and any *tripped* runaway backstop remain operator-only to reset. (Motivating incidents, 2026-08-11, in the same derived project: three count-scoped micro-grants in one day — a backstop reset, a scoped completion grant, and a "+2 cycles if necessary" — each an operator round-trip during their absence, all while the finding trajectory was strictly shrinking; two of the phase's three parks and three relays traced to count expiry rather than to any defect.)

These bounds are deliberate. The methodology assumes a human in the loop ([`human-in-the-loop.md`](human-in-the-loop.md)); the goal is to spend revision cycles only while they are buying convergence, and to hand a genuinely stuck decision to the human rather than grind identical objections — or burn the whole backstop — against a wall.

**Plan growth is an earlier stop signal.** Before another plan-review dispatch, the deterministic pre-review checker measures the exact artifact history. A plan over 600 lines, a one-round increase greater than one third, or the second growth event stops the loop. Remove redundant explanation before proposing decomposition or re-scoping to the operator; neither the size limit nor model reputation authorizes a split. A review finding that introduces a mechanism outside the phase's named scope is routed to that same operator decision instead of being handed back as another planner revision. These plan-only bounds do not shorten the code-review convergence lease above.

## Adding a project-specific agent

This policy does not forbid project-specific agents beyond the five canonical roles (`phase-planner`, `plan-reviewer`, `phase-coder`, `code-critic`, and `strategist`) — a project may add a `database-migration-reviewer` or an `audio-perceptual-judge` agent as needed. But:

- The project-specific agent must not replace one of the five canonical roles.
- `kickoff` does not invoke it automatically. Either the project-specific agent is called from a different skill, or `kickoff` is customized for the project to call it at a specific point in the cycle.
- Its name should be unambiguous (e.g., `migration-reviewer`, not `reviewer`).
