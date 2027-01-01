# Wolf's Agentic Coding Starter Kit

Coding agents lose decisions between sessions, repeat mistakes and can mistake plausible output for proved work. Starter keeps the project’s agreements, evidence and repeatable checks in the repository so each session can continue from verified state.

**[Read the published manual](https://wolfmcnally.github.io/agentic-coding-starter/)**



*An opinionated starting point for building software with AI coding agents.*

**Wolf McNally**

Wolf McNally created and maintains this repository. For a broader guide to agentic methods, terminology, and failure modes, see his [Encyclopedia of Agentic Coding Patterns](https://aipatternbook.com/).

## What this is

This repository is both a working template and a collection of practices for building software with AI coding agents. A project made from it has written briefs, binding policies, a phased plan, independent review roles, repeatable checks, and a durable record of what happened.

The working agreements and evidence live in the repository rather than in one conversation. A new agent session can read the same decisions, rules, and evidence as the previous one.

The kit supports [Claude Code](https://claude.com/claude-code) and [Codex CLI](https://github.com/openai/codex). Claude Code invokes a project skill with a slash, such as `/kickoff`. Codex uses a dollar sign, such as `$kickoff`. The tutorial below uses the Claude Code spelling; Codex users can substitute `$` for `/`.

## Why it exists

Coding agents are good at producing plausible plans, plausible code, and plausible reports that say the work succeeded. Plausible is not the same as correct.

Without a durable project structure, decisions disappear with the conversation, the author grades their own work, and the same mistakes return. This kit moves the important state into files, separates creation from review, and turns failures into lessons that later sessions can use.

## How the methodology works

Methodology work is primary one-shot with commit/push authority after required checks, including teach/learn, without delegated planning/coding or independent review. Product work defaults to eligible-primary planning/coding with bounded advisory review, preferring a permitted cross-provider adviser. Single-provider users get independent same-model instances; constrained primaries retain the delegated approval workflow. See `policies/review-lanes.md` and `policies/role-models.md`.

The complete methodology has [eleven steps](briefs/methodology.md). Four stages are enough to understand the working loop.

### 1. Define

Start with an idea and turn it into a brief. The brief describes what you want to build and why. Architecture notes describe how you intend to build it. Policies state the rules every phase must obey, and the plan divides the work into testable phases.

### 2. Execute

The `kickoff` skill runs one phase at a time. A capable primary instance plans and codes, with independent plan and code advice normally supplied through the other provider. One pass per stage is normal; a second requires a recorded reason, and two is the default maximum; only the operator's single-use exception admits a third code review. The primary decides which findings to adopt. A single-provider environment uses fresh instances of the same model; constrained primaries retain the four-role approval workflow.

### 3. Prove and deliver

The repository runs its checks against the exact implementation the primary accepts. Advice remains associated with the version it inspected; later corrections require fresh checks and a primary assessment, rather than automatic re-review. Objective work closes only when its applicable review contract and the complete test and policy suite are satisfied. Anything that requires product or other human judgment, a manual inspection, or someone to take custody of an artifact still waits for a person. Once the objective work is complete, `kickoff` commits it and fast-forward pushes it when the repository has a suitable upstream. It does not choose remotes or perform destructive Git operations.

The root [candidate-partition.yaml](candidate-partition.yaml) distinguishes implementation-affecting files from bookkeeping. Administrative updates preserve review evidence for unchanged implementation, while both close gates and complete-tree delivery checks remain required.

### 4. Strategize and learn

A fresh `strategist` sub-worker runs automatically by default at two lifecycle boundaries whenever `strategist.auto_after_kickoff` is `true` in `kickoff.yaml`: once after initial product plan creation (`stamp` with concrete phases or cold `teach`/`learn` retrofit) and after each `kickoff` delivery finishes — so you never need to invoke it manually during setup or phase close. Run `/strategist <prompt>` (or `$strategist <prompt>`) whenever you want to query or steer the repository's strategy directly. The strategist audits delivered ground truth and git churn against project briefs and intent, scrutinizes the remaining plan for ways to reach the same goals with less effort, evaluates whether ready phases can run concurrently in isolated git worktrees (merged serially by the orchestrator) or should be serialized, records an append-only report and time-bound watch list under `plan/strategy/`, and commits any bounded `plan/` corrections cleanly on top while staying read-only on product code.

The log records what happened. When an assumption is corrected, work fails, or a result is surprising, Rule One diagnoses the cause before turning it into a reusable lesson. Later maintenance passes can fold recurring lessons into the methodology, revise stale guidance, or remove rules that no longer earn their keep.

## Releases and adoption

Starter's first named baseline is **1.0.0**, with signed annotated tag `v1.0.0` identifying its qualified source commit. [Release notes](RELEASES.md) describe the snapshot; the [release policy](policies/starter-releases.md) defines minor bumps for new features, patch bumps for small fixes/refinements and rare major bumps for rewrites or breaking changes.

Historically Starter-derived repositories without a named adopted baseline are `pre-1.0.0`. Repositories that never adopted the methodology are `outside` and can enter through `teach` from Starter or the equivalent `learn` from the recipient. An actual approved, applied and qualified transfer establishes adoption; a source release or assessment alone does not upgrade a receiver.

## Getting started

You need Git, [`uv`](https://docs.astral.sh/uv/), and either Claude Code or Codex CLI.

Clone the kit and open it in your coding harness:

```bash
git clone https://github.com/wolfmcnally/agentic-coding-starter.git
cd agentic-coding-starter
claude
```

Run `codex` instead of `claude` if you use Codex CLI.

### Start with a seed brief (recommended)

A seed brief is a plain Markdown account of the project you want. It does not need to be a formal specification or settle every question. Include the parts that matter to your project:

- the problem or opportunity
- who the project is for
- what the finished project should do
- important constraints and deliberate non-goals
- platforms, languages, frameworks, or dependencies already chosen
- what success would look like
- open questions or tradeoffs that still need work

You do not have to write it alone. Run `stamp` with no arguments (`/stamp` in Claude Code, `$stamp` in Codex) and it will interview you: what you want to build, its major dependencies, what you want to see working first and in what order, and where the new project should live. It shows you the drafted brief for approval, writes it to `briefs/BRIEF.md` in the new project unless you say otherwise, and then stamps the project onto it.

You can also take your idea to any AI chatbot or coding harness and ask it to interview you. For example:

> Help me turn this project idea into a seed brief. Ask me one question at a time about its users, purpose, behavior, constraints, technology, success criteria, and open questions. Then write the result as Markdown.

Put the finished brief in the otherwise-empty destination for the new project. A simple layout is:

```text
my-project/
└── briefs/
    └── BRIEF.md
```

Then, from this Starter Kit session, run:

```text
/stamp ~/path/to/my-project
```

`stamp` adopts the brief, adds any required metadata, and leaves its body unchanged. It reads the project name, language, dependencies, major phases, and whether the project is a CLI, web app, service, library, or something else from what you wrote. If the brief leaves a necessary choice open, `stamp` asks rather than inventing an answer.

The destination may also contain an existing `.git/` directory, a `.gitignore`, and other Markdown briefs. It must not contain source code or unrelated files. The [bootstrap brief](briefs/agentic-bootstrap.md#seed-briefs) gives the complete seed rules.

### Start from a description

For a quick experiment, give `stamp` a destination and a one-line description:

```text
/stamp ~/path/to/weather-cli "A Rust command-line app that reports the weather for a named city"
```

`stamp` infers what it safely can and asks about anything the description does not settle. It creates a starter brief and an initial phase. Review and expand that brief before beginning serious work.

### Start minimal (upgrade later)

Some projects — a small tool, a research folder, a knowledge base — do not need the whole methodology yet. The [mini-method brief](briefs/mini-method.md) carries a complete minimal `AGENTS.md` in one fenced block: copy it into a new directory and the first agent to read it idempotently sets up a git repository, a `.gitignore`, and `briefs/`, `policies/`, `docs/`, and `bin/` directories with their catalogs. Or ask an agent in this repository to do it:

```text
Set up ~/path/to/my-notes with mini-method
```

When the project outgrows the minimal shape, `/teach` upgrades it in place to the full methodology.

### Run the first phase

`stamp` creates and checks the new repository, makes its initial commit, and leaves remote selection to you. Open the new directory in Claude Code or Codex, then read:

- `briefs/BRIEF.md`, or the entry-point brief you supplied;
- `plan/INDEX.md`, which shows the roadmap and current phase; and
- `plan/phase-1.md`, which describes the first piece of work.

Correct anything `stamp` inferred badly. Then run:

```text
/kickoff
```

With no argument, `kickoff` selects the next phase from the plan. You can also name one:

```text
/kickoff phase 2
```

The orchestrator plans the phase, gets the plan reviewed, implements it, gets the code reviewed, runs the repository's checks, and records the result. If the phase includes something only a person can judge, it stops with a concrete demo or decision instead of claiming success.

## Other useful skills

These are the other commands most users will reach for:

| Skill | What it does |
|---|---|
| `/methodology` | Explains the full methodology or helps scope a new project. |
| `/demo` | Walks through an approved user demo one visible step at a time. |
| `/roles` | Shows or changes which OpenAI/Gemini model and effort perform each role, or toggles post-kickoff strategist invocation. |
| `/strategist` | Invokes a fresh independent strategist sub-worker to audit ground truth against intent, evaluate ready-phase parallelism and worktree merging, update `plan/strategy/` reports, and apply bounded `plan/` corrections. |
| `/learn` | Assesses another repository for practices worth adopting here. |
| `/teach` | Assesses which practices from this repository should move to another one. |
| `/sweep` | Reviews accumulated policies, briefs, skills, and lessons for maintenance. |
| `/ask` | Collects every open decision the agent is holding and asks you all of them at once, with a recommended answer first. |
| `/refactor` | Cleans up code without changing what it does: applies small local improvements, proposes larger ones, and hands off anything that needs a phase. |
| `/discipline` | Audits code or tests for consequential engineering antipatterns (YAGNI, DRY, KISS, non-idiomatic code, unclear intent, defensive overengineering), plans bounded fixes, or applies approved corrections. |
| `/mutate` | Plants small faults in a copy of your changed code and reports which ones the tests miss. It runs only when you ask, because it is slow. |

`learn`, `teach`, and `sweep` present their judgments and wait for approval before changing the affected repository. You normally do not invoke Rule One yourself. When work fails or an assumption is corrected, the agent diagnoses what happened and saves any reusable lesson.

The [project guidance](AGENTS.md#project-specific-skills) lists the full skill set.

## Essential repository map

| Location | Purpose |
|---|---|
| `briefs/` | Product intent, design thinking, research, and methodology. |
| `policies/` | Decisions and rules that every phase must obey. |
| `docs/` | Third-party documentation the project depends on, pinned verbatim and cataloged with its source and dates. |
| `plan/` | Permanent phase definitions and append-only state/owner events, with handwritten discovery context. |
| `project/` | The example deliverable in this repository; a stamped project adapts this to its real software. |
| `.claude/skills/` | Canonical skill definitions used by the supported harnesses. |
| `bin/` | Repeatable setup, test, validation, live phase tracker (`./bin/tracker`), and methodology commands. |
| `log/entries/` | Immutable activity entries; render an ignored local reading view with `bin/multioperator render`. |
| `AGENTS.md` | Regular primary constitution and complete catalogs for coding agents; no top-level CLAUDE alias. |

## Full documentation

- [Read the live user manual](https://wolfmcnally.github.io/agentic-coding-starter/) for the current methodology, skills, commands and documentation workflow. Its [Markdown source](manual/src/index.md) is maintained here; build and open it locally with `./bin/docs`.
- [Wolf's Agentic Coding Starter Kit: An introduction](briefs/methodology-treatise.md) is the general explanation of the repository and its principles.
- [The product brief](briefs/BRIEF.md) defines what this Starter Kit provides, who it is for, and its acceptance criteria.
- [The methodology](briefs/methodology.md) gives the complete eleven-step process and operating doctrine.
- [The strategist role](briefs/strategist-role.md) explains inter-phase oversight, ready-phase parallelism and worktree merging, and durable repo-backed strategy reports.
- [The bootstrap brief](briefs/agentic-bootstrap.md) documents how `stamp` creates and adapts a project.
- [The mini-method brief](briefs/mini-method.md) carries the minimal `AGENTS.md` for projects that do not need the whole methodology.
- [The project guidance](AGENTS.md) contains the complete brief and policy catalogs, project conventions, and agent instructions.
- [The script reference](bin/README.md) documents every deterministic command.
- [The phased plan](plan/INDEX.md) shows the current state of this repository.
- [The EACP pattern map](briefs/eacp-pattern-map.md) connects the repository's structures to patterns in the Encyclopedia of Agentic Coding Patterns.

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
