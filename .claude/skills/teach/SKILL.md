---
name: teach
description: >-
  Explore another repository to assess what techniques, patterns, or
  template content from THIS starter should be applied to it. Produces a
  structured plan ranked by generality, awaits user approval, then applies
  approved changes to the target repo. Use to push template improvements
  outward to projects that were stamped from an older version, or to
  retrofit an existing project with the agentic methodology. Invoke as
  /teach <target-dir> [<desc>] in Claude Code or $teach <target-dir> [<desc>]
  in Codex.
argument-hint: "<target-dir> [<desc>]"
last-reviewed: 2026-11-07
---

# Teach — Apply patterns from this repo to another repo

This skill is **universal**. It runs inside an existing source project, including a non-template project supplying a selected capability. It treats *this* repository (whichever one invokes the skill) as the source of patterns and `<target-dir>` as the destination. The user approves a plan before any change is made to the target.

The pipeline is the same three-stage shape as `learn` (structural analysis → semantic identification → translation), inverted: we read both repos but only write to the target. Updates use a Copier-style discipline — the target's customizations are preserved by default; files that exist verbatim in the target may be overwritten; conflicts are surfaced for the user.

`teach` is **improvement-only**. It never replaces target content with source content that is less elaborated, less specialized, or less capable than what the target already has. When the target has surpassed the source in some area — a richer skill body, a custom step in `kickoff`, a more detailed policy — that area is surfaced as a candidate for a future `learn` invocation in the reverse direction, not pulled backward. The bar for any proposed change is *strict improvement to the target*; everything else is preserved or noted as a reverse-direction `learn` candidate.

This repo is **read-only** for the entire skill. We never modify the teaching repo while teaching.

## When `teach` makes sense versus `stamp`

- **`stamp`** (available only in the starter template) stamps out a *brand-new* project from the template. Use when the target directory is empty or doesn't exist.
- **`teach`** retrofits or upgrades an *existing* project. Use when the target already has work in it — either a previously stamped project that has fallen behind, or a project that didn't start from the template but wants to adopt parts of the methodology, or a project that should adopt a particular pattern this repo has evolved.

If the target is empty or doesn't exist, refuse and suggest the `stamp` skill instead: `/stamp` in Claude Code or `$stamp` in Codex. The donor may be any existing source project for capability learning; whole-methodology transfer additionally requires a qualified adopted donor. `stamp` creates new projects from the template; `teach` retrofits existing ones.

## Parse arguments

Raw arguments: `$ARGUMENTS`

- `<target-dir>` — the directory to teach. May be absolute, tilde-expanded, or relative to the CWD. Must exist and have content.
- `<desc>` (optional) — narrows intent ("just bring the policies up to date", "add the kickoff skill", "modernize the four agents"). When absent, do the broader assessment with **generality preference enabled**.

If `<target-dir>` is missing or is an empty/non-existent directory, refuse with `Usage: /teach <target-dir> [<desc>] (Claude Code) or $teach <target-dir> [<desc>] (Codex)` (and, if non-existent, suggest the `stamp` skill instead) and exit.

## Transfer direction and route preflight

As of 2026-11-07, `teach <recipient>` invoked in the donor and `learn <donor>` invoked in the recipient are dual entrypoints to the same transfer. The donor is always read-only; only the recipient receives approved changes. This holds both when the template supplies methodology and when another project supplies a capability to the template. The invocation label never changes eligibility, approval, preservation, checks or resulting recipient bytes. Apply recipient publication rules, including Starter-only anonymization when Starter receives content.

Read [the shared transfer runbook](../../../policies/multi-operator-migration.md#9-symmetric-transfer-and-existing-product-retrofit) before assessment. Select `--intent methodology` for a whole-methodology transfer, or `--intent capability` for selected patterns/capabilities. Run the available qualified `bin/multioperator transfer-preflight --entry teach|learn --intent <intent> --donor <source> --recipient <destination>` with the same absolute source/destination from either invocation. A receiver without installed tools uses the donor's executable; an ordinary capability donor need not contain that executable or have adopted Starter. If neither checkout supplies the detector, perform the same documented read-only checks and report that executable detection is unavailable; never invent an adoption marker to obtain a route.

- Whole-methodology transfer requires a qualified adopted donor with the complete selected portable contracts. Independently verify its exact candidate and actual adoption, not just its declaration. A canonical legacy receiver selects `migration-rehearsal`; a recognized existing code project without methodology history selects `retrofit-rehearsal`; an adopted receiver selects `maintenance`.
- Capability learning accepts a nonempty ordinary source (including a documentation-only source), an existing non-adopted code source or a canonical legacy source and selects `capability-learning`. Absence of Starter's roles, policies, configuration or adoption records in that source is expected. Assess the selected capability and dependency closure rather than demanding unrelated donor scaffolding. It does not authorize structural adoption or lifecycle conversion.
- Unknown, conflicting, malformed and partial layouts, overlapping checkouts and unresolved rehearsals refuse. Explain the exact missing property and retain the refusal. A refusal is never repaired by synthesizing historical INDEX/LOG files, accepted phase events or adoption declarations.
- Verify receiving ownership, attribution of dirty work and terminal phase/review/native boundaries. Assessment may inspect a known dirty receiver read-only, but application waits for explicit settlement under its current authority. Preserve unique work, raw evidence, consumed budgets, language/runtime, package metadata and historical content. Neither invocation may overwrite or silently stash work.
- For adopted maintenance validate regular primary `AGENTS.md` with no top-level `CLAUDE.md` file or symlink, canonical roles and skills/resources, the Rule One skill/brief pair, valid `kickoff.yaml` through `bin/kickoff-config show`, complete dependency-bearing wrappers/evidence/proofs, catalogs and `multioperator validate`. Apply exactly the same checks regardless of which side invoked the transfer. Legacy migration and retrofit do not require the future recipient scaffold before assessment.

All routes use the ordinary Stage 3 concrete recipient plan, Stage 4 operator approval and Stage 5 primary application. Invocation authorizes assessment only. Present the same selected bundle, conflicts, preservation, stale sweep, applicability decisions, actual validation and delivery in either direction. No independent review is added. Retrofit uses the committed-source recipe and prospective records described in the shared runbook, then completes the approved recipient-local bundle. Rehearsal, actual adoption, runtime instruction loading and human acceptance remain separate facts. No hook installation, access grant or review-budget reset is inferred. Installed Claude requires the shared version check (absent is ungated); version success is not instruction-loading evidence.

## Primary one-shot ownership and scope

The invoking primary performs the complete methodology transfer: assessment, selection, adaptation, implementation, self-inspection, required checks, commit and fast-forward push. No delegated planning/coding, independent review/critique, or phase-role loop. This standing route applies across harnesses and model tiers, per `policies/review-lanes.md`.

One-shot ownership settles who does the work, not whether the operator approves it. Invoking this skill authorizes the assessment; only the operator's approval of the concrete Stage 3 plan authorizes writes. A scope named in `<desc>` narrows what is assessed and is not advance approval of the plan. Approval covers that plan for this run only; it does not carry to another repository or a later invocation. If the operator requested only an assessment or plan, deliver that artifact and do not apply it. Specific delivery restrictions remain binding.

Once the plan is approved, the primary has commit and push authority for the approved changes in every affected repository, after the checks its changes could break pass and one full gate qualifies the push. Preserve read-only source/donor boundaries, target-specific rules, safe staging, anonymization and custody. A dirty or ambiguous target is not permission to overwrite another session's work.

## Plan-mode lifecycle (Stages 1–4)

Stages 1, 2, and 3 are read-only against both repos; Stage 4 surfaces the plan to the user; Stage 5 is the only stage that writes. This maps onto the harness's plan-mode contract — enter at the start of Stage 1, exit at Stage 4.

- **If the current harness exposes an `EnterPlanMode`-like tool** (Claude Code does today; Codex does not yet — see [openai/codex#11180](https://github.com/openai/codex/issues/11180)), **call it now** before starting Stage 1. The harness then enforces no-write through Stages 1–3; the bespoke "do not write to the target" rule below becomes belt-and-braces.
- **If the harness does not expose programmatic plan-mode entry**, proceed without calling anything — the bespoke read-only discipline through Stages 1–3 carries the contract. The user may have entered plan mode interactively (Codex CLI's `/plan`; the Codex desktop app's plan mode); that's fine and orthogonal to this skill.
- **At Stage 4**, if you entered plan mode in Stage 1 (or detected the user did so interactively and the harness exposes `ExitPlanMode`), place the Stage 3 plan body where the harness's plan-mode contract specifies — Claude Code names a plan file to write; other harnesses may differ — and then call `ExitPlanMode`. That plan body is the content the harness surfaces for approval. The user's accept / revise / reject from the plan-mode UI is the Stage 4 approval signal. If `ExitPlanMode` is not available, fall back to the free-text approval described in Stage 4.
- **When the operator is away or the run is unattended**, raise no blocking dialog. Stay read-only, write the Stage 3 plan to a parked artifact outside both repositories, report where it is, and stop. The plan is approved when the operator returns, never by default.
- **Stage 5 (Apply) always runs outside plan mode.** Either the harness has handed control back after `ExitPlanMode`, or no plan mode was entered. Either way, edits to the target are permitted only after the user has approved.

The skill's bespoke Stage 3 plan template stays the canonical plan body in both paths. Plan mode is a harness affordance layered on top, not a replacement for the structured plan.

## Stage 1 — Explore (read-only)

Build a structural map of the target. Mirror Stage 1 of `learn`, but from the opposite vantage:

1. **Top-level inventory.** `ls -la <target-dir>`. Note root files (READMEs, the actual constitution, language metadata) and directory shape.
2. **Methodology surfaces.** Check for `briefs/`, `policies/`, `plan/`, `LOG.md`, `.claude/`, `.codex/`. Their absence vs. partial presence vs. divergent presence is the first signal.

   **Mini-method target.** If the target's `AGENTS.md` carries the `<!-- mini-method: agentic-coding-starter -->` marker (see `briefs/mini-method.md`), classify the run as a **graduation**, not divergence: `briefs/`, `policies/`, `docs/`, and `bin/` transfer as they stand; the `briefs/README.md` and `policies/README.md` catalogs fold into the new `AGENTS.md`'s catalogs while `docs/README.md` and `bin/README.md` remain the catalog files the full methodology also uses; the mini `AGENTS.md` is replaced wholesale by the two-zone form, carrying its "Project" paragraph into the Project Context zone; and the absence of `plan/`, `LOG.md`, the ledgers, roles, skills, and gates is absent-by-design — every one of them is an ordinary Tier-1/Tier-2 addition, not a drift finding.
3. **What the target already has from the template.** If any file in the target matches (by name and content shape) a file in this starter, mark it as "in sync," "diverged," or "absent." This is the structural diff that drives the plan.
4. **What the target has that the starter doesn't.** Custom skills, custom agents, project-specific briefs and policies, domain conventions. **These are the target's specializations.** Treat them as load-bearing: never propose to remove or flatten them.
5. **Rule One pair.** Inspect the target for both its Rule One skill and its diagnostic-learning brief. Classify the pair as absent, complete, incomplete, or divergent. If either member exists, assess both together; never propose a standalone skill or standalone brief transfer.
6. **Phase plan shape.** If the target has a `plan/INDEX.md`, read it. Inspect canonical state and current owner/claim evidence; a queued selection is not proof of active custody.
7. **Repository-owned toolchain contract.** Inspect the target's `bin/setup`, `bin/test`, `bin/check`, any runtime wrapper, runtime-version file, language metadata, lockfile, behavioral tests, hooks, and workflow callers as one bundle. The apply step preserves the target's primary language, supported runtime range, selected default runtime, package manager, dependencies, and lock resolution; it never imports Starter's Python values as defaults. Inspect whether any explicit runtime override is authoritative and whether selection is proven with a target-specific dependency-chain load/run probe. Inventory dependency-bearing operational callers, generated commands, tracked hooks, and active instructions; verify format coverage includes staged, unstaged, and nonignored untracked candidates; and identify hot loops, mutation surveys, and detached processes that must resolve the selected interpreter once.
   **Gate prerequisites outside the tree.** A transfer ends in the target's full gate, so anything that gate needs from outside the repository is a precondition of the transfer: an external executable selected through the environment, a service, a device, a credential. Run or read the target's gate far enough to list them, and put a missing one in the plan, where it can be settled before anything is written.
8. **Active work signals.** Read the target's named current activity records and ownership evidence. A phase in `🚧` is a clear "do not stomp" signal — the teaching apply step waits for that phase or limits itself to additive, non-conflicting changes.
9. **Kickoff configuration contract.** Inspect `kickoff.yaml`, `bin/kickoff-config`, `tests/test_kickoff_config.py`, the role, timeout, and research-authority policies, `roles`, `.claude/skills/kickoff/preflight.md` Steps 0a–0c and `.claude/skills/kickoff/dispatch.md` and invocation call sites, `.gitignore`, and the invocation brief as one bundle. Note target model, timeout, and research-budget values; comments; `extensions` data; and local `.kickoff/` telemetry as preservation-only state. Never read or transfer raw telemetry. Research resources are allow-by-default; do not invent a global MCP-server or plugin denylist, and do not assume any named server exists.
10. **Candidate-bound orchestration evidence.** Inspect the target's candidate identity, evidence schemas, role JSON blocks, revision packets, focused/final verification split, watcher protocol outcomes, docs, and tests as one atomic bundle. Preserve project-defined risk tags and assurance additions; never read or transfer run-scoped evidence.

11. **Mechanical parity-heal scan.** Walk the target's cross-harness parity surfaces and detect every shape that has *one canonical correct form and no judgment call*. These are auto-healable independent of whatever else this teach pass is carrying. **Always run this scan, regardless of `<desc>` scope.** The catalog of mechanical violations is:

   - **Constitution layout.** A regular primary `AGENTS.md` with no top-level `CLAUDE.md` is the adopted contract. A legacy target with a real CLAUDE constitution or conflicting bodies needs the explicit receiving-owner migration route above, not a parity heal that removes or aliases its files. Never replace a regular constitution with a symlink or silently reverse an adopted target.
   - **`.agents/skills/<name>` in the broken file-symlink shape, or a non-symlink directory.** Codex's native skill loader does not follow file-level symlinks inside a skill dir ([openai/codex#11314](https://github.com/openai/codex/issues/11314)), so the file-level shape (`<target>/.agents/skills/<name>/SKILL.md` as a file symlink) is silently invisible to Codex. A non-symlink directory at `<target>/.agents/skills/<name>` is the buggy output of the Codex desktop "import settings" prompt — those mechanical search/replace bugs always need cleanup. The starter-only `stamp` skill must never appear here. Heal: for each universal skill that exists at `<target>/.claude/skills/<name>/`, `rm -rf <target>/.agents/skills/<name> && mkdir -p <target>/.agents/skills && ln -s ../../.claude/skills/<name> <target>/.agents/skills/<name>`. Also `rm -rf <target>/.agents/skills/stamp` if present.
   - **`.codex/agents/<role>.toml` missing.** For every `<target>/.claude/agents/<role>.md`, the `.toml` peer must exist as a thin wrapper (description + developer_instructions pointing back to the .md). Heal: generate the thin wrapper TOML when missing. Do **not** auto-overwrite an existing inline-full-body TOML — that's a parity violation but might encode target-specific overrides; surface as DECIDE.
   - **Missing or divergent background-isolation default.** If the source carries `.claude/settings.json` with `worktree.bgIsolation: none` and the target lacks that setting, add or merge it while preserving every target-owned key. If the target explicitly selects another value, classify it DECIDE rather than overwriting intent. This default prevents implicit background-agent worktrees; it never removes the operator's ability to request an explicit worktree.

   For each detected violation, classify as **AUTO** (mechanical, one correct shape, heal it) or **DECIDE** (intent is ambiguous, surface to user). Capture both classifications for Stage 3.

12. **Lessons ledger.** Check for `<target>/lessons/` and `<target>/lessons-archived/` (the ledger contract in `policies/lessons.md`). Two findings matter: (a) the ledger is **absent** — the target predates the lessons contract; its adoption is a stale-sweep bullet below; (b) the ledger holds **unharvested `scope: methodology` candidates** — pre-digested learnings destined for this starter that no `learn` pass has collected yet. List them (slug + one-line title only) for Stage 3's "Patterns to feed back via `learn`" section. Never transfer or resolve the target's `scope: local` entries — those are target state.

Output of Stage 1 is internal. The user sees Stage 3's plan.

## Stage 2 — Assess (categorize and tier)

When a transferable skill is a thin wrapper around a policy or brief, read the owning authority in full before classifying or adapting it. The wrapper alone is not the behavior being taught.

For each file or pattern in *this* starter, evaluate against the target. Use the same two-axis classification as `learn`:

### Transfer mode

For each candidate file or pattern, compare bidirectionally: starter → target *and* target → starter. The improvement-only rule means the source's version must be strictly better than the target's for any change to be proposed; otherwise the divergence either stays untouched or flips into the "Surface for `learn`" bucket.

- **Verbatim** — copy from this starter into the target with name substitution (`Agentic Coding Starter Template` → target project name). Use only when the target lacks the file entirely. Example: a policy file the target does not have.
- **Shape-only** — bring the structure but write project-specific content. Use only when the target lacks the file entirely. Example: `briefs/BRIEF.md` shape with the target's actual thesis (rare in `teach`; `stamp` already does this for new projects).
- **Update-in-place** — propose only when the starter's version is **strictly an improvement** over the target's: it has every meaningful section, step, example, or rule the target's version has, plus genuine additions; no regressions; no loss of target-specific elaboration. If the target's version is more elaborated, more specialized, or has features the starter's lacks (extra steps, project-specific examples, richer error handling, deeper structure), do **not** propose an update; flip to "Surface for `learn`" instead. When in doubt, prefer non-action.
- **Surface for `learn`** — the target has innovations the *source* lacks. Name them in the plan as candidates for a future `learn` invocation against this target. No file change in either repo during `teach`. Examples: a custom orchestrator step, a richer agent body, a policy this starter does not have.
- **Inspiration** — surface in the plan as a written suggestion to the target's owner, not a file change. Different from "Surface for `learn`": Inspiration is a nudge to the *target's* owner to consider doing something new; Surface for `learn` is a nudge to the *source's* maintainer to consider adopting what the target has.
- **Out of scope** — donor-specific (starter-specific meta-skills like `stamp`, the template's `example/` project, any policy explicitly marked starter-only — currently `policies/anonymize-log-references.md` — and its enforcement tooling `bin/check-anonymization.sh` plus `bin/anonymization-denylist.local.example`). Do not transfer.
- **Conflicts** — would override target customizations *and* the source's version isn't a strict improvement; surfaces a choice for the user. If the source's version were a strict improvement, it would be "Update-in-place" instead.

### Generality tier

Same tiers as `learn`:

- **Tier 1 — Methodology-level.** The four canonical agents, the orchestrator skill, the briefs/policies/plan triplet, the LOG.md contract, and Rule One's skill-plus-diagnostic-brief pair.
- **Tier 2 — Universal template content.** Every file under `policies/` (including both role policies and orchestration evidence), the universal briefs, `.claude/settings.json`, `bin/kickoff-config`, `bin/kickoff-tree-id`, `bin/kickoff-evidence`, `bin/check-receipt`, human-editable `kickoff.yaml` schema and seed defaults, and cross-harness symlink conventions. The mechanics are universal; target values, comments, extensions, telemetry, and run evidence are not.
- **Tier 3 — Language/platform specializations.** Build-gate command lists for the target's language.
- **Tier 4 — Domain specializations.** Only if a domain-specific extension lives in this starter (uncommon; this template aims to stay general).

### Selection rule

Same as `learn`:

- **No `<desc>` given**: select from Tier 1, then Tier 2. Only offer Tier 3 if those have less than three actionable items.
- **`<desc>` given**: use it to narrow.

### Stale-in-light-of-teaching sweep

Adding a new policy, brief, or skill to a target rarely lands in isolation. The teaching makes parts of the *existing* target stale — files that pre-dated the new content and used a shape, name, path, or convention the new content now supersedes. **Identifying and migrating those stale items is part of `teach`'s acceptance, not a follow-up task.**

For each proposed addition or update, ask:

- **Catalog drift.** Does the target's `AGENTS.md` carry a briefs catalog, policies catalog, or critical-files map? Every new brief, policy, or anchor file added by this teach pass must be indexed there. Missing catalogs (target lacks them entirely) → add the catalog as part of the apply, not as a follow-up.
- **Convention drift.** Does the new content (typically a policy) establish a richer shape than the target's pre-existing files of the same kind? Common cases: a new `user-actions.md` policy that formalizes a richer shape than the target's existing user-action queue; a new `phase-status.md` policy that the target's existing `plan/INDEX.md` doesn't yet enforce. Migrate the target's file to the new shape *as part of the apply* when the migration is mechanical (header text, section structure, file format); surface for user decision when the migration would touch live content.
- **Description drift.** Does the target's `AGENTS.md` (or any other top-level doc) describe behavior the new policy now codifies more thoroughly? Augment the existing description to point at the new policy and pick up its richer conventions. Do not duplicate the policy body — link to it.
- **Cross-reference drift.** Does the target's `plan/INDEX.md` "Critical-Files Map" (or equivalent) reference policies and briefs? Every new universal policy and brief added by this teach pass should appear there.
- **Naming drift.** Does the target use a name or path the new content replaces? Update every call site.
- **Phase-roadmap drift.** Does the target's `plan/INDEX.md` show every major phase the target's brief surfaces, each with a corresponding `plan/phases/<id>.md` sketch (per [`policies/phase-ripple.md`](../../../policies/phase-ripple.md) and [`briefs/agentic-bootstrap.md`](../../../briefs/agentic-bootstrap.md) §8)? If the target has only Phase 1 drafted while the brief surfaces more major phases, the gap is real but drafting them is an owner-level decision — surface as DECIDE with the list of missing sketches.
- **Instruction-delivery and ripple adoption.** Read the target’s kickoff entry and its actual stage resources as one capability. In the current layout, `preflight.md` owns startup/lane decisions, `dispatch.md` shared invocation, `primary.md` inline work and advice, `planning.md` delegated plan/review, `implementation.md` delegated code/critique, `acceptance.md` the candidate gate and major accepted close, `close.md` Steps 9a/9b AUTO/DECIDE ripple plus lessons/reports/handoff, and `recovery.md` parks/follow-ups. Older layouts may keep these in the entry; inspect meaning before classifying a gap. Missing resource, broken navigation or missing ripple behavior is stale; a moved Step alone is not. Apply the approved resource extraction atomically with the entry, all resources and the directory symlink, preserving local additions and relative links. Verify root/entry byte ceilings, complete catalogs, ordered zone markers and explicit read-before-branch directives under `policies/cross-harness-parity.md`. Do not replace this inspection with concatenated token-presence checks.
- **Unified kickoff-config adoption.** Treat `kickoff.yaml`, `bin/kickoff-config`, `tests/test_kickoff_config.py`, the role, timeout, and research-authority policies, `roles`, `.claude/skills/kickoff/preflight.md` Steps 0a–0c and `.claude/skills/kickoff/dispatch.md` plus every initial/resume call site, `.gitignore`, `bin/README.md`, the invocation brief, and AGENTS catalog/glossary as one atomic contract. If absent, port the bundle and seed it with `reset all`. If present, round-trip-upgrade schema/mechanics and tests while preserving the target's model choices, separate effort fields, timeout values, research budgets, comments, `extensions` data, overrides, and telemetry. Never copy or open raw telemetry. Preserve allow-by-default resource discovery: no global MCP/plugin denylist and no assumption that a particular server exists. Partial adoption is stale and blocking.
- **Background-isolation default.** Transfer `.claude/settings.json`'s `worktree.bgIsolation: none` as a portable default, merging around target-owned settings. It disables automatic worktree creation for background agents while retaining explicit, user-selected worktrees. A conflicting explicit target value is DECIDE, not an automatic overwrite.
- **Repository-owned toolchain adoption.** Treat `bin/setup`, `bin/test`, `bin/check`, `bin/check-receipt`, `bin/install-hooks`, `bin/check-hooks-installed`, runtime wrappers, the runtime pin, manifest, lockfile, `tests/test_check_receipt.py`, `tests/test_install_hooks.py`, `tests/test_check_hooks_installed.py`, the other behavioral tests, `policies/build-gates.md`, `.githooks/pre-push`, and every workflow caller as one atomic contract. If any member is proposed, enumerate the whole bundle in the stale sweep. Preserve target-owned language/version/package choices and adapt the universal interface to them. Any explicit runtime override is authoritative, and a target-adapted dependency-chain load/run probe validates the selected runtime before success. The shared resolver's macOS sync exclusion of `.kickoff/` transfers with it, together with its behavioral test, and into whichever resolver the target's entry points actually initialise through; an existing target is then marked by its next wrapper run, so tell the operator that Dropbox will drop the folder's online copy. The adapted behavioral suite must execute every supported entrypoint mode and override branch with controlled toolchain stubs; source-text assertions alone do not meet the coverage floor. Every dependency-bearing caller, generated command, hook, and active instruction uses the target runtime; format mode covers staged, unstaged, and nonignored untracked candidates; hot loops, mutation surveys, and detached processes resolve the underlying interpreter once. Partial adoption is stale and blocking. Any durable full-gate receipt reuse preserves the complete log and terminal metadata, binds the receipt to the exact candidate and environment fingerprint, and fails closed to the full gate on every miss or query error. For a Python target, the fingerprint is emitted through the repository-selected runtime path and includes the actual implementation, version, resolved executable and base-executable identities and file digests, machine, platform, and uv version—not the receipt helper's runtime or a version-file proxy. Candidate hashing stays separate from the venv and external runtime tree.
- **Review-lane and follow-up-routing adoption.** Does the target’s kickoff entry lead explicitly to Step 1 lane resolution in `preflight.md`, primary stage selection in `primary.md`, delegated Step 4 light-lane skip in `planning.md`, Step 6 lane-fit input and `Escalate: full lane` handling in `implementation.md`, Step 7 correction routing in `acceptance.md` and `recovery.md`, and END-block `Review lane:` plus `Follow-up route:` lines in `close.md` — with `policies/review-lanes.md` in its `policies/` and the lane-fit duty in its `.claude/agents/code-critic.md`? Porting is mechanical — AUTO. **No phase-file migration is needed**: absent `review_lane:` frontmatter means `full`, so every existing drafted phase keeps its current initial-review behavior; follow-up routing is runtime classification, not frontmatter.
- **Lessons-ledger adoption.** Treat `lessons/` + `lessons-archived/` (with `.gitkeep`s), `policies/lessons.md`, `bin/lessons`, `tests/test_lessons.py`, `bin/check-catalogs`, `tests/test_check_catalogs.py`, the `bin/check` registrations, `.claude/skills/sweep/SKILL.md` (with its `.agents/skills/sweep` symlink), `.claude/skills/kickoff/close.md` Step 9c plus the END-block `Lessons:` field and `log-discipline.md`'s minimum-contract line, the four roles' Process Observations sections, the coder/evidence `failure_analysis` chain, `briefs/harness-self-improvement.md`, and the AGENTS.md invariant/catalog/glossary entries as **one atomic contract**. If absent, port the bundle with an empty ledger — never seed the target's ledger with starter lessons. If partially present, partial adoption is stale and blocking. The target's existing ledger *content* is target state: preserve it untouched.
- **Pinned-documentation adoption.** Check for `<target>/docs/README.md` and `policies/docs.md`. If absent, port `policies/docs.md`, the `docs/README.md` catalog shape (header, no rows), the `docs/` checks in `bin/check-catalogs` with their `tests/test_check_catalogs.py` coverage, and the AGENTS.md layout, catalog, reading-protocol, and glossary entries as one contract — AUTO. Never seed the target's `docs/` with this repository's pins; and if the target already keeps third-party text pasted inside briefs, moving it under `docs/` is a DECIDE item for the target's owner, listed by brief.
- **Candidate-bound evidence adoption.** Treat `briefs/incremental-orchestration.md`, `policies/orchestration-evidence.md`, `bin/kickoff-tree-id`, `bin/kickoff-evidence`, `tests/test_kickoff_tree_id.py`, `tests/test_kickoff_evidence.py`, `kickoff`, all four roles, `bin/check`, `bin/README.md`, and the AGENTS/plan catalogs and glossary as one atomic contract. Preserve target-defined risk tags and stricter assurance layers. Never transfer run directories or their findings, candidates, hashes, gate artifacts, or telemetry. Partial adoption is stale and blocking.

- **Deterministic orchestration-control adoption.** Treat `briefs/deterministic-orchestration-control-plane.md`, `policies/orchestration-control-plane.md`, `bin/kickoff-command-zero`, `bin/multioperator`, `bin/normalize-final-newline`, `lib/agentic_starter/candidate_boundaries.py`, `lib/agentic_starter/input_io.py`, `lib/agentic_starter/kickoff_runbook.py`, `lib/agentic_starter/workflow.py`, `lib/agentic_starter/advisory.py`, `lib/agentic_starter/log_blocks.py`, `tests/test_kickoff_control_plane.py`, and `tests/test_log_control_plane.py` with their `kickoff-config`, `kickoff-evidence`, `kickoff-tree-id`, `bin/check`, hook, skill, catalog, bootstrap, and proof-estate integrations as one contract. The target defines its exact command rows, selector dry-runs, venue inventory, inert paths, manifests, receipts, and proof exchanges from local evidence; never seed them from Starter. Partial adoption is stale and blocking.

- **Execution-telemetry and dashboard adoption.** Treat `policies/execution-telemetry.md`, `lib/agentic_starter/`, `bin/execution-telemetry`, `bin/check-execution-dashboards`, `bin/serve-execution-dashboard`, `reports/execution/` (with `index.html`, `index-data.js`, and the vendored offline `assets/`), `tests/test_execution_telemetry.py`, `tests/test_execution_dashboard.py`, `tests/render_execution_dashboard_fixture.py`, `tests/fixtures/`, the `bin/check` registrations, and the AGENTS.md layout/invariant/glossary entries as one atomic contract. `bin/execution-telemetry` and `bin/check-execution-dashboards` import `lib/agentic_starter/`; porting either script without the library leaves `bin/check` failing at startup. Never transfer this repository's own phase reports — the target's archive starts empty, which the checker reports as `EXECUTION DASHBOARDS PASS (0 phases)`. Partial adoption is stale and blocking.

- **Review-loop sweeps.** `.claude/skills/sweep-planning/SKILL.md` and `.claude/skills/sweep-coding/SKILL.md` (with their `.agents/skills` symlinks) travel together: the second cites the first for its lifecycle.
- **Deterministic-checker adoption.** Treat `bin/check-harness-parity`, `bin/check-toolchain-callers`, `bin/check-shell-syntax`, `bin/new-name`, `bin/multioperator` (phase insertion by renumbering, with `tests/test_multioperator.py`), `bin/check-plan-concreteness` (the `kickoff` pre-review over plan artifacts, with `tests/test_check_plan_concreteness.py`), `bin/check-plan-delivery` (the pre-critic delivery check, with `tests/test_check_plan_delivery.py`; both import `lib/agentic_starter/plan_artifact.py`), `bin/review-verdicts` (the `sweep-planning` / `sweep-coding` trace harvester, with `tests/test_review_verdicts.py`), `bin/treatise`, and their behavioral tests (`tests/test_mirror_parity.py`, `tests/test_toolchain_callers.py`, `tests/test_shell_syntax.py`, `tests/test_new_name.py`, `tests/test_treatise.py`) plus their `bin/check policy` registrations and `bin/README.md` entries as one atomic contract with the policies they enforce (`cross-harness-parity.md`, `build-gates.md`, `treatise.md`, `mechanistic-vs-intelligence.md`). `bin/check` refuses to run a single gate while any of these executables is missing, so a partial port is not a smaller transfer — it is a broken target.

- **Two-runtime toolchain adoption.** A target whose deliverable is not Python needs a committed governance environment (conventionally `tooling/`: runtime pin, manifest, lockfile, no source) for the universal `bin/` managers and the root `tests/` suite, plus a per-language helper beside `bin/_python-toolchain` with the same override-and-probe contract. `bin/setup` provisions and probes both; `bin/test` routes by path prefix and refuses a mixed invocation; `bin/check` splits lint and format per runtime while still emitting one `CHECK <mode> PASS` line per mode. Treat the governance environment, the helpers, the entry points, and their behavioral tests as one atomic contract — porting the managers without the environment that runs them leaves the target's gate unable to start.

- **Operator-register adoption.** `.claude/skills/plain/SKILL.md` and its `.agents/skills/plain` directory symlink travel together with the AGENTS.md convention that every message addressed to the operator follows it. The operator-invoked `.claude/skills/ask/SKILL.md` and its `.agents/skills/ask` symlink travel the same way, with the AGENTS.md convention that names the two directions of operator decisions. `bin/check-harness-parity` fails closed on a canonical skill with no mirror, so a skill copied without its symlink breaks the target's gate.

- **Discipline adoption.** Transfer the whole `.claude/skills/discipline/` directory, including `references/`, with the `.agents/skills/discipline` symlink and the target’s skill catalog entry. Adoption does not authorize auditing or editing the recipient.
- **Strategist adoption.** Transfer `.claude/agents/strategist.md`, `.codex/agents/strategist.toml`, `.claude/skills/strategist/SKILL.md`, `.agents/skills/strategist`, `briefs/strategist-role.md`, `policies/strategist.md`, `plan/strategy/.gitkeep`, the `kickoff` Step 15 hook, and the `strategist` schema/commands in `bin/kickoff-config` and `kickoff.yaml` as one atomic capability bundle. Preserve recipient-local `strategist` pins, `auto_after_kickoff` choices, and any existing `plan/strategy/` reports.
- **Refactoring-pass adoption.** `.claude/skills/refactor/SKILL.md` and its `.agents/skills/refactor` directory symlink travel together with `briefs/refactoring-methodology.md`, which the skill cites for its reasoning, and with the brief's catalog row in AGENTS.md. The evaluation pack under `tests/fixtures/refactor_evaluation/` travels with them, so a target can re-run it when its own models change; the results recorded in the pack's README are the teaching repo's dated evidence, not the target's.

- **Storage-hygiene and test-isolation adoption.** Treat `tests/conftest.py`, `lib/agentic_starter/test_runner.py`, `lib/agentic_starter/execution_telemetry.py`, `bin/execution-telemetry`, `bin/kickoff-evidence`, the bounded-storage and fixture-isolation rules in `policies/orchestration-evidence.md` and `policies/build-gates.md`, the matching entries in `bin/README.md`, and their behavioral proofs (`tests/test_test_governance.py`, `tests/test_execution_telemetry.py`, `tests/test_kickoff_evidence.py`) as one atomic contract; when the target carries its own `tests/conftest.py`, merge the telemetry and `uv` script-cache isolation helpers and their calls alongside `isolate_fixture_git_signing`. **Retroactive leak audit (mandatory during Stage 1/2 whenever this bundle transfers):** inspect the target's own test, packaging and qualification scripts (across all languages in the target) for any pattern that creates per-run retained directories holding heavy reproducible trees (`node_modules`, consumer closures, app bundles, render dumps, caches) under `build/evidence/`, `.kickoff/`, `.gates/` or `~/.local/state/<project>*` without pruning prior runs, and propose fixing those scripts to prune older completed sibling runs while keeping the latest; also audit accumulated ignored storage (`.kickoff/runs`, `.kickoff/uv-cache`, `.kickoff/artifacts`, `.gates`, `build/evidence`, stale `execution-telemetry` state roots and `uv` script caches) and surface bounded cleanup (`./bin/kickoff-evidence prune`, `./bin/execution-telemetry prune-stale-roots`, `uv cache prune`, and enumerated stale build/evidence directories) as explicit approved actions in Stage 3 (dry-run before `--apply`; preserve active servers, active runs, failed/parked histories and pinned baselines).

Each stale item gets one of three classifications:

- **Auto-migrate**: mechanical change with no judgment call (catalog entry, link addition, header restructure). Apply as part of the same teach run.
- **Surface for user decision**: touches live content (e.g., real entries in a queue file) or requires a project-specific value the skill cannot guess. List in the plan's "Stale-in-light-of-teaching" section; carry to the LOG entry as a manual follow-up.
- **Defer with reason**: the migration depends on later phases (e.g., naming a thing Phase 0 hasn't decided yet). List with the deferral reason.

### Decision dialogue before the final plan

Identify every proposal, conflict, stale migration, or user-added request that requires judgment. Work through them **one at a time**:

1. Explain one decision in the [`plain`](../../../.claude/skills/plain/SKILL.md) register: what changes, why it matters, what breaks if the call is wrong, the realistic options, and your recommendation.
2. Stop for the user's decision. Answer questions about that decision without advancing to the next one.
3. Advance only after the user gives an explicit decision.
4. If a rendered question appears to have been swallowed, interrupted, or answered ambiguously, re-present the entire decision—including its context, options, and recommendation—rather than referring to a missing question.

User-added requests during the dialogue join the same queue and are decided before the plan. If no judgment calls exist, skip directly to the final plan. The dialogue remains read-only; an individual "yes" adopts that decision, not the write set.

### Critical "do not stomp" rules during assessment

- **Improvements only.** Never propose replacing target content with source content that is less elaborated, less specialized, or less capable. If a target file has extra sections, extra steps, custom examples, or richer structure compared to its starter counterpart, that file is a target specialization — leave it alone and surface it as a `learn` candidate instead. The bar for any proposed file change is *strict improvement to the target*.
- **Provenance can flip the classification.** A target file that looks like a specialization (extra sections, project-specific examples) may instead be a naive earlier copy from a *different* donor repo that the target's owner never refined — in which case the source's version *is* a strict improvement and update-in-place is correct. Content alone cannot distinguish the two cases. When a candidate update-in-place is blocked because the target's version *looks* more elaborated, surface it in the plan with both readings explicitly — *"target specialization, preserve"* AND *"earlier copy from another donor, update"* — and let the user disambiguate at approval time. Default to preserve when no provenance signal is available; only update when the user (or a clear repo signal — e.g., a `# Imported verbatim from <other-donor>` header) confirms naive-copy provenance.
- **Never propose removing a target's custom skill, agent, brief, or policy.** Those are the target's specializations.
- **Never propose modifying a file the target marks as `⬅️` or `🚧` in its plan.** Active phase work belongs to the target's `kickoff`, not to a teaching pass.
- **Skill-exclusion list during transfer.** `stamp` and the starter template's `example/` Python project are starter-only — they are never taught from anywhere. The universal set is `kickoff`, `methodology`, `rule-one`, `learn`, `teach`, `roles`, `strategist`, `sweep`, `sweep-planning`, `sweep-coding`, `demo`, `treatise`, `plain`, `ask`, `refactor`, `discipline`, `mutate`, and `docs`; if the teaching repo has one and the target lacks it, it may be transferred like any other skill.
- **Kickoff configuration is target-owned.** Teach the contract atomically, but never replace existing model choices, effort fields, timeout values, research budgets, comments, extensions, local telemetry/percentiles, or project overrides. Seed defaults only when `kickoff.yaml` is absent.
- **Honor the target's primary language.** If the target is a Node project, do not propose adding `pyproject.toml` from this template. Adapt commands and references accordingly.

## Stage 3 — Plan (present to user)

Immediately before composing the final plan, re-read the target's git HEAD (or mtime fingerprint). If it changed since preflight, inspect the delta and reopen every affected decision; do not silently bind the plan to a moving target. Then regenerate the **complete** plan from the resolved decisions. Do not offer an incremental patch or assume the user can reconstruct it from the dialogue.

Produce a structured plan inline in the conversation. Use this exact format:

```markdown
# Teaching Plan: <this-repo> → <target-name>

**Target**: `<absolute-or-relative-target-path>` (git SHA `<sha>` | mtime fingerprint `<fp>`)
**This repo's HEAD**: `<sha or "untracked">`
**Generality preference**: <enabled (no desc) | narrowed by "<desc>">
**Target's primary language**: <python | typescript | rust | go | other | mixed>
**Target's in-flight phase**: <Phase X.Y (🚧) | none>

## Summary

<One paragraph: what the target is missing, what it has that we won't touch, what we'll propose to apply.>

## Proposals (ranked by tier, then by impact)

### Tier 1 — Methodology-level

#### 1. <Short name>
- **Transfer mode**: Verbatim | Shape-only | Update-in-place | Inspiration | Conflicts
- **Source in this repo**: `<this-repo-relative-path>`
- **Target path**: `<target-relative-path>` (NEW | MODIFY | CONFLICTS-WITH-<path>)
- **Why it generalizes**: <one or two sentences>
- **Risk to target's existing work**: <none | low | medium | high — what could go wrong>
- **Estimated change**: <line count or file count>

#### 2. ...

### Tier 2 — Universal template content
(same structure)

### Tier 3 — Language/platform specializations
(only if Tier 1+2 yielded fewer than three items, or `<desc>` requested)

### Tier 4 — Domain specializations
(only if Tier 1+2+3 are exhausted, or `<desc>` explicitly requested)

## Target preservations (will NOT touch)

- `<target-only file>` — <reason: target's custom skill | active phase | language-specific | proprietary content>
- ...

## Patterns to feed back via `learn` (target → source)

Areas where the target has surpassed this source. List each as a candidate for a future `learn` invocation against the target. No file change in either repo from this `teach` run; the goal is to make sure the source's maintainer sees what they could absorb. Empty section is fine — declare "None identified" rather than omit.

- `<target path>` — <one-line description of what the target does better and why it generalizes>
- `<target>/lessons/<slug>.md` (methodology lesson, unharvested) — <one-line title from Stage 1's ledger check>
- ...

## Stale-in-light-of-teaching (will be migrated or surfaced)

Items in the *existing* target that go stale because of this teach pass's additions. **These are part of the apply, not follow-up work.** Each entry is classified:

- **AUTO** `<target file>` — <one-line: what changes and why the new content makes it stale>. Mechanical; applied as part of this teach run.
- **DECIDE** `<target file>` — <one-line: what would change>. Touches live content or requires a project-specific decision; surfaced here for user choice.
- **DEFER** `<target file>` — <one-line: what would change once <condition> is met>. Migration depends on a later phase or external event.

If nothing in the target goes stale because of this pass, declare "None identified" rather than omit the section.

## Mechanical parity heals (auto-apply on approval, independent of `<desc>` scope)

Cross-harness parity surfaces the target has in a known-broken shape. These are repaired regardless of whether this teach pass is otherwise touching them — each has *one correct form* (per `policies/cross-harness-parity.md`) and no judgment call. Each entry is classified:

- **AUTO** `<target path>` — <one-line: current shape → correct shape, and why the correct shape is mechanical>. Repaired as part of this teach run.
- **DECIDE** `<target path>` — <one-line: current shape, what change would mean, why intent is ambiguous>. Surfaced for user choice; not auto-repaired.

If the target's parity surfaces are all clean, declare "None identified" rather than omit the section.

## Conflicts requiring user decision

- `<target file>`: target's version <describes-the-divergence>. Options:
  - **Keep target's.** (default-safe; this is a target specialization)
  - **Replace with this starter's.** (target's version is a naive earlier copy from another donor or a stale fork — update-in-place is the strict improvement)
  - **Merge** (target has innovations on top of a stale base — graft target's additions onto this starter's current shape).

## Proposed write set (will only be applied after approval)

- `<target file>` — NEW | MODIFY (diff size)
- ...

## Proposed target-LOG.md entry (after apply)

```
## <YYYY-MM-DD HH:MM> — TAUGHT FROM TEMPLATE
Source: <this-repo-name> @ <sha or fp> Items applied: <count>, by tier T1=<n>/T2=<n>/T3=<n>/T4=<n> Parity heals applied: <count> (AUTO); <count> surfaced as DECIDE Stale-in-light-of-teaching migrations: <count> (AUTO); <count> DECIDE; <count> DEFER Unharvested methodology lessons surfaced for `learn`: <count> Files touched in target: <count>
```
```

End the plan with one line: **"Approve this plan to apply to the target, ask for revisions, or reject."**

A Rule One proposal names both `.claude/skills/rule-one/SKILL.md` and `briefs/rule-one-diagnostic-learning.md`, including an explicit `UNCHANGED` compatibility finding when one target member requires no write. An incomplete target pair is one coupled proposal, not two independently approvable items.

## Stage 4 — Approve (gate)

Do not write a single byte to the target until the user clearly approves.

**Two paths, by harness capability** (per the Plan-mode lifecycle section above):

- **Plan-mode path.** If you entered plan mode at Stage 1 (or the user did interactively), place the Stage 3 plan body where the harness's plan-mode contract specifies (Claude Code names a plan file to write), then call `ExitPlanMode`. The harness presents accept / revise / reject affordances; the user's choice is the approval signal. A plain accept maps to "approved (all items)"; revise routes back to Stage 3 with the user's constraints; reject means write nothing.
- **Free-text path** (when plan mode is unavailable in the current harness). Wait for a clear approval signal in chat: "approved", "go ahead", "apply it", "yes", or specific opt-in like "apply items 1, 3, and 5 only." Revisions return to Stage 3; rejections mean write nothing.

If the user partially approves (subset of items, whether via plan-mode revise-with-constraints or free-text opt-in), the apply step honors the subset exactly.

This gate is the operator's own approval. It is not independent review: no other model's assent is sought or substitutes for it. The Stage 2 dialogue settles *which* items are proposed; this gate is still the one that authorizes the write.

## Stage 5 — Apply

All application and self-check work below belongs to the primary. Independent review: not applicable. Run the checks the changes could break before final bookkeeping and one bare full gate afterward, then commit and fast-forward-push the attributable changes under standing authority. Scope uncertainty is not delegated to a reviewer.

Once approved, apply the approved items to the target. Order:

1. **Execute approved mechanical parity heals first**, before any other change. Walk the "Mechanical parity heals" section of the approved plan and execute every AUTO entry. This runs *before* adding NEW files so the rest of Apply lands on a parity-clean substrate. Repairs include: `.agents/skills/<name>` file-symlink-or-non-symlink-directory → directory symlink to `../../.claude/skills/<name>`; missing `.codex/agents/<role>.toml` → generate thin wrapper. DECIDE entries are *not* auto-executed; they stay listed in the LOG entry as manual follow-ups.
2. Add NEW files in the target (policies first, then briefs, then skills/agents, then plan files, then any other infrastructure).
3. MODIFY existing target files (smallest diffs first; one logical change per Edit call).
4. Maintain cross-harness parity for any *newly added or modified* skills and agents — apply the same four-surface contract the parity heals enforce, but to whatever the teach pass just added:
   - **Top-level instructions** — a regular `AGENTS.md` is the sole adopted primary constitution. Legacy constitution changes use the explicit receiving-owner migration sequence and version check, not an automatic parity heal. Preserve unrelated ancestor/local instructions.
   - **Skills — Codex native skill-discovery surface** — `.claude/skills/<name>/` ↔ `.agents/skills/<name>` (directory symlink). For every universal skill added or modified (kickoff, methodology, rule-one, learn, teach, roles, strategist, sweep, sweep-planning, sweep-coding, demo, treatise, plain, ask, refactor, discipline, mutate, docs — *not* `stamp`): `mkdir -p <target>/.agents/skills && ln -s ../../.claude/skills/<name> <target>/.agents/skills/<name>`. Directory-level, not file-level — per [openai/codex#11314](https://github.com/openai/codex/issues/11314).
   - **Agent roles** — `.claude/agents/<role>.md` ↔ `.codex/agents/<role>.toml` (thin wrapper TOML). For every agent .md added or modified, generate or refresh the .toml as a thin pointer: a `description` field plus a `developer_instructions` body that just says "Read .claude/agents/<role>.md and follow it."
   - **Kickoff resources** — whenever the capability is adopted, transfer the complete approved canonical directory and verify `preflight.md`, `dispatch.md`, `primary.md`, `planning.md`, `implementation.md`, `acceptance.md`, `close.md` and `recovery.md` through both canonical and Codex directory paths. Keep target proof-estate judgments, configuration and docs pins local; transferring the structure never copies their values or evidence.
5. Update the target's `AGENTS.md` catalogs (briefs catalog, policies catalog, critical-files map) so every new file is indexed. Add the catalog as a new section when the target lacks it.
6. If Rule One is approved, transfer or update `.claude/skills/rule-one/SKILL.md` and `briefs/rule-one-diagnostic-learning.md` as one transaction. The resulting target must contain both compatible members, the Codex directory symlink, and both catalog entries; an already-current member is recorded as `UNCHANGED`, not omitted from the pair assessment.
7. Substitute names in transferred files: `Agentic Coding Starter Template` → target's project name; `agentic-coding-starter-template` → target's slug; references to this template's `example/` package → target's primary surface.
8. **Adapt the repository-owned toolchain contract.** If the approved teaching includes `policies/build-gates.md` or any contract member, create or update the target's cwd- and symlink-independent `bin/setup`, `bin/test`, `bin/check`, and `bin/check-receipt`, plus an appropriate runtime wrapper when the target exposes one. Reconcile the target's runtime pin, manifest, lockfile, behavioral tests, hook, `kickoff`, and four canonical agents in the same step. `bin/check test` delegates to `bin/test`; no caller assumes a versioned runtime binary on `PATH`. Adapt the source profile's shared resolver/probe to the target's ecosystem and real dependency chain; preserve fail-closed authoritative overrides without copying Starter's interpreter path, package names, or dependency list, and reject overrides inside an environment the target's package manager may replace. Migrate every dependency-bearing operational caller, generated command, tracked hook, and active instruction to the target runtime. Make format checking deterministic across staged, unstaged, and nonignored untracked candidates. Resolve the selected underlying interpreter once for hot loops, mutation surveys, generated multi-command workflows, and detached processes. Adapt behavioral tests by executing the target entrypoints with controlled stubs; do not reduce them to source-text checks. Preserve complete durable logs, terminal run metadata, exact candidate/environment receipt binding, and fail-closed pre-push reuse; adapt `tests/test_check_receipt.py` with the rest of the behavioral suite. Otherwise preserve the complete target-owned bundle and adapt only stale copied examples. Never replace target language/version/package-manager choices with this template's Python values.
9. **Apply the stale-in-light-of-teaching migrations.** Walk the "Stale-in-light-of-teaching" section of the approved plan and execute every AUTO item (catalog entries, link additions, header restructures, file-shape migrations to richer conventions established by newly-added policies). DECIDE items get listed in the LOG entry as a manual follow-up for the target's owner. DEFER items get listed with their deferral condition.
   - For unified kickoff configuration, verify the final write set is atomic and all target-owned fields, comments, `extensions` data, and telemetry remain untouched. A new target gets seed defaults; an existing config changes values only when the approved plan explicitly names a human choice.
   - For candidate-bound evidence, validate the complete transferred bundle, confirm candidate identity covers tracked and nonignored-untracked state, and keep all target run evidence untouched.
10. Run the parity verification sweep from `policies/cross-harness-parity.md` §Verification against the target. **Expected outcome: clean** — only `AGENTS.md OK` printed, because parity heals ran first (step 1) and any new content was wired up correctly (step 4). Any remaining "not a symlink" / "wrong target" / "missing peer" line indicates either a heal that was downgraded to DECIDE and skipped, a violation discovered post-Apply that the scan in Stage 1 missed (file a lesson in Starter's `lessons/` — `source: teach`, proposing the heal-catalog extension — in a later session against Starter, since this repo is read-only during `teach`), or a regression in step 4. Re-confirm catalog and stale-sweep coverage at the same time.
11. Run the target's `./bin/setup`, focused behavioral tests through `./bin/test`, and canonical full gate (`./bin/check all`) when the contract is present. Otherwise run the exact setup/test/gate commands declared by its current package metadata and flag every missing contract member.
12. Independently search the target for stale operational caller commands and prove that staged, unstaged, and nonignored untracked format failures are rejected. Run the target's `./bin/test-governance validate` and report the unwitnessed count it prints.
13. Append the TAUGHT FROM TEMPLATE entry to the target's current canonical activity records; do not create a second authority. For an adopted target, construct the complete body in durable run storage and use its `multioperator append --root . --writer <operator> --body <body.md> --at <observed-UTC>`; never patch an existing entry. For a legacy target, use its verified current writer until actual approved cutover. The entry lists the transferred items, the **parity heals applied** (separately from transferred items), the stale items migrated, the parity-heal and stale-sweep items surfaced for user decision, and the patterns to feed back via `learn`. Follow the target's LOG/provenance policy and the approved teaching-plan template. Starter's starter-only anonymization policy governs writes to Starter, not writes to the target.

**Confirm the commit can happen before spending the gates.** Repository authority, an approved plan and a passing gate are not a grant from the harness that runs the session. Before the changed-path run, check that this session may stage, commit and push here in the form the operator has allowed; where the allowed commit form is a message given on the command line, use that form and not a message read from standard input or a file. A commit message carries no attribution or session lines for any agent, whatever the harness suggests. If the harness refuses the commit, report the exact command, the refusal and that nothing was executed, leave the tree as it is, and do not perform it by another route or from another session.

**A failed gate is reported, not rerun.** When a test the transfer did not change fails, stop before committing, establish whether the transferred bytes could have caused it, and report with the evidence. A rerun is the approver's decision, is made once, and is recorded with the first run stated as a failure.

**Follow the target's delivery policy.** After the unchanged target candidate passes its full gate and every approved manual step is closed, use the target's standing commit/push authority if it has one; a target that still requires its owner to commit gets the file list and nothing more. Re-check the live tree, stage explicit target paths, inspect the staged diff, verify the resulting commit's file set, never force or select an ambiguous remote, and verify clean aligned tips after any push (`policies/commit-staging.md`). Report the file list, build-gate status, and any unresolved manual steps regardless.

**Automatic initial-plan strategist pass (cold retrofit only).** When this run was a cold retrofit (`retrofit-rehearsal` or initial methodology adoption) that created an initial product `plan/` over an existing target codebase, and the target's `kickoff.yaml` has `strategist.auto_after_kickoff: true` (the shipped default), automatically invoke a fresh independent `strategist` sub-worker in `<target-dir>` (`trigger: initial-plan`, following `<target-dir>/.claude/skills/strategist/SKILL.md` and `<target-dir>/policies/strategist.md`) *after* the approved transfer commit lands — without requiring the user to invoke `/strategist` manually. The strategist audits the newly drafted `plan/` against the target's `briefs/` and existing codebase (checking git churn/hotspots, reuse and parameterization of existing modules, shared-foundation-first ordering, phase sizing, and initial ready-phase parallelism/worktree feasibility), seeds `<target-dir>/plan/strategy/<YYYY-MM-DD>-<slug>.md`, proves any bounded `plan/` refinements with `<target-dir>/bin/multioperator validate --root <target-dir>` and bare `<target-dir>/bin/check all`, and delivers them as a separate commit following the target's delivery authority. Routine maintenance `teach` updates and capability transfers that do not author a new initial product `plan/` skip this pass; if the pinned strategist venue is unreachable, report the exact refusal cleanly without failing the completed transfer.

**Do not write anything to *this* repo.** This skill is read-only against the starter. If the user wants to capture a learning here as a result of the teaching exchange, that's a separate `/learn` invocation in Claude Code or `$learn` invocation in Codex against the target afterward.

## Rules

- **Improvements only.** Every proposed change must be a strict improvement to the target. Never replace target content with source content that is less elaborated, less specialized, or less capable. When the target has surpassed the source, the right move is to surface it for a future `learn`, not to drag the target backward.
- **Stale sweep is acceptance, not follow-up.** A `teach` run is not done when the new files have been copied in. It is done when every file in the target that went stale *because of* the apply has been migrated (AUTO), surfaced for a user decision (DECIDE), or named with a deferral reason (DEFER). Empty catalogs, orphan policies, and existing-file shapes that the new policies supersede are all stale-sweep targets.
- **Rule One teaching is atomic.** The portable prescription at `.claude/skills/rule-one/SKILL.md` and the diagnostic rationale at `briefs/rule-one-diagnostic-learning.md` are one transfer unit. Whenever either is proposed, assess and deliver both as a compatible pair, preserve target-owned improvements, create the Codex directory symlink, update both catalogs, and never leave one member absent.
- **Kickoff-config transfer is atomic and state-preserving.** Never teach only one config section, policy, manager, test, skill, or invocation recipe. Transfer/update the bundle together, preserve target-local values, comments, `extensions` data, and telemetry, and validate with `bin/kickoff-config show`, the behavioral suite, scoped-reset preservation tests, and a bounded watchdog smoke test.
- **Orchestration-evidence transfer is atomic and state-preserving.** Transfer or update the candidate identity, evidence manager, policy, brief, role/orchestrator contracts, gate integration, docs/catalogs, and behavioral tests together. Preserve target risk extensions and stricter assurance rules; never read or copy target run evidence. Candidate mismatch, indeterminate impact, and incomplete candidate-gate or handoff-gate evidence fail closed.
- **Toolchain transfer is atomic and target-preserving.** Never teach only a gate wrapper or raw setup/test command. Transfer or update the setup, test, full-gate, runtime-selection, metadata/lock, behavioral-test, policy, hook, and caller bundle together. Preserve target-owned language, runtime, package-manager, dependency, and lock choices. Validate focused routing from outside the repo, execute behavioral coverage for every supported check mode and runtime-selection branch, then run the target's full gate. Source-text tests are supplemental only. Every dependency-bearing operational caller, generated command, hook, and active instruction uses the target runtime; format covers staged, unstaged, and nonignored untracked candidates; hot loops, mutation surveys, and detached processes resolve the selected interpreter once and reuse it.
- **Test-governance transfer is atomic and target-owned.** Transfer or update `briefs/test-suite-value-governance.md`, `policies/test-suite-governance.md`, `tests/proof-estate.yaml`, `bin/test-governance`, `lib/agentic_starter/test_governance.py`, `lib/agentic_starter/test_runner.py`, `lib/agentic_starter/native_suite.py`, `lib/agentic_starter/verification.py`, `lib/agentic_starter/input_io.py`, `tests/test_verification.py`, `tests/fixtures/verification/`, `tests/test_test_governance.py`, `tests/proof-plants.json`, `bin/mutate`, `lib/agentic_starter/mutation.py`, `tests/test_mutation.py`, `tests/test_pre_commit.py`, and `reports/test-governance/README.md` with their lane/gate/hook integration, behavioral fixtures, catalogs, and transfer rules together. Never seed the target with this repository's families, selectors, risk labels, timings, thresholds, witness receipts, survivors, reports, or audit decisions. Preserve completed resets and recoverable evidence. Freeze the recipient-local baseline; pending baseline judgments may remain explicit while adoption applies to new and modified tests. Review existing suites only in bounded, justified batches. Transfer concrete marginal-value and transitive attempted-work review, diagnostic timing, qualified test supervision with no elapsed limit (a recipient manifest's retired `hang_timeout_seconds` key is deleted in the same change, leaving its receipts, ledger and timings untouched), authoring-only observed-red evidence and exact ledger replay. Mutation tools require a specific operator request; transfer alone never authorizes a run. Invalid or unmapped code selection widens to full; the changed-path selection is the implementation gate and the handoff gate stays full over the retained estate.
- Transfer the [verification contract](../../../policies/test-suite-governance.md#verification-claims) with the profile catalog, setup, supervised native path, selection, receipt fingerprint, replay and role guidance. Adapt the synthetic fixture's project files and runtime probe to the destination. Preserve local claims, decisions and retirement links. Do not import membership, approvals, exceptions, tool pins, selectors or evidence. Teaching the capability authorizes no adoption. Qualify ordinary operation without a verifier and check any already adopted obligations through local entry points.
- **Lessons-ledger transfer is atomic, and ledger content is target state.** Port the whole lessons bundle or none of it (per the stale-sweep bullet); ship an empty ledger to a target that lacks one; never seed it with Starter's lessons, never resolve or transfer the target's `scope: local` entries, and surface — never harvest — its `scope: methodology` candidates (harvest belongs to a `learn` run against the target).
- **Mechanical parity heals always run, independent of `<desc>` scope.** Every `teach` invocation scans the target's parity surfaces and surfaces known-broken shapes (per the catalog in Stage 1 step 11) for repair. Even a narrow `teach` pass — "just bring policies up to date" — heals an `AGENTS.md`-as-file, a file-level `.agents/skills/<name>/SKILL.md`, or a stray `.agents/skills/stamp` it finds along the way. This is what closes the gap where broken parity shapes lingered because the teach pass didn't otherwise touch them.
- **This repo is read-only.** Never write to this repository during `teach`. The starter learns via `learn`, not as a side effect of `teach`.
- **Generality first.** Default to Tier 1+2 transfers. Specialize only when those are exhausted or the user's `<desc>` requested it.
- **Approval is mandatory.** No bytes change in the target before explicit approval of the Stage 3 plan. Scope that first appears during apply returns to the operator.
- **Target preservations are inviolate.** A custom skill, agent, brief, or policy that exists only in the target stays. The plan's "Target preservations" section is enumerated; the apply step honors it.
- **Cross-harness parity carries to the target.** Any agent or skill transfer updates both surfaces in the target's tree.
- **Adapt to the target's language.** Build-gate commands, language metadata, surface names — all get rewritten to the target's stack before the apply finishes.
- **Catalog drift is forbidden.** Target's `AGENTS.md` catalogs reflect every file in the target's `briefs/` and `policies/` after apply, and the target's `docs/README.md` links every entry under its `docs/`.
- **One LOG entry per `teach` run.** Aggregate in the target's canonical activity records using its governed writer and the target's approved provenance/count template and disclosure policy. This repo's activity records are not touched, so Starter's starter-only anonymization policy does not rewrite target provenance.
- **Refuse on active-phase conflicts.** If a proposed change touches a file the target's plan marks `🚧`, drop it from the apply set and report it as a manual follow-up the target's owner should resolve via `kickoff` first.
- **`stamp` and the starter template's `example/` are never taught.** They live only in the starter template. The corresponding `.agents/skills/stamp` mirror is also starter-only — if a target somehow acquired it (e.g., from a buggy Codex import), remove it as part of the apply. The universal skills — including `rule-one`, `learn`, `teach`, `sweep-planning`, `sweep-coding`, `demo`, `treatise`, `plain`, `ask`, `refactor`, `discipline`, and `mutate` — may be transferred to a target that lacks them, with the user's approval.


## Merging files the target has edited

A target's files rarely descend from one source revision: a project takes some files at one transfer, others at another, and edits a few itself. Do not three-way merge against one assumed base, such as the revision the target last recorded. Where the target's copy is older than that base, the merge reads content the target never received as content it deleted and drops it with no conflict.

Run `./bin/multioperator transfer-ancestry --donor <source> --recipient <target> [--release <revision>]` during assessment. For each shared file that differs it reports the source revision nearest the target's copy, the target lines that no source revision of that file ever held, and the conflicts a merge on that ancestor leaves. Then, per file:

- **Behind** (identical to an earlier source revision): take the source's version.
- **Edited with no lines of its own**: take the source's version; the differences are older source text.
- **Edited with lines of its own**: merge on the reported ancestor, resolve what conflicts, and audit the result twice: every reported target line is still present unless the plan retires it, and no source line was dropped except where a target line deliberately replaces it. A file that fails either audit is not finished.

The report is a lead about text, not about meaning. A target line can restate an old source idea in new words, and a target feature can depend on machinery the source has since replaced; read what the lines do before preserving or retiring them, and bring a retirement to the operator.

Three things the report cannot show, each found in a real transfer:

- **Adaptation by deletion.** A file whose only target change is removed source text, such as starter-only rows dropped when the project was stamped, reads as edited with no lines of its own. Taking the source's version would put that text back. Compare such a file against its ancestor before replacing it, and keep the removals.
- **Reformatting.** A target that formats code at a different line length shows many lines of its own that carry no change in content. Format the merged file the target's way and audit content, not layout.
- **Which release a copy equals.** The report names the earliest source revision with identical content, which can predate a release the target is known to hold. Read the ancestor as "no later than", and use the target's recorded release to decide what it lacks.
- **A changed signature.** When a release adds a parameter to a function or changes what a call must pass, a call that exists only in the target merges with no conflict, passes both audits and keeps the old form, silently taking a default. For each such function, list every call in the merged file, the target's own included, and bring each to the new form before calling the merge complete. A call that checks a record belonging to another run or tree passes that other one's value.

Compare the report's target lines with leading and trailing whitespace removed. The report strips indentation, so a comparison against a file's raw lines reports every indented line as missing.

## Teaching several targets in one batch

Separate targets are taught side by side, gates included; each target has one owner for the whole transfer and its own approval. Two rules keep a batch honest:

- **Read the source at the release, not the working tree.** Take source content from the release tag (`git show <tag>:<path>` or an archive of the tag). The source's working tree may move while a batch is in flight, and a target must not receive a half-made next release.
- **The source's own records are written once.** Targets never write to the source. The coordinator records the batch in the source and in any project registry after the targets report, from what each target's checkout actually shows.

A gate that fails on something the transfer did not touch is diagnosed before anything else happens. A test that fails only under load is a defect in that test: fix it at its source and carry the fix to the targets. Slowing the batch down hides the defect and leaves it for the next busy machine.

## Migrating a target on the pre-migration layout

Migrate straight to the source's newest release in one cutover when the target's proof bookkeeping is already on the current format. Use two steps, landing on the source's first post-migration release as a whole and then bringing the target current as an ordinary maintenance transfer under its own plan, only when that bookkeeping is on an older format that needs its own conversion; an intermediate landing otherwise puts its gate on a tree without the later test-setup fixes. In either case do not split by which files mention the old layout: that produces a tree no release ever was, with new callers resting on old machinery. Hold a cluster at the target's version only when it does not depend on the record layout and its data would need its own conversion, such as a proof estate on an older schema, and say so in the plan and the provenance record.

Size the cutover from a built candidate, not from the rehearsal's caller inventory, which lists files naming the old layout and nothing else. Before presenting a size, check at least the path-classification file, report and dashboard assets that travel with their code, and whether documentation tooling expects a project manual the target lacks.

Build and prove the whole change in a private clone, rehearse the commit with the target's hooks enabled in a second clone, and write the target's checkout once. At cutover, replace the rehearsal banner the converter writes at the top of the plan index and tidy the converter's mechanical edits to the target's own tests. Write the provenance record with exactly the fields `transfer-preflight` accepts and confirm the preflight reads it.

Adoption is the owner's declaration. Either the owner declares it before the cutover commit and the manifest is committed adopted, or the cutover is committed undeclared and the declaration is recorded afterwards with `./bin/multioperator adopt --root <target>`, the only manifest change the staged validator admits. A maintenance transfer is refused until one of the two has happened.

Read the converter's report, not only its file list. `rewritten_lines` shows every line where the old constitution name was replaced, with its text before and after; `left_for_review` lists the Markdown lines that name both constitution files, which the converter leaves as written because renaming there would say one name twice; `proof_families_removed` names the proof families it took out of the proof list. Settle each left line by hand, and record a retirement for every proof in a removed family.

A catch-up across many releases admits many proofs at once, and usually retires some. Record both in one `./bin/test-governance admit` input: `proofs` for the arrivals, on recorded defects where the source carries them, `retirements` for the proofs that left, and `families` for any family definition that changes. Neither half can be recorded alone, because the arrivals are unadmitted while the retirements are checked and the retired proofs are unaccounted for while the arrivals are. Do not invent another order. The shared-defect limits in [test governance](../../../policies/test-suite-governance.md#mechanical-authoring) apply.

A target whose product has its own suite in another language declares it before the first parallel run, not after one fails: supply `bin/test-native`, an executable that runs that suite and forwards its arguments as a selection. `./bin/test` then runs it as a second supervised lane after pytest and records a tree as proven only when both pass; `./bin/test native <arguments>` runs it alone, and a proof family that belongs to that suite uses that as its command. Remove any hand-built equivalent the target carries in favour of the supplied lane, keeping what is the target's own, such as its toolchain probes.

## Source-release provenance

In the concrete plan and actual receiving completion record, record the exact donor revision and verified declared source release/tag when available. For an unversioned source, say unversioned; when provenance is unproved, say unknown. Verify tag identity from Git rather than inferring it from notes or declarations. Distinguish assessed/proposed source, partially applied capabilities and completed whole-methodology adoption, preserving the previous baseline and local adaptations. An assessment, plan approval or donor tag alone does not upgrade the receiver.

**The receiver carries the record.** A completed transfer writes `collaboration/methodology-provenance.json` in the receiving repository (schema `agentic.methodology-provenance.v1`): `source` (the source's name), `release` (the named release whose whole methodology the receiver has actually adopted, or `null` when there is none), `revision` (the exact source commit of this transfer), `recorded` (the date) and `capabilities` (each individually transferred capability, by the name the source's release notes give it). A partial transfer appends to `capabilities` and leaves `release` alone; only a completed adoption of everything a release names advances `release`. The route preflight reads the record and returns `releases_not_recorded`, the source's declared releases newer than the recorded one, so the plan starts from that gap and the source's release notes instead of rediscovering it. An absent record claims nothing and lists every declared release; a malformed one refuses. Write the record in the same change as the transfer it describes, never ahead of it.

For Starter provenance, historically Starter-derived repositories without a named adopted baseline are `pre-1.0.0`; never-adopted repositories are `outside`. Unknown ancestry stays unknown. Both invocation directions use the same classification and actual-adoption evidence. Starter-only release policy and notes do not transfer as a receiver's product version, notes or tag authority; only the generic provenance obligation travels.

## Optional coordination transfer

Transfer the generic optional cross-harness coordination contract in `policies/role-models.md`, `policies/four-canonical-agents.md`, `briefs/cross-agent-invocation.md` and kickoff's entry/preflight/dispatch resources together. Preserve the preference for available supported launch/communication and the direct native/watched-CLI fallback when unavailable. Assess capabilities on the receiving host; do not copy donor registrations, service names, endpoint identities, grants, credentials, configuration or qualification claims. No integration becomes a receiving prerequisite or grants new delegation authority.

## Candidate declaration transfer

Documentation transfers as one bundle: `bin/docs`, `lib/agentic_starter/documentation.py`, `tests/test_documentation.py`, `documentation.toml`, the docs skill/mirror, policy/brief, exact renderer/plugin/compiler pins and generated CSS/license. Adapt the recipient's product manual, native example checks, preview port, publication identity and proof inventory. Preserve source documents/links and the third-party-only `docs/` boundary. Do not copy Starter's manual into a product, enable CD, install live workflows or infer new Pages/OIDC/network grants. Run recipient docs checks in its full gate.

The candidate boundary transfers atomically: `candidate-partition.yaml`, `bin/check-candidate-partition`, `lib/agentic_starter/candidate_boundaries.py`, candidate/evidence managers, the staged hook, gate inventory, and their behavioral fixtures. Generate the recipient's explicit active inventory and retain only its approved bookkeeping exclusions; never copy the donor's path judgments. The declaration remains active, unclassified tracked files refuse, unclassified nonignored untracked files remain included, and complete-tree delivery receipts remain mandatory. Verify the staged checker by actually tripping it in an isolated fixture. The tiny supported YAML subset and pattern syntax are defined in `policies/orchestration-evidence.md`.

## Gate applicability and parallel execution

Transfer only the checks justified by the receiver's adopted contracts and declared capabilities, keeping each dependency-bearing bundle complete. Record failure mode, oracle, overlap, benefit/cost and unknowns; donor passing results and retention judgments do not establish receiving value. Preserve required security/evidence checks, recipient-local ledgers, history and runtime adaptations. For Python governance tests, transfer the locked pytest-xdist dependency with the supervised runner and behavioral proof of identity/failure/cleanup and nested-pool bounds. Independent tests run concurrently by default; receiver-specific shared-resource groups or focused startup-cost exceptions need explicit reasons. When a receiver first adopts parallel execution, qualify its existing product suite by one full run through the actual parallel runner, not by a serial baseline, and expect to convert object-valued subtest and parameter labels to text (`policies/test-suite-governance.md`). Reuse and native-runner selection travel with the governance bundle (`lib/agentic_starter/test_governance.py`, `lib/agentic_starter/native_suite.py`, `lib/agentic_starter/verification.py`, `bin/check-receipt`, `bin/test-governance`, the `--reuse` lane of `bin/test` and the gate's use of it): the engine transfers unchanged, while the receiver declares its own deliverable's suite as `command` families and turns on its own runner's parallel scheduler. Stored results, member lists, claim bindings, retirement decisions and timings never transfer. Arriving proofs are admitted in the receiver's own ledger with `./bin/test-governance admit`, in one input that names every arriving proof: `tests/proof-plants.json` travels with the tests and supplies the defect to plant for each, so the receiver writes only its own evidence fields and observes each failure itself. A proof with no recorded defect, or one whose recorded text no longer applies to the receiver's adapted file, needs a defect chosen by reading what the proof exercises. A proof that fails a lane the receiver does not carry is adapted to one it does before it is admitted. A receiver that already keeps its own input-keyed reuse replaces it with this one in the same change and records what it retired. No missing-file skip may silently remove a required gate.
