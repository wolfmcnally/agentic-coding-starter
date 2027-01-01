---
title: "Standing Up a New Project From This Template"
date: 2026-10-27
status: methodology
scope: Procedure for using this repository as a master template to stand up a new project under the agentic coding methodology. Authoritative reference for the `stamp` skill.
---

# Standing Up a New Project From This Template

The documentation bundle includes `bin/docs`, its shared module and behavioral proofs, exact renderer/plugin/compiler pins, generated admonish CSS/license, and the docs skill/mirror. Each new project receives a product-specific Markdown/mdBook manual under `manual/`, a recipient-adapted `documentation.toml`, loopback preview and disabled continuous deployment. Preserve the third-party-only `docs/` catalog. Do not copy Starter's manual or publication identity; new Pages/OIDC/network grants remain explicit owner decisions. The recipient's full gate includes `bin/docs check`, and its proof estate retains direct publication-custody evidence.

Primary ownership, independent advice and the one-shot route for methodology work are stated once, in [the methodology brief](methodology.md#primary-ownership-and-independent-advice).

How to use this repository as a *master template* to bootstrap a new project that follows the same agentic coding methodology. This brief is the contract `stamp` implements; read it before customizing the skill or running the procedure by hand.

This brief assumes you already have (or are about to write) a high-level brief for the new project. If you don't yet have one, do the methodology's steps 1–3 first ([`methodology.md`](methodology.md)) — turn the idea into insights, write a brief, decide an architecture.

---

### Existing products use transfer, not seed stamping

As of 2026-11-07, an existing code project with product manifests/source and narrative plans enters through `teach <recipient>` in the donor or `learn <donor>` in the recipient. Both assess the same source/destination and produce the same approved recipient candidate. Whole-methodology retrofit preserves historical narratives and starts prospective records with no invented completion or flat-log history. The isolated `multioperator rehearse` retrofit recipe binds the committed source, reviewed recipient constitution and exact narrative preimages; it leaves adoption pending until the complete adapted tooling, policies, future phases, proofs, custody and gates qualify. Canonical old INDEX/LOG histories use conversion instead. Partial/unknown histories require reconciliation. A selected capability may be learned from a non-template source without demanding unrelated adoption records. Seed stamping retains its empty/seed-only boundary and never overlays an existing product.

## Seed briefs

A real brief is the best input to `stamp`. It gives the bootstrap enough information to identify the project's users, purpose, surfaces, dependencies, constraints, and major phases. A one-line description is useful for an experiment, but it usually yields only a starter brief and the first phase.

The brief does not need to begin as a formal specification. A person can write it directly, or ask an AI chatbot or coding harness to interview them about the project and turn the answers into Markdown. Unknowns belong in the brief as open questions rather than guesses.

`stamp` invoked with no arguments runs that interview itself; see [the no-argument interview](#the-no-argument-interview).

### The no-argument interview

The interview asks what the operator wants to build, which major dependencies are already fixed, what they want to see working first and in what order, and where the project and its brief should live. It writes the brief only after the operator approves the full draft, by default at `<project>/briefs/BRIEF.md`, and then continues as an ordinary seed stamp. The interview runs only on that path, so its procedure lives in a resource beside the `stamp` entry and is read only when it is needed.

The operator who invokes it is present and wants it to be efficient. The procedure follows these practices. Sources were retrieved 2026-10-21; sources marked *secondary* were read through a summary or reprint rather than the original.

- **One question per turn, each built on earlier answers, with no visible queue.** Both an established LLM-assisted spec workflow and GitHub Spec Kit's `clarify` step require exactly one question at a time ([Reed, 2025-02-16](https://harper.blog/2025/02/16/my-llm-codegen-workflow-atm/); [Spec Kit `clarify`](https://github.com/github/spec-kit/blob/main/templates/commands/clarify.md)).
- **A recommended answer with its reason, so agreement costs one word.** Spec Kit offers a marked recommendation with reasoning and accepts "yes"; Claude Code's question tool offers options plus free text ([Spec Kit `clarify`](https://github.com/github/spec-kit/blob/main/templates/commands/clarify.md); [Claude Code tools reference](https://code.claude.com/docs/en/tools-reference)).
- **Coverage-driven selection and a hard cap.** Spec Kit marks each coverage category clear, partial or missing, chooses questions by impact multiplied by uncertainty, caps the count, and stops early on "done". The interview uses the brief's own sections as its categories. It caps at twelve questions rather than Spec Kit's five, because it starts from nothing rather than from a draft specification. That number is this template's judgment, not a sourced figure.
- **Skip the obvious; dig into the hard parts; state what is out of scope; end with a way to verify.** ([Anthropic, Claude Code best practices — "Let Claude interview you"](https://code.claude.com/docs/en/best-practices)).
- **Problem before features, with non-goals elicited explicitly.** Wiegers starts from the business problem and judges scope against objectives; his vision-and-scope template carries explicit limitations and assumptions ([Wiegers, "The Business Analyst as Explorer", *secondary*](https://www.batimes.com/?p=3742)).
- **Concrete past episodes, not hypotheticals or "usually".** ([Torres, "Customer Interviews", updated 2026-09-29](https://www.producttalk.org/customer-interviews/); Fitzpatrick, *The Mom Test*, *secondary*). The person interviewed here also owns the solution, so the Mom Test's warning against pitching does not transfer. Its usable core is asking when they last hit the problem and what they did about it.
- **Why now.** Asking what made the current workaround intolerable follows the jobs-to-be-done "struggling moment" (*secondary*; not verified against primary material).
- **A build order that starts with a walking skeleton, then thin slices ordered by visible outcome, each with a check.** Patton puts "the smallest possible system you could build that would give you end to end functionality" at the top of the story map and builds it first ([Patton, "The New Backlog", updated 2023-04-12](https://www.jpattonassociates.com/the-new-backlog/)). Cockburn's walking skeleton makes the same point (*secondary*). A roadmap ordered by layer is the anti-pattern.
- **Write each answer back as it arrives, replacing anything it contradicts, then play back a summary for confirmation.** Spec Kit saves after every answer and leaves no contradictory text. Business-analysis guidance treats confirming elicitation results as its own step (*secondary*). The interview keeps this running draft outside the destination until the operator approves it, so an abandoned interview leaves nothing behind.
- **Never invent the stack.** Spec Kit leaves technology and task breakdown out of clarification. The interview records only dependencies the operator names, and records any choice delegated to the agent with its reason as revisitable.

For both empty and seed destinations, `stamp` ignores regular files named exactly `.DS_Store` at any depth and leaves them in place. To adopt a seed, `stamp` accepts a destination containing only:

- an optional `.git/` directory and `.gitignore`;
- Markdown files at the top level; and
- a `briefs/` directory containing only Markdown files.

Source code, package manifests, archives, and other unrelated files make the destination ineligible. `stamp` refuses and names those files instead of merging a template into an existing project by accident.

`briefs/BRIEF.md` is the entry point when present. If there is exactly one brief, it keeps its name and becomes the entry point. When several briefs exist without `BRIEF.md`, `stamp` asks which one leads. Top-level Markdown briefs move under `briefs/`, except an existing `README.md`, which stays in place.

`stamp` may add required frontmatter, but it does not rewrite the body of an adopted brief. It reads configuration and the major-phase roadmap from the brief, asks only about missing decisions, and verifies afterward that the original body is unchanged. An explicit one-line description on the `stamp` command wins when it conflicts with the seed because it is the newer statement of intent; the final report names the override.

---

## 1. What gets transferred

A project derived from this template contains the following **portable structure**. Names and paths are load-bearing — don't rename them.

```text
<new-repo>/
  README.md                # Didactic top-level for human readers
  AGENTS.md                # Top-level agent guidance, briefs + policies catalogs,
                           #   invariants, glossary, conventions
  AGENTS.md                # Symlink → AGENTS.md (for Codex/aider/OpenHands)
  LOG.md                   # Append-only activity log; kickoff writes
                           #   START/END blocks here
  lessons/                # Open candidate process lessons (.gitkeep initially)
  lessons-archived/       # Codified/rejected lesson audit trail (.gitkeep initially)
  user-actions/           # Open human-only action items (.gitkeep initially)
  user-actions-archived/  # Closed action-item audit trail (.gitkeep initially)
  .gitignore               # Editor/harness state; includes local .kickoff/
  .gitattributes           # Line-ending normalization for cross-harness mirrors
  kickoff.yaml             # Human-editable model/effort/timeout/research configuration

  bin/
    README.md              # Deterministic script operator index
    setup                  # Provision pinned, locked dependencies
    test                   # Full/focused repository test runner
    check                  # Authoritative lint/format/test/policy gates
    check-receipt          # Durable candidate-bound full-gate receipts
    test-governance        # Proof-estate inventory, validation, red witnesses, selection
    mutate                 # Opt-in mutation survey; never a gate
    <runtime>              # Optional selected runtime (for example, python)
    install-hooks          # Explicit opt-in to tracked Git hooks
    check-hooks-installed  # Opt-in-aware hook-liveness witness
    kickoff-config         # Round-trip editor, preflight, watchdog, calibration
    kickoff-tree-id        # Complete review candidate identity
    kickoff-evidence       # Authority/change/finding/packet/gate records
    execution-telemetry    # Exact stage/role/wait/gate trace and park ledger
    check-execution-dashboards # Offline report archive and renderer checks
    serve-execution-dashboard  # Local viewer for a generated report
    check-harness-parity   # Canonical-vs-mirror drift, fail-closed
    check-toolchain-callers # Every caller uses the repository runtime
    check-shell-syntax     # Shell scripts parse before they are needed
    check-plan-concreteness # kickoff's mechanical pre-review of a plan artifact
    check-plan-delivery    # kickoff's pre-critic check that the tree holds what the plan named
    review-verdicts        # Harvest review verdicts from harness traces (sweep-planning)
    lessons                # Validate/query the lessons ledger
    treatise               # Validate treatise editorial records
    check-catalogs         # Catalog, link, anchor, citation, ledger checks
    new-name               # Collision-checked ledger slug generator
    multioperator          # Permanent phase records, migration rehearsal and maintenance

  lib/
    agentic_starter/       # Shared deterministic library the bin/ scripts import
                           #   (telemetry, evidence schemas, dashboard rendering)

  reports/
    execution/             # Committed privacy-safe offline phase reports plus
                           #   index.html, index-data.js, and vendored assets/.
                           #   A fresh repo's archive holds zero phases.

  tests/
    test_toolchain_entrypoints.py # Setup/test/runtime behavioral coverage
    test_check.py          # Full-gate behavioral coverage
    test_check_receipt.py  # Durable receipt and fail-closed reuse coverage
    test_install_hooks.py  # Hook-installer behavioral coverage
    test_check_hooks_installed.py # Hook-liveness witness coverage
    test_kickoff_config.py # Universal manager/watchdog behavioral coverage
    test_kickoff_tree_id.py # Candidate identity behavioral coverage
    test_kickoff_evidence.py # Evidence/packet/gate behavioral coverage
    test_execution_telemetry.py # Trace, join, and park-ledger coverage
    test_execution_dashboard.py # Deterministic offline report coverage
    render_execution_dashboard_fixture.py # Report-rendering fixture helper
    test_mirror_parity.py  # Canonical-vs-mirror parity coverage
    test_toolchain_callers.py # Caller-policy coverage
    test_shell_syntax.py   # Shell-syntax checker coverage
    test_research_authority.py # Per-role search/retrieval boundary coverage
    test_lessons.py        # Lessons-ledger schema/query coverage
    test_treatise.py       # Editorial-record validation coverage
    test_check_catalogs.py # Document and phase-ledger coverage
    test_new_name.py       # Slug-generator coverage
    test_renumber_phases.py # Phase insertion and renumbering coverage
    fixtures/              # Shared test fixtures (telemetry traces, config seed)

  briefs/
    BRIEF.md               # Entry-point brief, project-specific
    methodology.md         # The eleven steps (copied verbatim)
    strategist-role.md     # Inter-phase strategist oversight (copied verbatim)
    rule-one-diagnostic-learning.md # Rule One's diagnostic rationale
    agentic-bootstrap.md   # This brief (copied verbatim, for the next bootstrap)
    cross-agent-invocation.md  # Cross-CLI invocation BCPs (copied verbatim)
    incremental-orchestration.md # Candidate-bound incremental assurance
    deterministic-orchestration.md  # Draft: deterministic kickoff loop (copied verbatim)
    harness-self-improvement.md # Lessons capture, pruning, and propagation
    session-context-compaction.md # Managing compaction during long runs
    refactoring-methodology.md # Method and dated sources behind the refactor skill
    <topic>.md             # Project-specific topic briefs as they appear

  docs/
    README.md              # Catalog of pinned third-party documents (shape copied; rows are project state)
    <origin>-<topic>.md    # Verbatim third-party pins as the project acquires dependencies

  policies/
    README.md
    briefs-and-policies.md
    cross-harness-parity.md
    four-canonical-agents.md
    role-models.md
    role-timeouts.md
    orchestration-evidence.md
    review-lanes.md
    phase-status.md
    acceptance-empirical.md
    log-discipline.md
    lessons.md
    human-in-the-loop.md
    commit-staging.md
    repo-relative-paths.md
    <project-specific>.md  # Add per-project as they appear

  plan/
    INDEX.md               # Phase graph + table + cross-cutting + critical files
    strategy/              # Append-only strategist reports (.gitkeep in fresh repos)
    phase-1.md             # First phase (the rest grow as the project does)

  .claude/
    skills/
      kickoff/SKILL.md     # Phase orchestrator
      methodology/SKILL.md # Self-contained methodology reference
      rule-one/SKILL.md    # Universal symptom-to-learning discipline
      learn/SKILL.md       # Universal cross-repo skill: absorb patterns into
                           #   THIS repo from another
      teach/SKILL.md       # Universal cross-repo skill: apply THIS repo's
                           #   patterns to another
      roles/SKILL.md       # Universal: edit model/effort fields for any role
                           #   (wraps bin/kickoff-config)
      strategist/SKILL.md  # Universal: invoke a fresh strategist sub-worker
      sweep/SKILL.md       # Universal: audit/prune accumulated rule surfaces
      sweep-planning/SKILL.md # Universal: longitudinal review-verdict sweep over harness traces
      sweep-coding/SKILL.md # Universal: the same sweep over the coder ↔ critic loop
      demo/SKILL.md        # Universal: one-step-at-a-time demo walkthrough
      treatise/SKILL.md    # Universal: audience-specific outward explanation
      plain/SKILL.md       # Universal: the register for addressing the operator
      ask/SKILL.md         # Universal: operator-invoked inventory of open decisions
      refactor/SKILL.md    # Universal: behavior-preserving refactoring and simplification pass
      discipline/        # Universal: audit, plan, and apply; includes SKILL.md and references/
      mutate/SKILL.md      # Universal: operator-invoked mutation survey of the tests
      docs/SKILL.md        # Universal: build, review and publish the product manual
      # stamp is NOT carried over — the new project doesn't need to stamp
      # out more projects from itself by default
    agents/
      phase-planner.md
      plan-reviewer.md
      phase-coder.md
      code-critic.md
      strategist.md

  .codex/
    agents/
      phase-planner.toml
      plan-reviewer.toml
      phase-coder.toml
      code-critic.toml
      strategist.toml

  .agents/                 # Codex CLI native skill discovery
                           # (developers.openai.com/codex/skills)
    skills/
      kickoff              # Directory symlink → ../../.claude/skills/kickoff
      methodology
      rule-one
      learn
      teach
      roles
      strategist
      sweep
      sweep-planning
      sweep-coding
      demo
      treatise
      plain
      ask
      refactor
      discipline
      mutate
      docs
      # stamp is NOT mirrored here either — starter-only

  tooling/                 # ONLY when the deliverable is not Python: the
                           #   committed governance environment (runtime pin,
                           #   manifest, lockfile, no source) that runs the
                           #   universal bin/ managers and the root tests/
                           #   suite. A Python deliverable covers both from its
                           #   own dev dependency group and needs no tooling/.

  project/                 # When project-isolation is enabled (default for
                           #   single-deliverable projects), the artifact lives
                           #   here, self-contained per
                           #   policies/project-isolation.md. Otherwise the
                           #   <language-skeleton> directories live at the
                           #   repo root as siblings.
    .python-version        # (or the language's version declaration)
    pyproject.toml         # (or package.json / Cargo.toml / go.mod)
    uv.lock                # (or the selected package manager's lockfile)
    README.md              # concise, artifact-only
    <slug>/                # package directory
    tests/
```

**Status legend** used in `plan/INDEX.md` and nowhere else:

```text
⏳ Not Started    ⬅️ Next (at most one)    🚧 In Progress    ✅ Completed
```

Every phase row carries exactly one recognized status. The initial idle ledger has exactly one `⬅️`; active and complete ledgers may have zero; more than one is always invalid.

**The four canonical agents** — exact names matter; `kickoff` invokes them by name:

| Role            | Tools allowed                                          | Writes code |
| --------------- | ------------------------------------------------------ | ----------- |
| `phase-planner` | Read, Grep, Glob, WebSearch, WebFetch                  | No          |
| `plan-reviewer` | Read, Grep, Glob, WebSearch, WebFetch                  | No          |
| `phase-coder`   | Read, Write, Edit, Grep, Glob, Bash, WebFetch          | Yes         |
| `code-critic`   | Read, Grep, Glob, WebFetch                             | No          |

The `kickoff` skill is itself **also** an agent in spirit, but behaves as a user-invoked phase workflow. It owns phase planning/reviews, evidence and delivery under the configured authority mode. For high-risk or large/cross-cutting corrections, recommend an inserted phase, normally an additional sub-phase of the current phase rather than a new major top-level phase. Honor the operator's ruling to implement inter-phase without formal review, retaining validation/tests, permissions, safety, scope and history.

---

## 2. What to transfer verbatim, what to rewrite, what to discard

The template's contents fall into three categories.

### 2a. Transfer essentially verbatim (universal)

These files encode the methodology itself, not any particular product. Copy them; replace any "Agentic Coding Starter Template" project-name references with the new project's name. Otherwise leave the structure intact.

- `.claude/skills/kickoff/` in full: `SKILL.md` plus `preflight.md`, `dispatch.md`, `primary.md`, `planning.md`, `implementation.md`, `acceptance.md`, `close.md` and `recovery.md`
- `.claude/skills/methodology/SKILL.md`
- `.claude/skills/rule-one/SKILL.md` (universal diagnostic-learning workflow; travels atomically with its reasoning brief)
- `.claude/skills/learn/SKILL.md` (universal cross-repo skill)
- `.claude/skills/teach/SKILL.md` (universal cross-repo skill)
- `.claude/skills/roles/SKILL.md` (universal — per-role model/effort and strategist editing; wraps `bin/kickoff-config`)
- `.claude/skills/strategist/SKILL.md` (universal — invoke a fresh independent strategist sub-worker for inter-phase oversight, ready-phase parallelism/worktree assessment, and bounded plan corrections)
- `.claude/skills/sweep/SKILL.md` (universal rule-surface maintenance and lessons graduation)
- `.claude/skills/sweep-planning/SKILL.md` (universal longitudinal sweep of plan-review verdicts harvested from harness traces; canonical home of the shared sweep lifecycle)
- `.claude/skills/sweep-coding/SKILL.md` (the same sweep over code-review verdicts and coder failure analyses)
- `.claude/skills/demo/SKILL.md` (universal one-step-at-a-time user demonstration workflow)
- `.claude/skills/treatise/SKILL.md` (universal publication-gated long-form synthesis; governed by `policies/treatise.md`)
- `.claude/skills/plain/SKILL.md` (universal operator register; governs every message addressed to the operator)
- `.claude/skills/ask/SKILL.md` (universal operator-invoked inventory of open decisions; never model-triggered)
- `.claude/skills/refactor/SKILL.md` (universal behavior-preserving refactoring and simplification pass; reasoning in `briefs/refactoring-methodology.md`)
- `.claude/skills/discipline/SKILL.md` and its `references/` (universal engineering discipline audit, planning, and authorized correction)
- `.claude/skills/mutate/SKILL.md` (universal operator-invoked mutation survey; reasoning in `briefs/test-suite-value-governance.md`)
- `.claude/skills/docs/SKILL.md` (universal product-manual build, preview and approved publication)
- `.claude/settings.json` (portable harness defaults; `worktree.bgIsolation: none` disables implicit background worktrees without disabling explicit ones)
- `.claude/agents/phase-planner.md`
- `.claude/agents/plan-reviewer.md`
- `.claude/agents/phase-coder.md`
- `.claude/agents/code-critic.md`
- `.claude/agents/strategist.md`
- `.codex/agents/*.toml`
- `.agents/skills/kickoff` (directory symlink → `../../.claude/skills/kickoff`)
- `.agents/skills/methodology` (directory symlink → `../../.claude/skills/methodology`)
- `.agents/skills/rule-one` (directory symlink → `../../.claude/skills/rule-one`)
- `.agents/skills/learn` (directory symlink → `../../.claude/skills/learn`)
- `.agents/skills/teach` (directory symlink → `../../.claude/skills/teach`)
- `.agents/skills/roles` (directory symlink → `../../.claude/skills/roles`)
- `.agents/skills/strategist` (directory symlink → `../../.claude/skills/strategist`)
- `.agents/skills/sweep` (directory symlink → `../../.claude/skills/sweep`)
- `.agents/skills/sweep-planning` (directory symlink → `../../.claude/skills/sweep-planning`)
- `.agents/skills/sweep-coding` (directory symlink → `../../.claude/skills/sweep-coding`)
- `.agents/skills/demo` (directory symlink → `../../.claude/skills/demo`)
- `.agents/skills/treatise` (directory symlink → `../../.claude/skills/treatise`)
- `.agents/skills/plain` (directory symlink → `../../.claude/skills/plain`)
- `.agents/skills/ask` (directory symlink → `../../.claude/skills/ask`)
- `.agents/skills/refactor` (directory symlink → `../../.claude/skills/refactor`)
- `.agents/skills/discipline` (directory symlink → `../../.claude/skills/discipline`)
- `.agents/skills/mutate` (directory symlink → `../../.claude/skills/mutate`)
- `.agents/skills/docs` (directory symlink → `../../.claude/skills/docs`)
- `AGENTS.md` symlink → `AGENTS.md`
- Every file under `policies/` (these are universal by design)
- `docs/README.md` — the pinned-document catalog shape with every row dropped except the shared software-documentation baseline rows; project-specific pinned documents never transfer. The licensed baseline pins travel with their toolchain/policy.
- `policies/test-suite-governance.md` and `briefs/test-suite-value-governance.md` (the universal proof-estate contract; recipient-local values are generated later)
- `bin/kickoff-config` (universal Python/uv round-trip config manager, fail-closed venue preflight, execution watchdog, research-budget authority, and telemetry calibrator), plus human-editable `kickoff.yaml`, copied with the comments that explain its shipped defaults (`bin/kickoff-config reset` returns a section to those defaults later and rewrites it without them, so a fresh copy is not reset)
- `tests/test_kickoff_config.py` (universal manager/watchdog behavioral coverage; run independently of the deliverable's language)
- `bin/kickoff-tree-id` and `bin/kickoff-evidence` (universal candidate identity and run-evidence managers)
- `tests/test_kickoff_tree_id.py` and `tests/test_kickoff_evidence.py` (universal behavioral coverage for candidate/evidence mechanics)
- `bin/kickoff-command-zero`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, and `bin/normalize-final-newline`, together with `lib/agentic_starter/candidate_boundaries.py`, `lib/agentic_starter/input_io.py`, `lib/agentic_starter/kickoff_runbook.py`, `lib/agentic_starter/workflow.py`, `lib/agentic_starter/advisory.py`, and `lib/agentic_starter/log_blocks.py` (the universal executable-authority, dual-identity, append-only log, and bounded-repair control plane)
- `tests/test_kickoff_control_plane.py` and `tests/test_log_control_plane.py` (behavioral coverage for exact command admission, command zero, log custody, and the single-repair boundary)
- `bin/check-receipt` and `tests/test_check_receipt.py` (universal durable full-gate records and exact, fail-closed pre-push reuse)
- `bin/test-governance`, `lib/agentic_starter/test_governance.py`, `lib/agentic_starter/test_runner.py`, `lib/agentic_starter/native_suite.py`, `lib/agentic_starter/verification.py`, `lib/agentic_starter/input_io.py`, `tests/test_verification.py`, `tests/fixtures/verification/`, `tests/test_test_governance.py`, `bin/mutate`, `lib/agentic_starter/mutation.py`, `tests/test_mutation.py`, `tests/test_pre_commit.py`, and `reports/test-governance/README.md` (universal proof-estate mechanics and behavioral contract; the destination supplies its own manifest, witness receipts, and report bodies)
- `bin/lessons` and `bin/check-catalogs` (universal lessons-ledger, document-link, and phase-ledger fitness managers)
- `tests/test_lessons.py` and `tests/test_check_catalogs.py` (universal behavioral coverage for those managers)
- `bin/execution-telemetry`, `bin/check-execution-dashboards`, and `bin/serve-execution-dashboard`, together with `lib/agentic_starter/` (the shared deterministic library the first two import) and `reports/execution/` with its `index.html`, `index-data.js`, and vendored offline `assets/`. The new project's archive starts empty — no dated phase directory travels, and the copied index's `phases` and `dates` lists are emptied — which the checker reports as `EXECUTION DASHBOARDS PASS (0 phases)`
- `tests/test_execution_telemetry.py`, `tests/test_execution_dashboard.py`, `tests/render_execution_dashboard_fixture.py`, and `tests/fixtures/` (universal behavioral coverage for telemetry and offline report rendering)
- `bin/check-harness-parity`, `bin/check-toolchain-callers`, `bin/check-shell-syntax`, `bin/new-name`, `bin/multioperator` (permanent phase and immutable activity records, with portable synthetic contracts in `tests/test_multioperator.py`; the template’s real-history proof remains local in `tests/test_starter_migration_history.py`), `bin/check-plan-concreteness` (which `kickoff` runs over every plan artifact before plan review, covered by `tests/test_check_plan_concreteness.py`), `bin/check-plan-delivery` (which `kickoff` runs before every code review, covered by `tests/test_check_plan_delivery.py`; both share `lib/agentic_starter/plan_artifact.py`), `bin/review-verdicts` (the `sweep-planning` / `sweep-coding` trace harvester, covered by `tests/test_review_verdicts.py`), and `bin/treatise` (the universal deterministic checkers and the ledger-slug generator), with `tests/test_mirror_parity.py`, `tests/test_toolchain_callers.py`, `tests/test_shell_syntax.py`, `tests/test_new_name.py`, and `tests/test_treatise.py`
- `tests/test_research_authority.py` (universal coverage for the per-role search/retrieval boundary)
- `.gitattributes` (line-ending normalization that keeps cross-harness mirrors byte-identical across platforms)
- `briefs/methodology.md`
- `briefs/strategist-role.md` (the inter-phase strategist oversight design and report contract)
- `briefs/rule-one-diagnostic-learning.md` (Rule One's portable diagnostic rationale; required companion to its skill)
- `briefs/agentic-bootstrap.md` (this file, so the next bootstrap is possible)
- `briefs/cross-agent-invocation.md` (the cross-CLI invocation BCPs cited by `policies/role-models.md`)
- `briefs/incremental-orchestration.md` (candidate-bound review, revision, verification, and protocol-recovery design)
- `briefs/deterministic-orchestration-control-plane.md` (implemented command authority, venue qualification, dual identity, log custody, and bounded repair design)
- `briefs/deterministic-orchestration.md` (draft universal brief: decision criteria for a deterministic kickoff loop, so the derived project can act when its harnesses gain parity workflow primitives)
- `briefs/harness-self-improvement.md` (phase-scale lessons capture, rule-surface pruning, and cross-repo propagation)
- `briefs/session-context-compaction.md` (managing harness context compaction during long orchestration runs)
- `briefs/mini-method.md` (the minimal subset a derived project can hand to its own small sub-projects; such a sub-project graduates back through `teach`)
- `briefs/test-suite-value-governance.md` (proof attribution, observed red witnesses, and governed fast-feedback lanes)
- `briefs/refactoring-methodology.md` (the method and dated sources behind the `refactor` skill; travels with that skill)
- The skeletal headings/structure of `plan/INDEX.md`
- The skeletal frontmatter shape for `plan/phases/*.md` (`id`, `title`, `depends_on`, `informs`, optional `review_lane` per `policies/review-lanes.md`)
- The START/END block format for `log/entries/`
- The permanent-id, rational-order and immutable event/log contracts

### 2b. Transfer the *shape*, rewrite the *content* (per-project)

These files have a stable shape and a project-specific body. Mirror the shape; write fresh content from the new project's brief.

- `README.md` — preserve the front-door job, not an exhaustive inventory. Write project-specific sections that tell a human reader what the project is, why it exists, who made or maintains it when the source material supplies that fact, how the methodology works at a high level, how to get started through `kickoff`, which other skills are essential, where the essential directories lead, and where the full documentation lives. Do not reproduce catalogs, status protocol, role tool matrices, or harness-mirror mechanics in the README; link to their authoritative homes. Judge completeness by what the newcomer needs to understand and act, not by whether every repository member appears. Never invent missing authorship or copy the Starter Kit author's identity into a derived project.
- `AGENTS.md` — uses a two-zone structure delimited by HTML comment markers, with a **Hard rules** section above both. The `Methodology Contract` zone (between `<!-- METHODOLOGY_CONTRACT_START -->` and `<!-- METHODOLOGY_CONTRACT_END -->`) is copied verbatim — methodology briefs catalog, policies catalog, universal repo layout, phase-work protocol, status markers, reading protocol, architectural invariants, activity-log contract, universal conventions, glossary — **except for the starter-only members its catalogs name**. That zone lists what exists in *this* repository, so any entry pointing at a file the new project will not have (today: the Starter-only `starter-releases.md` and `anonymize-log-references.md` policy bullets, and the `check-anonymization.sh` clause in the `bin/` layout bullet) comes out; left in, it is a `AGENTS.md` reference to a missing file, which `bin/check-catalogs` fails closed on. The Hard rules section above the zones drops **Hard rule 3**, the starter-only anonymization rule, and the sentence introducing the rules is repaired to say the two survivors are universal. The `Project Context` zone (between `<!-- PROJECT_CONTEXT_START -->` and `<!-- PROJECT_CONTEXT_END -->`) is rewritten for the new project — the project's thesis, project-specific briefs list, project surfaces description, project conventions, and any project-specific skills.
- `briefs/BRIEF.md` — the entry-point brief for the new project. Pick a shape:
  - **Thesis-stub.** One short paragraph plus a pointer to `../CLAUDE.md#project-briefs`. Use when the project will quickly grow many topic briefs.
  - **Full single-document brief.** Opens with thesis + a catalog pointer, then continues with the long-form spec under H2 sections. Use when the project's brief is comprehensive and fits in one document. In both shapes the catalog itself lives in `AGENTS.md`, not here.
- `briefs/<topic>.md` — written from the new project's spec, when the project is using the multi-file shape.
- `plan/INDEX.md` body — context reflects the new project; definitions/events carry its actual graph and state.
- `tests/proof-estate.yaml` and `reports/test-governance/` bodies — preserve the universal schema and README, but generate every family, selector, tier, timing, witness receipt, and judgment from the new project's own proof inventory.
- `plan/phases/<first-id>.md` — fresh, project-specific. (Do not pre-build phases 2+. Decompose them when they become the next phase.)

### 2c. Do not transfer (template-specific)

- `.claude/skills/stamp/SKILL.md` — the new project doesn't need to stamp out more projects from itself, unless it explicitly wants to be a template too. (Note: `learn` and `teach` *are* carried over — they are universal cross-repo skills, not starter-specific.)
- `.agents/skills/stamp` — same reason. The starter-only `stamp` skill is intentionally absent from Codex's native skill discovery in derived projects.
- The starter template's own `plan/phases/<first-id>.md` (which is a placeholder for "decide what you're building") — replace it entirely with the new project's real Phase 1.
- The starter template's `example/` Python package and `tests/test_cli.py` — replace with the new project's surface, in whatever language(s) the project uses.
- `policies/starter-releases.md` and `RELEASES.md` — Starter-only release policy and notes; preserve exact source release/revision as provenance without assigning that version or tag authority to the receiver.
- `policies/anonymize-log-references.md`, `bin/check-anonymization.sh`, and `bin/anonymization-denylist.local.example` — starter-only: the rule exists because *this* template is public, not because of any methodology principle. Also drop the `bin/anonymization-denylist.local` line from the copied `.gitignore`, delete the `### check-anonymization.sh` entry from `bin/README.md`, remove its call from `bin/check`, and delete the "External / private-repo references" bullet from the copied `.claude/agents/code-critic.md`, which names both.
- `tests/test_methodology_toolchain_contract.py` — asserts on the `stamp` skill and the anonymization policy, neither of which the new project has.
- `tests/test_starter_migration_history.py` — verifies this template’s retained committed corpus and source history. Keep the portable synthetic migration and refusal contracts in `tests/test_multioperator.py`; run them in the new project without donor history.
- Starter's `tests/proof-estate.yaml` and every file under `reports/test-governance/` except its `README.md` — these are local inventory, reset, witness receipts and dated history, not methodology content.
- `tests/fixtures/astra_evaluation/` — the evaluation pack behind `briefs/astra-era-development.md`, which stays behind with it.
- Every dated directory under `reports/execution/`, and the root `EXECUTION_LOG.jsonl` — this repository's own execution history. A new project that kept them would present another repository's phases as its own.
- `briefs/eacp-pattern-map.md`, `briefs/astra-era-development.md` and `briefs/methodology-treatise.md` — local pattern evidence, workflow-upgrade authority and outward explanation for this repository. A derived project writes its own if it wants them.
- `LICENSE` and `.vscode/` — the new repository's licensing and editor settings belong to whoever owns it.
- Every project-specific pin under this repository's `docs/` and its catalog row stays behind. The shared software-documentation baseline pins travel with their toolchain/policy; the catalog retains only those rows.
- This repository's `lessons/`, `lessons-archived/`, `user-actions/`, and `user-actions-archived/` entries — every ledger starts empty, with only a `.gitkeep` in each of the four so the directories survive the first commit.

If in doubt, ask: "does this file describe the methodology or a universally useful agentic capability, or does it describe the template itself?" Methodology and universal-capability files transfer; template-specific files don't.

**And prefer copying to omitting.** The list above is the whole set that stays behind; everything else under the universal surfaces travels. An unnecessary extra file in the new project is a nuisance that the next `sweep` removes. A missing one is a gate that will not start — `bin/check` fails closed on the first executable it cannot find, before it runs a single check.

---

## 3. The bootstrap procedure

The procedure assumes a directory has been named (or will be created) and a one-line description of the new project exists. If both are unavailable, ask the human before proceeding.

Bootstrap order matters: each step assumes the previous one's outputs.

### Step 1 — Confirm the project's identity and one-line thesis

Before touching files, write down (in conversation, not a file):

- **The canonical project name.** Camel-case, capitalization rules, ASCII symbol if different from the brand. Treat this as a placeholder until Step 2 vets it; failures send you back here to reconsider.
- **A one-sentence thesis.** "A daily palindromic-sentence word game"; "a recipe-first audio asset compiler"; "a small CLI that fetches the time from an NTP server."
- **The primary surfaces** the project will have (web front-end + back-end + IaC; pure Python CLI + library; mobile app + API; pure documentation; etc.).

These three pieces drive the rest of the bootstrap. Anchor them in `AGENTS.md` first thing in Step 4.

### Step 2 — Brand-check the project name (when commercially relevant)

For personal projects, prototypes, or internal tools, skip to Step 3. For projects that may grow public, the name in the brief is a *placeholder* until this check passes.

Check, in this order:

1. **Domain availability.** `<name>.com` first; project-relevant TLDs second (`.io`, `.dev`, `.app`, plus one domain-relevant one such as `.audio` for an audio tool). For compound names, also check bare-noun and word-swap variants.
2. **Software-ecosystem collisions.** Search PyPI, npm, crates.io, GitHub (sort by stars), Homebrew, Linux distros, for the name and near-variants. A tool with the same name in an unrelated space is usually tolerable; a tool with the same name in an *adjacent* space is a hard collision.
3. **Trademark / commercial signals** (when commercial intent exists). USPTO TESS or EUIPO lookup. Skip for purely personal projects.
4. **In-context web search.** Query the name with adjacent-space keywords to surface social-media handles, blog properties, indie projects living below the bare-name search.

Pass criteria (all must hold): no active product or site in adjacent space; no popular GitHub repo using the same name; no package on the ecosystems your project will publish to; no trademark in adjacent space if commercial intent.

Failure protocol: stop. Propose 5–10 alternatives with collision summaries. Once the human picks, update the brief's title and any in-line references to the placeholder name before any file is committed under that name. Renaming pre-commit is cheap; renaming a working project is expensive.

### Step 3 — Initialize git and lay down the directory skeleton

`git init` first if the directory is not already a git repo. The methodology relies on `git status` and `git log` for several invariants (the orchestrator's "files touched" detection, blame-aware reads, the build-gate's surface inference); without a git repo those quietly fall back to broken behavior.

Then write `.gitignore` from a language-appropriate template plus the methodology's own entries:

```gitignore
.DS_Store

# Agentic system runtime state
.claude/scheduled_tasks.lock
.claude/settings.local.json
.claude/projects/
.codex/cache/
.kickoff/
```

Do not gitignore the `.claude/` or `.codex/` *directories* themselves — the skill and agent definitions are committed source. Only runtime state is ignored.

Then create the empty directory shape:

```text
.claude/skills/kickoff/  # SKILL.md plus adjacent resources listed in Step 5
.claude/skills/methodology/
.claude/skills/rule-one/
.claude/skills/learn/
.claude/skills/teach/
.claude/skills/roles/
.claude/skills/sweep/
.claude/skills/sweep-planning/
.claude/skills/sweep-coding/
.claude/skills/demo/
.claude/skills/treatise/
.claude/skills/plain/
.claude/skills/ask/
.claude/skills/refactor/
.claude/skills/discipline/
.claude/skills/mutate/
.claude/skills/docs/
.claude/agents/
.codex/agents/
.agents/skills/        # (the sixteen skill entries here are directory symlinks
                       #  to ../../.claude/skills/<name>, created in Step 5)
briefs/
docs/
lessons/
lessons-archived/
policies/
plan/
```

Plus directories for the project's primary language skeleton (e.g., `src/`, `tests/`, `web/`, etc.).

### Step 4 — Author the top-level files

In this exact order (each feeds the next):

1. **`briefs/BRIEF.md`** — the entry-point brief. Pick the thesis-stub or full-single-document shape from §2b. In both shapes, the catalog itself lives in `AGENTS.md`, not here.

2. **`AGENTS.md`** — top-level guidance. The template's `AGENTS.md` ships with a two-zone structure. Bootstrap consists of:
   - Copying the template's `AGENTS.md` as a whole, including the introductory paragraph that documents the two-zone contract.
   - Leaving the **Methodology Contract** zone (between `<!-- METHODOLOGY_CONTRACT_START -->` and `<!-- METHODOLOGY_CONTRACT_END -->`) verbatim. This contains: methodology briefs list, full policies catalog, universal repo layout, phase work + kickoff skill section, status markers, reading protocol, architectural invariants, activity log contract, universal conventions, glossary.
   - Rewriting the **Project Context** zone (between `<!-- PROJECT_CONTEXT_START -->` and `<!-- PROJECT_CONTEXT_END -->`) for the new project. The Project Context zone uses these sections:
     - `# Project Context` header
     - `## This Repo is <Project>` — canonical spelling, one-sentence thesis, pointer to `briefs/BRIEF.md`.
     - `## Project briefs` — `briefs/` entries specific to this project (initially `BRIEF.md` only).
     - `## Project surfaces` — the deliverable (location, language, seed code description).
     - `## Project conventions` — language, tooling, build-gate command shape.
     - `## Project-specific skills` — any beyond the universal sixteen. Omit if none.

3. **One primary constitution.** `AGENTS.md` is regular, not a symlink; no top-level `CLAUDE.md` file or alias is created. Installed Claude must meet the verified 2.1.290 minimum; absence is ungated. Version and actual instruction loading are distinct observations, and unrelated ancestor/local instructions are preserved.

4. **Structured activity records.** Create empty `log/entries/` and a fresh-project `collaboration/manifest.json` using format `starter.multioperator.v1`, `adopted: true`, zero original log bytes and the SHA256 of empty bytes. Do not copy template history or claim a completed migration for a fresh project. Each later writer appends its own immutable body, sequence and predecessor; the readable log is an ignored projection.

The fresh-project manifest deliberately has no migration `source_commit`. Transfer all generic migration, custody and refusal proofs through `tests/test_multioperator.py`; never copy `tests/test_starter_migration_history.py` or invent provenance to satisfy a donor-local test. Fresh-scaffold qualification executes the travelling tests, not only collection.


5. **`README.md`** — didactic top-level for human readers. Apply the front-door contract in section 2b with project-specific content. If the seed carried a README, keep the user's text and add only the missing orientation, getting-started, essential-map, and documentation-guide material. The README is the human's entry point; AGENTS.md is the agent's.

### Step 5 — Port the universal harness bundle

Copy verbatim, then adapt project names and surface-specific build-gate commands:

- `.claude/skills/kickoff/` in full: `SKILL.md` plus `preflight.md`, `dispatch.md`, `primary.md`, `planning.md`, `implementation.md`, `acceptance.md`, `close.md` and `recovery.md`
- `.claude/skills/methodology/SKILL.md`
- `.claude/skills/rule-one/SKILL.md`
- `.claude/skills/learn/SKILL.md`
- `.claude/skills/teach/SKILL.md`
- `.claude/skills/roles/SKILL.md`
- `.claude/skills/sweep/SKILL.md`
- `.claude/skills/sweep-planning/SKILL.md`
- `.claude/skills/sweep-coding/SKILL.md`
- `.claude/skills/demo/SKILL.md`
- `.claude/skills/treatise/SKILL.md`
- `.claude/skills/plain/SKILL.md`
- `.claude/skills/ask/SKILL.md`
- `.claude/skills/refactor/SKILL.md`
- `.claude/skills/discipline/SKILL.md` with `references/`
- `.claude/skills/mutate/SKILL.md`
- `.claude/skills/docs/SKILL.md`
- `.claude/settings.json`
- `.claude/agents/phase-planner.md`
- `.claude/agents/plan-reviewer.md`
- `.claude/agents/phase-coder.md`
- `.claude/agents/code-critic.md`
- `.claude/agents/strategist.md`
- `.codex/agents/*.toml`
- `.agents/skills/{kickoff,methodology,rule-one,learn,teach,roles,strategist,sweep,sweep-planning,sweep-coding,demo,treatise,plain,ask,refactor,discipline,mutate,docs}` (directory symlinks → `../../.claude/skills/<name>`)

Port Rule One as one atomic methodology unit:

- `.claude/skills/rule-one/SKILL.md`
- `briefs/rule-one-diagnostic-learning.md`
- `.agents/skills/rule-one` (directory symlink → `../../.claude/skills/rule-one`)

The destination may not contain only the skill or only the brief.

Port the self-improvement machinery as the same atomic bundle:

- `briefs/harness-self-improvement.md`
- `policies/lessons.md`
- `bin/lessons` and `bin/check-catalogs`
- `tests/test_lessons.py` and `tests/test_check_catalogs.py`
- empty `lessons/` and `lessons-archived/` directories, each retained by a `.gitkeep`

Do not seed a new project's ledger with the template's lesson entries. Ledger content is project state; only the schema, empty directories, capture loop, and fitness checks transfer.

Port the deterministic orchestration control plane as one atomic bundle:

- `briefs/deterministic-orchestration-control-plane.md` and `policies/orchestration-control-plane.md`
- `bin/kickoff-command-zero`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, `bin/multioperator`, and `bin/normalize-final-newline`
- `lib/agentic_starter/candidate_boundaries.py`, `lib/agentic_starter/kickoff_runbook.py`, `lib/agentic_starter/workflow.py`, `lib/agentic_starter/advisory.py`, and `lib/agentic_starter/log_blocks.py`
- `tests/test_kickoff_control_plane.py` and `tests/test_log_control_plane.py`
- its `kickoff-evidence`, `kickoff-config`, `kickoff-tree-id`, `bin/check`, pre-commit, catalog, and skill integrations

The destination regenerates its own exact command manifest, selector dry-runs, venue set, inert bookkeeping vocabulary, and proof-estate admissions. Copying the template's local values would turn examples into authority.

The executable transfer skills, this manual procedure, its acceptance checklist, the methodology narrative, role-output contracts, catalogs, and contract tests form one propagation boundary. Whenever a universal bundle grows, update every path in the same change; leaving one path stale makes derived repositories depend on which bootstrap procedure happened to run.

Adaptations to make in each:

- Replace `Agentic Coding Starter Template` (and any short-name like `Starter`) with the new project name throughout.
- Replace the template's example surface paths (`example/`, `tests/`) in build-gate command lists with the new project's surfaces. The template's polyglot pattern (lint command + format command + test command) is a template — keep the surfaces that apply, drop the rest, add new ones (e.g., a Rust package, a TypeScript front-end, IaC) as the project requires.
- Replace template-specific brief references with the new project's analogues, or remove them if no analogue exists.
- Keep the **structural elements verbatim**: step numbering, agent invocation order, status-marker semantics, verdict headers (`## Verdict: APPROVED` / `## Verdict: REVISE`), output schemas. These are the contract between the four roles; changing them silently breaks orchestration.

### Step 6 — Port every file under `policies/`

Policies are universal by design. Copy them verbatim; replace any `Agentic Coding Starter Template` references with the new project name. Add new policy files only when the new project genuinely needs a rule the template doesn't have.

### Step 7 — Discover definitions and state

`plan/INDEX.md` is a useful linked index of every actual `plan/phases/<id>.md`, using relative `phases/<id>.md` links and titles alongside project context, cross-cutting concerns and the critical-files map. If no definition exists, state that fact and explain how authorized definitions are created and linked here, rather than inventing work. Point to `plan/events/` as authoritative state and the existing `./bin/multioperator status --root .` and `./bin/multioperator render --root .` commands for derived views. It contains no editable status table. Definitions live under `plan/phases/`; immutable lifecycle events live under `plan/events/`. A generated ignored plan view provides human discovery without a second authority. Rational order keys preserve intended execution order while permanent ids preserve references through insertion. Parent and dependency edges are explicit, not encoded in filenames.

### Step 8 — Write the first phase fully; sketch later real outcomes

Enumerate the major outcomes surfaced by the brief. Write the first slice in full and later outcomes as sketches; do not invent child phases before an authorized consequential boundary. Each has a permanent three-word slug and its own definition:

```yaml
---
id: first-working-slice
title: First working slice
order: "1"
parent: null
depends_on: []
informs: []
---
```

Create one fresh genesis event per definition, naming the actual bootstrap writer, a unique event id, `previous: null`, `from: null`, initial state and truthful reason. Queue the first phase as `next` and later ones as `not-started`; no active claim or product acceptance is fabricated. Starting work later requires actual coordinated custody. Keep the definition and genesis in one qualified commit.

Body sections, in order:

- **Goal** — one paragraph. What the user can do or observe at the end of Phase 1 that they cannot do now.
- **Decomposition** — keep a coherent outcome intact across modules, tests and docs. A consequential decision, independently accepted prerequisite, deployment/migration/human seam or demonstrated coherence limit may justify an operator-approved split. Missing children, surface counts, session length and model reputation do not. If no boundary applies, declare a coherent major phase with no children; otherwise leave child drafting to kickoff at entry.
- **Phase-level acceptance** — concrete, empirical, observable.
- **Brief refs** — links to every brief under `briefs/` that this phase implements.

A child definition has its own permanent id, explicit `parent`, rational order and actual prerequisite ids. A parent is not automatically a prerequisite that must complete before its child; declare the dependencies the child actually needs. Bodies retain Goal, Deliverables, Acceptance and Brief refs. Draft authorized children just in time, using the predecessor's outcomes.

**Phase 2+ at bootstrap.** For every major phase the brief surfaces beyond Phase 1, draft a sketched `plan/phases/<id>.md` at lower fidelity:

- Frontmatter: the same permanent id, title, rational order, parent and dependency/reference shape.
- **Goal** — one paragraph from the brief.
- **Deliverables** — a high-level list (the surfaces this phase will produce). May shift as upstream phases close and ripple their pinned decisions downstream — mechanical edits land in the same session, judgment-level ones surface as named follow-ups.
- **Acceptance** — scaffold-level criteria. Tighten at phase start via `.claude/skills/kickoff/preflight.md` Step 1a; pinned values from upstream phases ripple in automatically.
- **Brief refs** — links to the briefs this phase implements.

**Do not draft sub-phases of Phase 2+ at bootstrap.** Sub-phase decomposition is JIT, one parent at a time. The sketched parent file is enough; children appear only after a consequential boundary is authorized at entry.

If the brief surfaces only Phase 1 (a small, single-phase project), no sketches are required. Its definition/event graph then contains one phase.

### Step 9 — Lay down the project's primary code surface

The template's example is Python. The new project may be Python, TypeScript, Rust, Go, Swift, Kotlin, a polyglot, or pure documentation.

**Decide first whether to adopt the `project/` convention** — isolating the deliverable so that nothing inside it references anything above it. The default for a single-deliverable project is opt-in: the artifact goes under `project/` and the repository-owned toolchain wrappers select it internally. The default for polyglot or multi-deliverable repos is opt-out: deliverable directories live at the repo root as siblings.

Lay down (paths assume `project_isolation` enabled — prefix with `project/`; drop the prefix when disabled):

- The runtime/toolchain version declaration, package-manager file (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, etc.), and lockfile with pinned tooling and minimum dependencies.
- A concise `README.md` for the artifact (self-contained, no `..` references).
- The package directory with empty modules.
- The test directory with one trivial test that passes (so the build gate has something to run on first kickoff).
- A `.gitignore` clause at the repo root for the language's build artifacts.

The repository owns setup, focused/full testing, runtime selection, authoritative gates, and durable full-gate receipts as one bundle. Generate `bin/setup`, `bin/test`, `bin/check`, and `bin/check-receipt` with the universal interface — cwd- and symlink-independent, atomic, and never inferring a runtime from the host `PATH`; add a runtime wrapper such as `bin/python` when appropriate. Back them with the target's version declaration, committed manifest, lockfile, and behavioral tests. A profile that permits an explicit runtime override treats it as authoritative: the override either passes a target-adapted dependency-chain load/run probe or the command fails without fallback. Default and override paths apply identical runtime selection to the probe and the real command. A mutable environment must reject an override that points inside itself, because synchronization may replace that interpreter while selecting it.

`bin/check` preserves `all|report|lint|format|test|policy` and delegates `test` to `bin/test`. Immutable ecosystem modes include `uv --locked --managed-python`, frozen Node installs, Cargo `--locked`, Go `-mod=readonly`, or their equivalent. Make `kickoff`, the canonical agents, AGENTS.md, and phase acceptance use `./bin/test ...` for focused tests and `./bin/check all` for the full claim; callers do not duplicate the command mappings. Every `all` run captures a complete log and terminal metadata under the gitignored `.kickoff/check-all/` tree. A success receipt is bound to the exact candidate and environment fingerprint. The fingerprint is obtained through the repository-selected runtime path and records the implementation, actual version, resolved executable and base-executable identity and file digests, machine, platform, and package-manager version; it never substitutes the receipt helper's runtime or the declared version file. Candidate hashing stays separate and does not absorb a venv or external runtime tree. The pre-push hook reuses the receipt only for a clean current `HEAD`, and fails closed by running the full gate on every miss, descriptor failure, or query error.

Generate the recipient's proof estate only after its tests, gates and hooks exist. Freeze a local baseline with `bin/test-governance inventory`, declare local families and direct applicable-risk proofs, and start an empty witness ledger. Adoption may be complete or bounded with a concrete batch reason/plan and explicitly pending baseline judgments. Preserve completed resets; no whole-estate rewrite, forced retirement or mutation-tool qualification is required. Authoring observed-red evidence applies when tests are created or modified. Runtime reports are diagnostic. Test supervision is separately qualified: it sets no elapsed limit and reports cancelled or unfinished work as incomplete, with the reason. Never copy the template's families, selectors, tiers, risk judgments, timings, receipts or dispositions. Indeterminate changed selection widens to full; full retained tests remain the handoff gate. The pinned environment includes the YAML parser.

Bring the verification capability with the profile catalog, locked setup, native runner supervision, measured runtime fingerprint, selection, ledger replay and role guidance. Adapt the disposable example to the destination's project files and runtime probe. Exercise ordinary setup without an adopted verifier and preserve any locally authorized obligations. Family membership, snapshots, exceptions, pins, claims, retirement decisions and receipts belong to their owners. A transferred recommendation grants no adoption authority.

**A non-Python deliverable makes this a two-runtime contract, not a one-line substitution.** The universal managers under `bin/` and the whole root `tests/` suite are Python, so a TypeScript, Rust, or Go project carries a second, committed governance environment — conventionally `tooling/`: runtime pin, manifest, lockfile, and no source of its own. Everything above then doubles. `bin/setup` provisions both from their lockfiles and probes both before reporting success. `bin/test` routes by path prefix — the deliverable's path to its own runner with the prefix stripped, `tests/...` to pytest — and refuses an invocation that mixes the two rather than guessing. `bin/check` splits `lint` and `format` per runtime while still emitting exactly one `CHECK <mode> PASS` line per mode, the way the policy lane emits one after its sub-gates. Each language gets a helper beside `bin/_python-toolchain` with the same contract — prerequisite check, contract members, an authoritative absolute-path override that never falls back, and a real dependency probe — and each helper takes its own root variable, because a single `project_root` no longer says enough. Pin the package manager in the manifest and invoke it through the launcher that honors the pin, so no caller depends on what happens to be installed. And pin the language version to what the *lint stack* supports rather than to the newest release: a type-checker release its linter has not adopted yet turns the lint gate into a load-time crash, which reads as a broken repository rather than as a version conflict.

### Step 10 — Sanity-check the bootstrap

Check the instruction capability as a whole: root at most 20480 UTF-8 bytes, kickoff entry at most 10240, the hard clauses and waiver intact, four unique ordered zone markers, and concise complete brief/policy/skill/role catalogs. Read the entry and all adjacent resources; verify direct live links and explicit read-before-branch instructions, including recovery and follow-ups, through both canonical and Codex directory paths. Directory transfer preserves relative link depth; update every actual consumer of moved sections. Structural reachability does not prove live loading or adherence. Local Astra authority and template docs pins remain excluded.


Before declaring the bootstrap complete, verify:

- `AGENTS.md` is a regular primary file with no top-level `CLAUDE.md` alias.
- `bin/check-catalogs` accepts the initial definition/event graph with one queued selection and resolves every current-candidate internal Markdown link.
- `log/entries/` is empty, its manifest declares zero imported history, and no flat root log exists.
- `ls .claude/agents/` lists exactly the four canonical role files.
- Each of `.claude/skills/{kickoff,methodology,rule-one,learn,teach,roles,strategist,sweep,sweep-planning,sweep-coding,demo,treatise,plain,ask,refactor,discipline,mutate,docs}/` contains `SKILL.md`, and each corresponding `.agents/skills/<name>` entry is a directory symlink to `../../.claude/skills/<name>`.
- `briefs/rule-one-diagnostic-learning.md` exists alongside the Rule One skill.
- `bin/lessons validate`, `bin/check-catalogs`, and their behavioral tests pass against the empty initial ledger and Phase 1 status table.
- `bin/kickoff-config show` succeeds and `kickoff.yaml` contains valid `role_models`, `role_timeouts`, and `research_budgets` sections.
- `.claude/settings.json` sets `worktree.bgIsolation` to `none`; explicitly requested worktrees remain available.
- `bin/setup` works from outside the repository and provisions only the committed runtime and dependencies, then passes a real deliverable-and-tool dependency-chain probe.
- `bin/test` runs deliverable and universal tooling tests; a focused repo-relative selection runs only that selection.
- `bin/test-governance validate` and `bin/test-governance reassess` pass against a recipient-local frozen baseline, disposition ledger with explicit pending baseline judgments, valid witness receipts, qualified hang supervision, and direct applicable-risk proofs.
- `bin/check test` delegates to `bin/test` before any live venue probe.
- A valid explicit runtime override drives setup, probing, testing, gates, and the runtime wrapper; an invalid or probe-failing override exits nonzero without trying the repository default or an ambient runtime.
- The new `AGENTS.md` catalogs are bidirectionally complete, and every tracked repository-internal Markdown link resolves.
- `plan/phases/<first-id>.md`'s `Brief refs` section lists at least one brief, and each listed brief exists.
- `bin/check all` runs from outside the repository root and passes on the trivial seeded code, including the universal methodology tests.
- A successful full gate leaves a verifiable candidate/environment receipt and complete log; dirty, changed, corrupt, non-`HEAD`, and query-error pre-push cases all run the full gate.
- `bin/kickoff-config preflight`, run last with its receipt written outside the repository, is reported and does not decide completion. It makes real model calls, so it can refuse for reasons the new repository cannot fix; a refusal that names the seeded configuration is the one to settle before the first `kickoff`.

The first `kickoff` selects the initial queued phase, verifies actual custody, appends its in-progress event and then its immutable START entry. If any of those three actions fails, the bootstrap is incomplete — a path mismatch or a missing skill is the typical culprit.

---

## 4. Per-project adaptation axes

The bootstrap is the same shape every time. The variation is in:

| Axis                          | Examples of project-specific choices                          |
| ----------------------------- | ------------------------------------------------------------- |
| **Surfaces**                  | web + back-end + IaC; pure Python lib; mobile + API; docs     |
| **Toolchain implementation**  | repository-owned setup/test/check/runtime bundle using pinned, locked ecosystem commands |
| **Languages in play**         | Python / TS / Rust / Go / Swift / Kotlin / polyglot           |
| **Deployment story**          | AWS / Cloudflare / Vercel / app stores / static / none        |
| **Per-project invariants**    | Cost ceilings; license policy; privacy boundaries; FOSS-only  |
| **Per-project skills**        | Domain-specific workflows on top of `kickoff`                |
| **Kickoff execution config** | Human-editable `kickoff.yaml`: separate model/effort fields, target-local timeout calibration, and per-role research budgets, per the role, timeout, and research-authority policies |

When adapting, edit these files (and only these) to reflect those choices:

- `AGENTS.md` — reflects all of them.
- `plan/INDEX.md` Cross-Cutting Concerns — duplicates the invariants from `AGENTS.md`.
- `bin/setup`, `bin/test`, `bin/check`, `bin/check-receipt`, runtime wrapper, version declaration, manifest, lockfile, and their behavioral tests — one atomic implementation.
- `.claude/skills/kickoff/` in full: `SKILL.md` plus `preflight.md`, `dispatch.md`, `primary.md`, `planning.md`, `implementation.md`, `acceptance.md`, `close.md` and `recovery.md` and the four canonical agents — call the canonical focused/full mappings.
- `bin/kickoff-tree-id`, `bin/kickoff-evidence`, and `policies/orchestration-evidence.md` — preserve candidate-bound review, revision packets, implementation-final-gate evidence, and the separate post-bookkeeping handoff gate.

Anything else that needs to change probably indicates a bootstrap deviation that should be questioned, not normalized.

---

## 5. Common pitfalls

These bite every bootstrap; flag them before they happen.

- **Status markers in two places.** Phase lifecycle and custody fold from `plan/events/`; definitions and human views never duplicate state. Definition metadata has permanent id, title, rational order, parent, dependencies and informed phases, never status or owner.
- **Document drift.** `AGENTS.md`'s catalogs must be bidirectionally complete, and current-candidate internal Markdown links must resolve. Catalog membership alone does not prove that links inside transferred documents survived adaptation.
- **`AGENTS.md` as a real file instead of a symlink.** A duplicate file drifts. Make it a symlink and verify with `readlink`.
- **Reusing template-specific invariants.** "The example Python project must lint clean" is a template rule. Don't carry it into a project that has no Python.
- **Filling in Phase 2+ at bootstrap.** Tempting and wrong. Phase 1 reality is the input to Phase 2's design.
- **Agent name drift.** The four canonical roles must be named exactly `phase-planner`, `plan-reviewer`, `phase-coder`, `code-critic`. `kickoff` invokes them by name. A typo silently breaks the orchestrator's ability to delegate.
- **Editing `log/entries/` by hand.** History is owned by `kickoff`. If a phase pauses mid-way, `kickoff` writes the pause-reason END block; do not retroactively edit prior entries.
- **Skipping the brief.** The bootstrap assumes a brief exists. Bootstrapping into an empty `briefs/` produces scaffolding for a project nobody has decided yet — the orchestrator will plan against air.

---

## 6. Acceptance — "the new repo is ready for `kickoff`"

Bootstrap is complete when **all** of the following hold:

```text
[ ] Project name confirmed; brand check passed (if commercially relevant)
[ ] `git rev-parse --is-inside-work-tree` returns true
[ ] `.gitignore` exists with language-appropriate entries plus the agentic
    runtime-state ignores
[ ] briefs/BRIEF.md exists in one of the two valid shapes (thesis-stub or
    full-spec-with-thesis-preamble) and references the catalog in AGENTS.md
[ ] AGENTS.md exists with all required sections (§3.4 above)
[ ] AGENTS.md is regular and no top-level CLAUDE.md alias exists
[ ] log/entries/ is empty; the new-project manifest declares zero imported history
[ ] plan/INDEX.md links every actual definition and carries context, never status;
    it points to authoritative events and existing status/render commands.
    Definitions/events enumerate the actual
    major outcomes, permanent ids, rational order and one initial queued phase
[ ] plan/phases/<first-id>.md exists in full with permanent-id metadata,
    Goal / Decomposition / Acceptance / Brief refs sections
[ ] plan/phases/<id>.md exists for every major phase N≥2 the brief surfaces,
    sketched to general specificity (frontmatter + Goal + high-level
    Deliverables + scaffold Acceptance + Brief refs). If the brief surfaces
    only Phase 1, no sketches are required.
[ ] Only the in-flight major phase has sub-phase files drafted, and only as
    many as `.claude/skills/kickoff/preflight.md` Step 1a and `.claude/skills/kickoff/close.md` Step 9a have produced so far. At bootstrap there are no child files. Authorized children are JIT; coherent major phases need none.
[ ] The complete .claude/skills/kickoff/ directory exists, entry and all resources, adapted for this project’s
    surfaces and build gates
[ ] .claude/skills/methodology/SKILL.md exists (verbatim from template)
[ ] .claude/skills/rule-one/SKILL.md exists (verbatim from template)
[ ] briefs/rule-one-diagnostic-learning.md exists and is compatible with the
    Rule One skill
[ ] .claude/skills/learn/SKILL.md exists (verbatim from template)
[ ] .claude/skills/teach/SKILL.md exists (verbatim from template)
[ ] .claude/skills/roles/SKILL.md exists (verbatim from template)
[ ] .claude/skills/strategist/SKILL.md exists (verbatim from template)
[ ] .claude/skills/sweep/SKILL.md exists (verbatim from template)
[ ] .claude/skills/sweep-planning/SKILL.md exists (verbatim from template)
[ ] .claude/skills/sweep-coding/SKILL.md exists (verbatim from template)
[ ] .claude/skills/demo/SKILL.md exists (verbatim from template)
[ ] .claude/skills/treatise/SKILL.md exists (verbatim from template)
[ ] .claude/skills/plain/SKILL.md exists (verbatim from template)
[ ] .claude/skills/ask/SKILL.md exists (verbatim from template)
[ ] .claude/skills/refactor/SKILL.md exists (verbatim from template)
[ ] .claude/skills/discipline/SKILL.md and references/ exist (verbatim from template)
[ ] .claude/skills/mutate/SKILL.md exists (verbatim from template)
[ ] .claude/skills/docs/SKILL.md exists with its mirror and recipient-adapted manual/tooling
[ ] .claude/skills/stamp/ does NOT exist (starter-only meta-skill)
[ ] .claude/agents/{phase-planner,plan-reviewer,phase-coder,code-critic,strategist}.md
    exist, adapted for this project
[ ] .codex/agents/*.toml mirrors exist
[ ] .agents/skills/{kickoff,methodology,rule-one,learn,teach,roles,strategist,sweep,sweep-planning,sweep-coding,demo,treatise,plain,ask,refactor,discipline,mutate,docs} exist as directory
    symlinks to ../../.claude/skills/<name> (the canonical skill directory)
[ ] .agents/skills/stamp does NOT exist (starter-only, must not propagate)
[ ] .claude/settings.json sets worktree.bgIsolation to none while explicit
    worktrees remain available
[ ] bin/kickoff-config is executable; kickoff.yaml validates all three sections; scoped updates
    preserve human comments and `extensions` data; `.kickoff/` is gitignored
[ ] bin/kickoff-tree-id, bin/kickoff-evidence, and bin/kickoff-command-zero are
    executable; full-tree/product identity, immutable command admission,
    configuration-bound preflight receipts, and run-scoped evidence tests pass
[ ] bin/lessons and bin/check-catalogs are executable; a .gitkeep exists in
    each of lessons/, lessons-archived/, user-actions/, user-actions-archived/,
    and plan/strategy/, and none of them carries an entry copied from the
    template; ledger, document-link, and phase-lifecycle fitness tests pass
[ ] Every executable bin/check requires is present and executable. Read the
    names from the `for evidence_executable in` list in the new repo's own
    bin/check; the list grows with the template, so a copy of it here would
    fall behind. bin/check fails closed on the first one missing, before any
    gate runs — this is the fastest way to catch an incomplete transfer
[ ] lib/agentic_starter/ exists (the telemetry, dashboard, plan-artifact, and
    test-governance managers import it); reports/execution/ carries
    index.html, index-data.js, and assets/ and no dated directory, no
    EXECUTION_LOG.jsonl was copied, and
    bin/check-execution-dashboards reports 0 phases against the fresh archive
[ ] bin/check-harness-parity passes: one .agents/skills mirror per canonical
    skill, no orphans, one .codex/agents/*.toml per canonical role
[ ] policies/anonymize-log-references.md, bin/check-anonymization.sh, and
    tests/test_methodology_toolchain_contract.py do NOT exist, and no file in
    the new repo links to them; the adapted files no longer name them —
    AGENTS.md's Hard rules (rule 3 is gone) and Policies catalog,
    bin/README.md, bin/check, tests/test_check.py, .gitignore and the code
    critic. A prose mention in a universal skill, brief or policy travels as
    written
[ ] bin/setup, bin/test, bin/check, bin/check-receipt, bin/test-governance,
    bin/mutate, bin/install-hooks, and bin/check-hooks-installed are executable;
    the language runtime wrapper exists when applicable; .githooks/pre-push
    reuses only an exact verified receipt and otherwise calls bin/check; hook
    installation remains explicit and opt-in, with the opt-in-aware liveness
    witness in the check policy lane
[ ] Runtime version metadata, package manifest, and lockfile form a complete
    language profile; no workflow assumes a versioned runtime binary on PATH;
    setup, test, check, and the runtime wrapper route correctly through both
    single-hop and chained launch symlinks
[ ] For a non-Python deliverable: tooling/ carries a committed governance
    environment; bin/setup provisions and probes both runtimes; bin/test routes
    by path prefix and refuses an invocation spanning both suites; bin/check
    splits lint and format per runtime while still emitting one
    CHECK <mode> PASS line per mode; every language version pin sits inside the
    range its lint and type tooling support, with the constraint written down
[ ] tests/test_toolchain_entrypoints.py, tests/test_check.py,
    tests/test_check_receipt.py,
    tests/test_install_hooks.py, tests/test_check_hooks_installed.py,
    tests/test_kickoff_config.py,
    tests/test_kickoff_tree_id.py, tests/test_kickoff_evidence.py,
    tests/test_lessons.py, tests/test_check_catalogs.py,
    tests/test_treatise.py, tests/test_new_name.py, tests/test_multioperator.py,
    tests/test_shell_syntax.py,
    tests/test_toolchain_callers.py, tests/test_mirror_parity.py,
    tests/test_research_authority.py, tests/test_execution_telemetry.py, and
    tests/test_execution_dashboard.py, tests/test_test_governance.py,
    tests/test_verification.py with its synthetic fixtures, and
    tests/test_pre_commit.py pass through bin/test, with tests/test_mutation.py
    when the project keeps the Python mutation profile
[ ] tests/proof-estate.yaml and reports/test-governance/ contain only this
    project's inventory and evidence; bin/test-governance validate passes;
    every seeded proof is retained, and the witness ledger holds only this
    project's receipts
[ ] Every file in policies/ from the template exists, with project-name
    references updated
[ ] No template-specific skills, briefs, or example code remain in the new
    repo (no example/, no .claude/skills/stamp/)
[ ] ./bin/check all runs from outside the repo and passes on the seeded code
[ ] When concrete product phases were drafted (seed brief, interview, or cold
    retrofit) and strategist.auto_after_kickoff is true, the automatic
    initial-plan strategist pass runs after the initial commit, seeds
    plan/strategy/, and commits any bounded plan refinements locally without
    requiring a manual strategist invocation
[ ] First `kickoff` invocation (`/kickoff` in Claude Code; `$kickoff` in Codex)
    selects the initial queued phase, verifies its claim, appends its in-progress
    event and immutable START entry
```

The last item is the operational test. Until it passes, the bootstrap is not done.

---

## 7. Pointers

- **The template (this repo) is itself the canonical donor.** Future versions of the bootstrap procedure should be updated *in the template first*, then propagated to derived projects' copies of `agentic-bootstrap.md` on next opportunity.
- **The methodology** is documented in [`methodology.md`](methodology.md) (sibling brief, copied verbatim into every derived project).
- **The cross-harness contract** is one canonical home per skill and role definition, with thin pointers from every other harness and a parity check that rejects a missing, copied, or orphaned mirror. Adding a third or fourth harness follows that contract rather than forking the definitions.


## Candidate declaration transfer

The candidate boundary transfers atomically: `candidate-partition.yaml`, `bin/check-candidate-partition`, `lib/agentic_starter/candidate_boundaries.py`, candidate/evidence managers, the staged hook, gate inventory, and their behavioral fixtures. Generate the recipient's explicit active inventory and retain only its approved bookkeeping exclusions; never copy the donor's path judgments. The declaration remains active, unclassified tracked files refuse, unclassified nonignored untracked files remain included, and complete-tree delivery receipts remain mandatory. Verify the staged checker by actually tripping it in an isolated fixture. The tiny supported YAML subset and pattern syntax are defined in `policies/orchestration-evidence.md`.

Workflow runtime transfer includes `lib/agentic_starter/workflow.py` and `lib/agentic_starter/advisory.py` with the configuration, evidence tools and behavioral fixtures. Recipient model/backend restrictions remain recipient-owned.


### Compiled-output ownership at bootstrap

For Rust, locked dependencies alone do not bind output to a checkout. The generated helper resolves the physical checkout and project, uses local project output by default, and namespaces an ambient target base per checkout. All Cargo probes and gates reuse the same selected output; reentry, outside-cwd invocation and symlink aliases do not create another identity. Retain incremental output and shared cache bytes. Two controlled good/bad copies under one base must retain their own verdicts in both orders; the test must catch removal of isolation. This is output ownership, not a general compiler-environment audit.

## Justified gate inheritance

A bootstrap carries checks for its adopted contracts, not an unexplained donor test count. Universal methodology gates protect the shipped evidence, authority, metadata and delivery machinery. Language/product gates protect the receiving deliverable; capability-specific checks require that declared capability and complete dependency closure. Template-only history, anonymization and proof judgments do not travel. The receiving owner records failure mode, oracle, overlap, benefit/cost and any uncertainty, and executes the applicable portable proofs in a new-history fixture. Independent tests run concurrently by default, with bounded nested work and explicit serial reasons. Python governance tooling includes locked pytest-xdist; the supervisor and outcome/cleanup semantics stay intact.


### Optional cross-harness coordination at bootstrap

As of 2026-11-07, carry the generic launch/communication preference with role-model/role policies, invocation guidance and kickoff entry/preflight/dispatch. Prefer an available supported cross-harness surface; retain direct native/watched-CLI execution when unavailable. Discover and qualify the receiver's actual capabilities without copying donor service state, identities, credentials, access or qualification claims. Neither stamping nor transfer installs or requires an integration, changes authority or relaxes the existing execution contract.


### Source-release provenance

As of 2026-11-07, a bootstrap or methodology transfer records the exact donor revision and verified declared release/tag when available. The plan records proposed provenance; the actual completion record states what was applied and qualified. Keep partial capability imports distinct from a whole-methodology baseline, preserve prior provenance and local adaptations, and report unknown/unversioned sources honestly. Starter's version number, release policy and tags do not become the recipient product's version or release authority.
