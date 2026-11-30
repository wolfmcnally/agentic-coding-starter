from __future__ import annotations

import contextlib
import io
import os
import re
import runpy
import shutil
import subprocess
from pathlib import Path

import pytest
from test_check_catalogs import RESOURCES

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTATION_PINS = {
    "mdbook-0.4.50",
    "mdbook-admonish-1.19.0",
    "diataxis-reader-needs.txt",
    "writethedocs-docs-as-code.txt",
    "w3c-accessible-writing.txt",
}


def _normalized(path: Path) -> str:
    return " ".join(path.read_text().split())


POLICY = _normalized(REPO_ROOT / "policies" / "build-gates.md")
COMMIT_STAGING_POLICY = _normalized(REPO_ROOT / "policies" / "commit-staging.md")
MECHANISTIC_POLICY = _normalized(REPO_ROOT / "policies" / "mechanistic-vs-intelligence.md")
ORCHESTRATION_POLICY = _normalized(REPO_ROOT / "policies" / "orchestration-evidence.md")
ANONYMIZATION_POLICY = _normalized(REPO_ROOT / "policies" / "anonymize-log-references.md")
INCREMENTAL_BRIEF = _normalized(REPO_ROOT / "briefs" / "incremental-orchestration.md")
METHODOLOGY_BRIEF = _normalized(REPO_ROOT / "briefs" / "methodology.md")
RULE_ONE_BRIEF = _normalized(REPO_ROOT / "briefs" / "rule-one-diagnostic-learning.md")
BOOTSTRAP_BRIEF = _normalized(REPO_ROOT / "briefs" / "agentic-bootstrap.md")
CLAUDE = _normalized(REPO_ROOT / "AGENTS.md")
KICKOFF = _normalized(REPO_ROOT / ".claude" / "skills" / "kickoff" / "SKILL.md")
METHODOLOGY = _normalized(REPO_ROOT / ".claude" / "skills" / "methodology" / "SKILL.md")
RULE_ONE = _normalized(REPO_ROOT / ".claude" / "skills" / "rule-one" / "SKILL.md")
PLANNER = _normalized(REPO_ROOT / ".claude" / "agents" / "phase-planner.md")
PLAN_REVIEWER = _normalized(REPO_ROOT / ".claude" / "agents" / "plan-reviewer.md")
CODER = _normalized(REPO_ROOT / ".claude" / "agents" / "phase-coder.md")
CODE_CRITIC = _normalized(REPO_ROOT / ".claude" / "agents" / "code-critic.md")
LEARN = _normalized(REPO_ROOT / ".claude" / "skills" / "learn" / "SKILL.md")
TEACH = _normalized(REPO_ROOT / ".claude" / "skills" / "teach" / "SKILL.md")
STAMP = _normalized(REPO_ROOT / ".claude" / "skills" / "stamp" / "SKILL.md")
DEMO = _normalized(REPO_ROOT / ".claude" / "skills" / "demo" / "SKILL.md")
TREATISE = _normalized(REPO_ROOT / ".claude" / "skills" / "treatise" / "SKILL.md")
ASK = _normalized(REPO_ROOT / ".claude" / "skills" / "ask" / "SKILL.md")
RESEARCH_POLICY = _normalized(REPO_ROOT / "policies" / "research-authority.md")
VERIFICATION_POLICY = _normalized(REPO_ROOT / "policies" / "verification-discipline.md")
TREATISE_POLICY = _normalized(REPO_ROOT / "policies" / "treatise.md")
USER_DEMO_POLICY = _normalized(REPO_ROOT / "policies" / "user-demo-protocols.md")
TEST_GOVERNANCE_POLICY = _normalized(REPO_ROOT / "policies" / "test-suite-governance.md")
TEST_GOVERNANCE_BRIEF = _normalized(REPO_ROOT / "briefs" / "test-suite-value-governance.md")


def test_proof_estate_governance_propagates_without_local_judgments() -> None:
    required = (
        "briefs/test-suite-value-governance.md",
        "policies/test-suite-governance.md",
        "bin/test-governance",
        "lib/agentic_starter/test_governance.py",
        "tests/test_test_governance.py",
        "tests/test_pre_commit.py",
        "reports/test-governance/README.md",
    )
    for phrase in required:
        for document in (LEARN, TEACH, STAMP, BOOTSTRAP_BRIEF):
            assert phrase in document, f"{phrase} missing from a transfer authority"
    for document in (
        TEST_GOVERNANCE_POLICY,
        TEST_GOVERNANCE_BRIEF,
        LEARN,
        TEACH,
        STAMP,
        BOOTSTRAP_BRIEF,
    ):
        assert "local" in document or "recipient" in document
        assert "full" in document
    # A later mention does not repair an incorrect executable preflight inventory.
    preflight = STAMP.split("## Pre-flight checks", 1)[1].split("## Seed briefs", 1)[0]
    assert "`bin/test-governance` exist and are executable" in preflight
    assert "Never copy donor family choices" in LEARN
    assert "Never seed the target" in TEACH
    assert "generated from the destination rather than copied" in STAMP


def test_every_universal_skill_propagates_with_its_codex_mirror(tmp_path: Path) -> None:
    """Every canonical skill except starter-only `stamp` reaches a derived project.

    `bin/check-harness-parity` fails closed on a canonical skill with no
    `.agents/skills` mirror, so a skill named in the transfer documents without
    its symlink breaks the destination's gate exactly as a missing skill does.
    """
    canonical_root = REPO_ROOT / ".claude" / "skills"
    universal = sorted(
        item.name for item in canonical_root.iterdir() if item.is_dir() and item.name != "stamp"
    )
    assert "plain" in universal, "the operator register is a universal skill"
    assert "ask" in universal, "the operator-invoked decision inventory is a universal skill"
    assert "refactor" in universal, "the behavior-preserving cleanup pass is a universal skill"
    for skill in universal:
        canonical = f".claude/skills/{skill}/SKILL.md"
        mirror = f".agents/skills/{skill}"
        for document in (STAMP, BOOTSTRAP_BRIEF):
            if skill == "kickoff":
                assert ".claude/skills/kickoff/`" in document
                for resource in ("SKILL.md", *RESOURCES):
                    assert f"`{resource}`" in document
            else:
                assert canonical in document, f"{skill} missing from a transfer document"
            assert mirror in document, f"{skill} mirror missing from a transfer document"
        assert skill in TEACH

    skill_path = ".claude/skills/rule-one/SKILL.md"
    brief_name = "rule-one-diagnostic-learning.md"
    assert "name: rule-one" in RULE_ONE
    assert "symptom, not a diagnosis" in RULE_ONE
    assert skill_path in RULE_ONE_BRIEF
    for surface in (
        CLAUDE,
        METHODOLOGY_BRIEF,
        METHODOLOGY,
        LEARN,
        TEACH,
        STAMP,
        BOOTSTRAP_BRIEF,
    ):
        assert skill_path in surface
        assert brief_name in surface
    assert "Rule One learning is atomic" in LEARN
    assert "Rule One teaching is atomic" in TEACH
    assert "one member absent" in LEARN
    assert "one member absent" in TEACH

    ask_path = ".claude/skills/ask/SKILL.md"
    assert "name: ask" in ASK
    assert "disable-model-invocation: true" in ASK, "ask is operator-invoked only"
    assert "$ARGUMENTS" in ASK
    assert "unavailable in the current mode" in ASK, "ask needs the mode fallback"
    planning = _normalized(REPO_ROOT / ".claude/skills/kickoff/planning.md")
    for surface in (CLAUDE, planning, PLAN_REVIEWER, STAMP, TEACH, BOOTSTRAP_BRIEF):
        assert ask_path in surface or "ask/SKILL.md" in surface, "ask missing from a citing surface"
    assert "AFK" not in KICKOFF, "kickoff must not cite a machine-global unattended protocol"
    ask_mirror = REPO_ROOT / ".agents" / "skills" / "ask"
    assert ask_mirror.is_symlink()
    assert ask_mirror.readlink().as_posix() == "../../.claude/skills/ask"
    assert (ask_mirror / "SKILL.md").is_file()

    mirror = REPO_ROOT / ".agents" / "skills" / "rule-one"
    assert mirror.is_symlink()
    assert mirror.readlink().as_posix() == "../../.claude/skills/rule-one"
    assert (mirror / "SKILL.md").is_file()
    _exercise_transfer_recipes(tmp_path)
    _exercise_owned_contract(
        tmp_path / "phase-entry",
        "preflight.md",
        (
            "An active phase must be named explicitly to resume; "
            "selection never transfers ownership.",
            "A coherent change stays intact.",
            "An unresolved consequential decision goes to the operator before implementation; "
            "it is not a private choice delegated to the coder.",
        ),
    )
    _exercise_owned_contract(
        tmp_path / "decisions",
        "planning.md",
        (
            "**If `REVISE` and any finding is `blocked-owner`**: "
            "do not re-run the planner on that finding",
        ),
    )
    _exercise_owned_contract(
        tmp_path / "recovery",
        "recovery.md",
        (
            "$TELEMETRY_TOOL park-open --phase",
            "normally an additional sub-phase of the current phase",
            "If the operator chooses **inter-phase implementation without formal review**",
            "No new permission, worker or review allowance follows from the route.",
            "Read [acceptance.md](acceptance.md) before validation and [close.md](close.md) "
            "before terminal bookkeeping, the handoff gate or delivery.",
        ),
    )


def _assert_owned_contract(root: Path, resource: str, clauses: tuple[str, ...]) -> None:
    entry = root / ".claude/skills/kickoff/SKILL.md"
    rows = [line.split("|") for line in entry.read_text().splitlines() if line.startswith("|")]
    assert any(
        len(row) == 5
        and row[2].strip() == f"[{resource}]({resource})"
        and row[3].strip().startswith("Read before ")
        for row in rows
    ), f"{resource}: no operative entry row"
    owner = " ".join((entry.parent / resource).read_text().split())
    for clause in clauses:
        assert clause in owner, f"{resource}: missing owned obligation: {clause}"


def _exercise_owned_contract(tmp_path: Path, resource: str, clauses: tuple[str, ...]) -> None:
    """Exact obligation witnesses; contextual meaning still belongs to review."""
    skill = tmp_path / ".claude/skills/kickoff"
    shutil.copytree(REPO_ROOT / ".claude/skills/kickoff", skill)
    _assert_owned_contract(tmp_path, resource, clauses)
    owner = skill / resource
    original = owner.read_text()
    entry = skill / "SKILL.md"
    entry.write_text(entry.read_text() + "\nUnrelated quotation: " + " ".join(clauses) + "\n")
    for clause in clauses:
        owner.write_text(" ".join(original.split()).replace(clause, "Obligation withdrawn."))
        with pytest.raises(AssertionError, match=f"{resource}: missing owned obligation"):
            _assert_owned_contract(tmp_path, resource, clauses)
    owner.write_text(original)
    _assert_owned_contract(tmp_path, resource, clauses)


def _exercise_transfer_recipes(tmp_path: Path) -> None:
    stamp = (REPO_ROOT / ".claude/skills/stamp/SKILL.md").read_text()
    bootstrap = (REPO_ROOT / "briefs/agentic-bootstrap.md").read_text()
    # Keep these inventories independent: agreement elsewhere cannot fill a gap.
    recipes = (
        (
            "stamp",
            stamp.split("**Load-bearing members", 1)[1].split("The candidate-identity", 1)[0],
            stamp.split("**Starter-only — leave behind:**", 1)[1].split("Everything else", 1)[0],
            stamp.split("**Universal surfaces — copy the whole directory:**", 1)[1].split(
                "**Starter-only", 1
            )[0],
        ),
        (
            "bootstrap",
            bootstrap.split("### 2a.", 1)[1].split("### 2b.", 1)[0],
            bootstrap.split("### 2c.", 1)[1].split("If in doubt", 1)[0],
            bootstrap.split("### 2a.", 1)[1].split("### 2b.", 1)[0],
        ),
    )
    for name, inventory, exclusions, surfaces in recipes:
        resource_row = next(
            line for line in inventory.splitlines() if "`.claude/skills/kickoff/`" in line
        )
        assert "SKILL.md" in inventory, f"{name}: entry missing from inventory"
        for resource in RESOURCES:
            assert f"`{resource}`" in resource_row, f"{name}: resource inventory lacks {resource}"
        assert "docs/README.md" in surfaces
        assert "shared software-documentation baseline" in surfaces
        assert "briefs/astra-era-development.md" in exclusions
        assert "tests/test_starter_migration_history.py" in exclusions, (
            f"{name}: history proof not excluded"
        )
        excluded_briefs = set(re.findall(r"briefs/([\w.-]+\.md)", exclusions))
        destination = tmp_path / name
        for skill in sorted((REPO_ROOT / ".claude/skills").iterdir()):
            if not skill.is_dir() or skill.name == "stamp":
                continue
            shutil.copytree(skill, destination / ".claude/skills" / skill.name)
            link = destination / ".agents/skills" / skill.name
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(f"../../.claude/skills/{skill.name}", target_is_directory=True)
        shutil.copytree(
            REPO_ROOT / "briefs",
            destination / "briefs",
            ignore=shutil.ignore_patterns(*excluded_briefs),
        )
        (destination / "docs").mkdir()
        catalog = (REPO_ROOT / "docs/README.md").read_text().splitlines(keepends=True)
        table_rows = [line for line in catalog if line.startswith("|")]
        header = "".join(line for line in catalog if not line.startswith("|"))
        header += "".join(table_rows[:2])
        header += "".join(
            row for row in table_rows[2:] if any(f"]({pin}" in row for pin in DOCUMENTATION_PINS)
        )
        (destination / "docs/README.md").write_text(header)
        for pin_name in DOCUMENTATION_PINS:
            source = REPO_ROOT / "docs" / pin_name
            target = destination / "docs" / pin_name
            if source.is_dir():
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
        for module in ("workflow.py", "advisory.py"):
            relative = "lib/agentic_starter/" + module
            assert relative in inventory, f"{name}: missing workflow runtime {relative}"
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / relative, target)
        copied = runpy.run_path(str(destination / "lib/agentic_starter/workflow.py"))
        import copy

        pins = {
            "role_models": {
                "default": {
                    role: {"model": "default"}
                    for role in ("planner", "reviewer", "coder", "critic")
                }
            },
            "workflow": copy.deepcopy(copied["DEFAULT_WORKFLOW"]),
        }
        pins["workflow"]["allowed_harnesses"] = ["codex"]
        resolved = copied["resolve"](pins, "codex")
        assert resolved["mode"] == "primary"
        assert resolved["roles"]["coder"]["execution"] == "inline"
        assert resolved["roles"]["critic"]["model"] == "sol"
        for skill_name in ("teach", "learn"):
            transfer = (destination / ".claude/skills" / skill_name / "SKILL.md").read_text()
            assert "No delegated planning/coding, independent review/critique" in transfer
            assert "commit and fast-forward push" in transfer
            assert "## Stage 4 — Approve (gate)" in transfer
            assert "**Approval is mandatory.**" in transfer
            assert "already-authorized" not in transfer
        _assert_transferred_resources(destination)
        _assert_transfer_exclusions(destination)
        for resource in RESOURCES:
            target = destination / ".claude/skills/kickoff" / resource
            body = target.read_bytes()
            target.unlink()
            with pytest.raises(AssertionError, match=f"missing resource {resource}"):
                _assert_transferred_resources(destination)
            target.write_bytes(body)
        leaked = destination / "briefs/astra-era-development.md"
        shutil.copy2(REPO_ROOT / "briefs/astra-era-development.md", leaked)
        with pytest.raises(AssertionError, match="local Astra authority"):
            _assert_transfer_exclusions(destination)
        leaked.unlink()
        pin = destination / "docs/template-pin.md"
        pin.write_text("# Template-only pin\n")
        with pytest.raises(AssertionError, match="template pins"):
            _assert_transfer_exclusions(destination)
        pin.unlink()
        _assert_transferred_resources(destination)
        _assert_transfer_exclusions(destination)


def _assert_transferred_resources(destination: Path) -> None:
    canonical = destination / ".claude/skills/kickoff"
    mirror = destination / ".agents/skills/kickoff"
    assert mirror.is_symlink()
    assert mirror.readlink().as_posix() == "../../.claude/skills/kickoff"
    for resource in ("SKILL.md", *RESOURCES):
        assert (canonical / resource).is_file(), f"missing resource {resource}"
        expected = (REPO_ROOT / ".claude/skills/kickoff" / resource).read_bytes()
        assert (canonical / resource).read_bytes() == expected
        assert (mirror / resource).read_bytes() == expected
    for resource in RESOURCES:
        _assert_owned_contract(destination, resource, ())


def _assert_transfer_exclusions(destination: Path) -> None:
    assert not (destination / "briefs/astra-era-development.md").exists(), "local Astra authority"
    assert not (destination / ".claude/skills/stamp").exists(), "local stamp skill"
    entries = {item.name for item in (destination / "docs").iterdir()}
    assert entries == {"README.md"} | DOCUMENTATION_PINS, "template pins"
    rows = [
        line
        for line in (destination / "docs/README.md").read_text().splitlines()
        if line.startswith("|")
    ]
    assert len(rows) == 2 + len(DOCUMENTATION_PINS), "template catalog rows"


def _stamp_copy_rule() -> tuple[list[str], list[str]]:
    """The surfaces `stamp` copies and the entries it leaves behind, read from the skill."""
    stamp = (REPO_ROOT / ".claude/skills/stamp/SKILL.md").read_text()
    surface_text = stamp.split("**Universal surfaces — copy the whole directory:**", 1)[1]
    surface_text = surface_text.split("**Starter-only", 1)[0]
    surfaces = [
        token
        for line in surface_text.splitlines()
        if line.startswith("- ")
        for token in re.findall(r"`([^`]+)`", line.split(" — ", 1)[0])
    ]
    table = stamp.split("**Starter-only — leave behind:**", 1)[1].split("Everything else", 1)[0]
    exclusions: list[str] = []
    for line in table.splitlines():
        cells = line.split("|")
        if len(cells) < 3 or set(cells[1].strip()) <= {"-"} or cells[1].strip() == "Entry":
            continue
        for token in re.findall(r"`([^`]+)`", re.sub(r"\([^)]*\)", "", cells[1])):
            braces = re.fullmatch(r"(.*)\{([^}]+)\}(.*)", token)
            exclusions += (
                [braces[1] + option + braces[3] for option in braces[2].split(",")]
                if braces
                else [token]
            )
    return surfaces, exclusions


def _specificity(path: str, entries: list[str]) -> int:
    """Length of the longest entry naming this path: a file exactly, or a directory above it."""
    lengths = [
        len(entry)
        for entry in entries
        if path == entry or path.startswith(entry if entry.endswith("/") else entry + "/")
    ]
    return max(lengths, default=0)


def test_the_mechanical_copy_is_closed_over_links_and_fixtures() -> None:
    """Whatever `stamp` copies must not depend on what it leaves behind.

    The denylist is kept by hand, and content is added to the template by changes
    that never open the skill. This performs the skill's own copy rule over the
    live tree and refuses the three ways such an addition has reached a stamped
    project: a copied document linking a file that stayed behind, a copied fixture
    no copied file uses, and the template's own dated history.
    """
    surfaces, exclusions = _stamp_copy_rule()
    assert {"policies/", "tests/", "reports/test-governance/README.md"} <= set(surfaces)
    assert {".claude/skills/stamp/", "briefs/astra-era-development.md"} <= set(exclusions)
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO_ROOT,
        capture_output=True,
        check=True,
    ).stdout.decode()
    tracked = [path for path in listed.split("\0") if path and (REPO_ROOT / path).exists()]
    travelling = {
        path for path in tracked if _specificity(path, surfaces) > _specificity(path, exclusions)
    }
    assert "policies/role-models.md" in travelling
    assert ".claude/skills/stamp/SKILL.md" not in travelling
    assert "reports/test-governance/README.md" in travelling
    assert "reports/test-governance/starter-reset.jsonl" not in travelling

    # Authored or generated in the destination, so a link to them resolves there.
    fresh = [
        "AGENTS.md",
        "README.md",
        "log/",
        "collaboration/",
        "plan/",
        "project/",
        "briefs/BRIEF.md",
        "lessons/",
        "lessons-archived/",
        "user-actions/",
        "user-actions-archived/",
        ".agents/skills/",
        "tests/proof-estate.yaml",
        "reports/test-governance/",
    ]
    # The skill deletes the starter-only passages of these files after copying them.
    adapted = {"bin/README.md", ".claude/agents/code-critic.md", "docs/README.md"}
    stamp = (REPO_ROOT / ".claude/skills/stamp/SKILL.md").read_text()
    assert all(f"`{name}`" in stamp for name in adapted)
    directories = {str(parent) for path in travelling for parent in Path(path).parents}

    def dangling(source: str, text: str) -> list[str]:
        prose = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[^\n]*$", "", text)
        prose = re.sub(r"`[^`\n]*`", "", prose)
        found = []
        for destination in re.findall(r"\]\(([^)\s]+)\)", prose):
            target = destination.split("#", 1)[0]
            if not target or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target) or "<" in target:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(source), target))
            if resolved.startswith(".."):
                continue
            arrives = (
                resolved in travelling
                or resolved in directories
                or _specificity(resolved, fresh) > 0
                or resolved + "/" in fresh
            )
            if not arrives:
                found.append(f"{source} -> {resolved}")
        return found

    broken = [
        item
        for path in sorted(travelling - adapted)
        if path.endswith(".md")
        for item in dangling(path, (REPO_ROOT / path).read_text())
    ]
    assert not broken, "copied documents link files the stamp leaves behind: " + "; ".join(broken)
    control = dangling("policies/x.md", "See [the brief](../briefs/astra-era-development.md#a).")
    assert control == ["policies/x.md -> briefs/astra-era-development.md"]

    users = [
        (REPO_ROOT / path).read_text(errors="replace")
        for path in travelling
        if not path.startswith(("tests/fixtures/", "reports/"))
    ]
    fixtures = sorted(
        {path.split("/")[2] for path in travelling if path.startswith("tests/fixtures/")}
    )
    assert "astra_evaluation" not in fixtures and "execution_telemetry" in fixtures
    unused = [name for name in fixtures if not any(name in text for text in users)]
    assert not unused, f"copied fixtures no copied file uses: {unused}"

    dated = sorted(path for path in travelling if re.search(r"/\d{4}-\d{2}-\d{2}/", path))
    assert not dated, f"the template's dated history would travel: {dated[:3]}"
    assert "EXECUTION_LOG.jsonl" not in travelling
    contract = (REPO_ROOT / "reports/test-governance/README.md").read_text()
    assert not re.search(r"\b20\d\d-\d\d-\d\d\b", contract), "the report contract carries results"


def test_every_gate_required_executable_propagates() -> None:
    """`bin/check` names the executables it refuses to start without.

    That list is the authority: a transfer document that omits one produces a
    destination whose gate exits before running a single check. Reading the
    requirement out of `bin/check` keeps this test honest when the list grows.
    """
    check = (REPO_ROOT / "bin" / "check").read_text()
    marker = "for evidence_executable in \\\n"
    start = check.index(marker) + len(marker)
    end = check.index("; do", start)
    required = check[start:end].replace("\\\n", " ").split()
    assert len(required) >= 14, required
    starter_only = {"check-anonymization.sh"}
    for name in required:
        if name in starter_only:
            continue
        for document in (STAMP, BOOTSTRAP_BRIEF, TEACH):
            assert f"bin/{name}" in document, f"bin/{name} missing from a transfer document"

    control_plane = (
        "candidate-partition.yaml",
        "bin/check-candidate-partition",
        "briefs/deterministic-orchestration-control-plane.md",
        "policies/orchestration-control-plane.md",
        "lib/agentic_starter/candidate_boundaries.py",
        "lib/agentic_starter/input_io.py",
        "lib/agentic_starter/kickoff_runbook.py",
        "lib/agentic_starter/workflow.py",
        "lib/agentic_starter/advisory.py",
        "lib/agentic_starter/log_blocks.py",
        "tests/test_kickoff_control_plane.py",
        "tests/test_log_control_plane.py",
    )
    for path in control_plane:
        for document in (LEARN, TEACH, STAMP, BOOTSTRAP_BRIEF):
            assert path in document, f"{path} missing from a transfer authority"


def test_research_authority_contract_propagates_and_stays_allow_by_default(
    tmp_path: Path,
) -> None:
    assert "allow-by-default" in RESEARCH_POLICY
    assert "same-host structural neighbors" in RESEARCH_POLICY
    assert "GET" in RESEARCH_POLICY
    for document in (STAMP, TEACH, BOOTSTRAP_BRIEF):
        assert "research" in document
    for role in (PLANNER, PLAN_REVIEWER):
        assert "originate" in role and "retriev" in role
    for role in (CODER, CODE_CRITIC):
        assert "Do not originate" in role
    _exercise_owned_contract(
        tmp_path / "preflight",
        "preflight.md",
        (
            "Run `./bin/kickoff-config show research`",
            "coder and critic may retrieve plan/brief-identified resources and same-host "
            "structural neighbors but may not originate searches.",
            "Installed MCP servers and plugins remain available by default unless the project "
            "or phase explicitly narrows them.",
        ),
    )
    _exercise_owned_contract(
        tmp_path / "dispatch",
        "dispatch.md",
        (
            "the watcher supplies research/access directives, schemas, credential handling, "
            "routing and budgets; never reconstruct weaker substitutes from memory.",
            "Native dispatches use the generated `span-recipe` commands and the same resolved "
            "research directive and output contract.",
        ),
    )


def test_material_review_counts_are_reproducible(tmp_path: Path) -> None:
    assert "Material counts are reproducible" in VERIFICATION_POLICY
    for document in (PLAN_REVIEWER, CODE_CRITIC):
        assert "material count" in document
        assert "exact command or deterministic procedure" in document
    _exercise_owned_contract(
        tmp_path,
        "close.md",
        (
            "Every material count carries the exact command or deterministic procedure that "
            "produced it; a relayed number is remeasured or attributed plainly as unverified",
        ),
    )
    _exercise_published_timing(tmp_path / "published-timing")


def _exercise_published_timing(published: Path) -> None:
    """The starter-only guard accepts real rendered metrics and rejects commit refs."""
    renderer = runpy.run_path(str(REPO_ROOT / "bin/kickoff-evidence"))["print_timing_markdown"]
    projection = {
        "trace_id": "d" * 32,
        "outcome": "success",
        "makespan_ns": 1,
        "intelligence_ns": 1,
        "gate_ns": 0,
        "reconciliation_ns": 0,
        "wait_ns": 0,
        "retry_ns": 0,
        "failed_ns": 0,
        "unattributed_ns": 0,
        "overlap_note": "Category totals are interval unions and may overlap.",
        "slowest_spans": [],
        "telemetry_incomplete": [],
        "derived_review_metrics": [],
    }
    normal = io.StringIO()
    with contextlib.redirect_stdout(normal):
        renderer(projection)
    published.mkdir()
    subprocess.run(["git", "init", "-b", "master"], cwd=published, check=True, capture_output=True)
    report = published / "LOG.md"
    # Optional records carry separate opaque span identifiers. Exercise their
    # rendering without falsifying the real trace used by the CLI above.
    overlay = dict(projection)
    overlay["telemetry_incomplete"] = [
        {
            "operation": "role.plan",
            "attempt": 1,
            "span_id": "b" * 32,
            "missing_fields": ["first_event_seconds"],
            "cause": "Fixture metadata absent.",
        }
    ]
    overlay["derived_review_metrics"] = [
        {
            "operation": "role.plan-review",
            "attempt": 1,
            "span_id": "c" * 32,
            "corroborated": False,
            "superseded": False,
            "refusal_class": "fixture",
            "findings_reported": 0,
            "actionable_findings": 0,
            "cause": "Fixture overlay.",
        }
    ]
    rendered = io.StringIO()
    with contextlib.redirect_stdout(rendered):
        renderer(overlay)
    combined = normal.getvalue() + "\n" + rendered.getvalue()
    assert "b" * 32 in combined and "c" * 32 in combined
    assert "Telemetry-incomplete role attempts" in combined
    assert "Derived review convergence metrics" in combined
    report.write_text(combined)
    subprocess.run(["git", "add", "LOG.md"], cwd=published, check=True)
    anonymized = subprocess.run(
        [str(REPO_ROOT / "bin/check-anonymization.sh")],
        cwd=published,
        capture_output=True,
        text=True,
        check=False,
    )
    assert anonymized.returncode == 0, anonymized.stdout + anonymized.stderr
    report.write_text(combined + "\ncommit " + "a" * 40 + "\n")
    rejected = subprocess.run(
        [str(REPO_ROOT / "bin/check-anonymization.sh")],
        cwd=published,
        capture_output=True,
        text=True,
        check=False,
    )
    assert rejected.returncode == 1
    assert "Commit-SHA-like tokens" in rejected.stdout


def test_leak_scan_reads_new_files_before_they_are_staged(tmp_path: Path) -> None:
    """A new file is scanned while still untracked; an ignored one is not.

    The full gate can run before a delivery is staged, so a scan that read
    only tracked content would print its clean line over files it never saw.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-b", "master"], cwd=repo, check=True, capture_output=True)
    (repo / ".gitignore").write_text("ignored.md\n")
    subprocess.run(["git", "add", ".gitignore"], cwd=repo, check=True)
    leak = "commit " + "a" * 40 + "\n"
    scan = [str(REPO_ROOT / "bin/check-anonymization.sh")]

    (repo / "ignored.md").write_text(leak)
    clean = subprocess.run(scan, cwd=repo, capture_output=True, text=True, check=False)
    assert clean.returncode == 0, clean.stdout + clean.stderr

    (repo / "new.md").write_text(leak)
    rejected = subprocess.run(scan, cwd=repo, capture_output=True, text=True, check=False)
    assert rejected.returncode == 1, rejected.stdout + rejected.stderr
    assert "new.md" in rejected.stdout
    assert "ignored.md" not in rejected.stdout


def _cargo_output_recipe() -> str:
    text = (REPO_ROOT / ".claude/skills/stamp/SKILL.md").read_text()
    return (
        text.split("<!-- cargo-output-recipe -->", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
    )


def test_rust_profile_owns_output_across_checkouts(tmp_path: Path) -> None:
    """Exercise the actual stamp recipe, not a separately maintained imitation."""
    import tomllib

    recipe = _cargo_output_recipe()
    cargo = shutil.which("cargo")
    assert cargo is not None, "RUST PROFILE QUALIFICATION NEEDS EXISTING CARGO"
    pin = tomllib.loads((REPO_ROOT / "documentation.toml").read_text())["tools"]["rust"]
    shared = tmp_path / "shared"
    shared.mkdir()
    sentinel = shared / "preexisting-artifact"
    sentinel.write_bytes(b"Preserve unrelated incremental bytes\x00")
    original = sentinel.read_bytes()
    roots = []
    for name, answer in (("good-copy", 42), ("bad-copy", 0)):
        root = tmp_path / name
        project = root / "project"
        (project / "src").mkdir(parents=True)
        (project / "Cargo.toml").write_text(
            '[package]\nname = "output-probe"\nversion = "0.0.0"\nedition = "2021"\n'
        )
        (project / "Cargo.lock").write_text(
            'version = 4\n\n[[package]]\nname = "output-probe"\nversion = "0.0.0"\n'
        )
        (project / "rust-toolchain.toml").write_text(f'[toolchain]\nchannel = "{pin}"\n')
        (project / "src/lib.rs").write_text(
            f"pub fn answer() -> u8 {{ {answer} }}\n"
            "#[test] fn verdict_probe() { assert_eq!(answer(), 42); }\n"
        )
        roots.append(root)

    def invoke(
        root: Path, ambient: str | None, *, build: bool = False
    ) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.update(RUSTUP_AUTO_INSTALL="0", RUSTUP_TOOLCHAIN=pin, CARGO_NET_OFFLINE="true")
        env.pop("CARGO_TARGET_DIR", None)
        if ambient is not None:
            env["CARGO_TARGET_DIR"] = ambient
        command = recipe + '\nrepo_root="$1"\nrust_project_root="$1/project"\n'
        command += (
            'cargo_output_init\ncargo_output_init\nprintf "TARGET=%s\\n" "$CARGO_TARGET_DIR"\n'
        )
        if build:
            command += (
                'cd "$rust_project_root"\n"$2" --version\n'
                'exec "$2" test --locked --offline --quiet\n'
            )
        return subprocess.run(
            ["/bin/bash", "-eu", "-o", "pipefail", "-c", command, "fixture", str(root), cargo],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
        )

    def target(result: subprocess.CompletedProcess[str]) -> Path:
        assert result.stdout.startswith("TARGET="), result.stderr
        return Path(result.stdout.splitlines()[0].removeprefix("TARGET="))

    default = invoke(roots[0], None)
    assert default.returncode == 0 and target(default) == roots[0] / "project/target", (
        "CARGO OUTPUT DEFAULT LOST: " + default.stderr
    )
    first, second = (invoke(root, str(shared)) for root in roots)
    assert first.returncode == second.returncode == 0
    selected = target(first)
    assert selected != shared and selected != target(second), "CARGO OUTPUT ISOLATION LOST"
    assert selected.is_relative_to(shared), "CARGO OUTPUT ESCAPED AMBIENT BASE"
    assert target(invoke(roots[0], str(selected))) == selected, "CARGO OUTPUT REENTRY NESTED"
    alias = tmp_path / "alias"
    alias.symlink_to(roots[0], target_is_directory=True)
    assert target(invoke(alias, str(shared))) == selected, "CARGO OUTPUT SYMLINK IDENTITY DRIFT"
    relative = invoke(roots[0], "../../shared")
    assert target(relative).resolve() == selected.resolve(), "CARGO OUTPUT RELATIVE BASE DRIFT"
    # Both contamination directions, same crate identity; no global/shared clean is used.
    for index in (0, 1, 1, 0):
        observed = invoke(roots[index], str(shared), build=True)
        assert target(observed) != shared, "CARGO OUTPUT ISOLATION LOST"
        assert observed.returncode == (0 if index == 0 else 101), (
            "CARGO OUTPUT VERDICT CONTAMINATED: " + observed.stdout + observed.stderr
        )
        assert f"cargo {pin} " in observed.stdout, "CARGO OUTPUT TOOLCHAIN DRIFT"
        assert "warning:" not in observed.stdout + observed.stderr, (
            "CARGO OUTPUT UNREVIEWED WARNING: " + observed.stdout + observed.stderr
        )
    assert sentinel.read_bytes() == original, "CARGO OUTPUT MUTATED SHARED ARTIFACT"
    assert not (shared / "debug").exists(), "CARGO OUTPUT USED UNSCOPED SHARED BUILD"


def test_travelling_migration_proofs_run_without_donor_history(tmp_path: Path) -> None:
    """A real fresh zero-history root runs the whole portable module, not collection."""
    import json
    import sys

    from structured_fixtures import create_records

    surfaces, exclusions = _stamp_copy_rule()
    local = "tests/test_starter_migration_history.py"
    assert _specificity(local, exclusions) >= _specificity(local, surfaces), (
        "STAMP COPIES DONOR HISTORY PROOF"
    )
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    for directory in ("bin", "tests", "policies"):
        (fresh / directory).mkdir()
    for relative in (
        "bin/multioperator",
        "bin/check-harness-parity",
        "bin/normalize-final-newline",
        "tests/test_multioperator.py",
        "tests/test_log_control_plane.py",
        "tests/structured_fixtures.py",
        "policies/multi-operator-migration.md",
    ):
        shutil.copy2(REPO_ROOT / relative, fresh / relative)
    shutil.copytree(REPO_ROOT / "lib", fresh / "lib", ignore=shutil.ignore_patterns("__pycache__"))
    interpreter = fresh / "bin/python"
    interpreter.write_text("#!/bin/sh\nexec " + repr(sys.executable) + ' "$@"\n')
    interpreter.chmod(0o755)
    create_records(fresh, {"fresh-work-package": {"state": "next"}})
    manifest = fresh / "collaboration/manifest.json"
    original = manifest.read_bytes()
    assert "source_commit" not in json.loads(original)
    assert not (fresh / local).exists()
    module = (fresh / "tests/test_multioperator.py").read_text()
    assert "test_starter_migration_history" not in module, "PORTABLE PROOF IMPORTS LOCAL HISTORY"
    env = {**os.environ, "UV_OFFLINE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    child = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_multioperator.py", "-q"],
        cwd=fresh,
        env=env,
        capture_output=True,
        text=True,
    )
    assert child.returncode == 0 and "12 passed" in child.stdout, (
        "FRESH SCAFFOLD MIGRATION PROOFS FAILED: " + child.stdout + child.stderr
    )
    assert manifest.read_bytes() == original, "PORTABLE PROOFS FABRICATED DONOR PROVENANCE"


def test_optional_cross_harness_coordination_stays_optional(tmp_path: Path) -> None:
    """Instruction contract: prefer supported coordination without making it a dependency.

    Risk: dispatch retains the old unconditional direct-launch preference, or optional
    absence turns into a new gate. The owning instructions are the interface being
    changed, so clause withdrawal at that owner is the cheapest independent oracle;
    this does not qualify a runtime adapter or a live host. Finite filesystem copies,
    no model, provider, service, credentials or new production seam.
    """
    policy = _normalized(REPO_ROOT / "policies/role-models.md")
    clauses = (
        "cross-harness launching and communication are optional capabilities, never prerequisites.",
        "Prefer an available supported cross-harness launcher and communication surface "
        "over direct native harness launches and ad hoc peer messaging.",
        "When no supported cross-harness launch path is available, use the existing "
        "direct native dispatch path.",
        "Do not retry a denied or uncertain launch through another transport.",
    )

    def assert_policy(text: str) -> None:
        for clause in clauses:
            assert clause in text, "OPTIONAL COORDINATION POLICY LOST: " + clause

    assert_policy(policy)
    for clause in clauses:
        with pytest.raises(AssertionError, match="OPTIONAL COORDINATION POLICY LOST"):
            assert_policy(policy.replace(clause, "Obligation withdrawn."))
    _exercise_owned_contract(
        tmp_path / "dispatch",
        "dispatch.md",
        (
            "Prefer an available supported cross-harness launcher and communication surface "
            "over direct native harness launches.",
            "When no supported cross-harness launch path is available, use the existing "
            "direct native dispatch path.",
            "A denied or uncertain launch is not retried through another transport; "
            "inspect actual state and follow governed recovery before any authorized retry.",
        ),
    )
    _exercise_owned_contract(
        tmp_path / "preflight",
        "preflight.md",
        (
            "A missing optional integration is not a preflight failure, and communication "
            "availability alone does not establish launch support.",
        ),
    )


def test_mini_method_delivers_within_existing_authority() -> None:
    """Guard the actual copyable instruction interface against the escaped no-push rule.

    There is no executable emitter: setup copies this fenced block verbatim. Inspecting
    that artifact is the cheapest independent oracle, not a claim about agent behavior.
    Four finite text checks cover delivery, setup, retained limits and stale overrides;
    no service, model, Git mutation or test-only production seam is needed.
    """
    brief = (REPO_ROOT / "briefs/mini-method.md").read_text()
    block = brief.split("````markdown\n", 1)[1].split("\n````", 1)[0]
    delivery = block.partition("- **Delivery.**")[2].split("\n- **", 1)[0]
    assert "Commit and push approved project work without a separate human approval" in delivery, (
        "MINI DELIVERY AUTHORITY LOST"
    )
    setup = block.split("## Setup", 1)[1].split("## Project", 1)[0]
    assert all(
        clause in setup
        for clause in (
            "Never create or change a remote.",
            "Apply the delivery rule below",
            "retain the local commit and report the missing destination",
        )
    ), "MINI SETUP DELIVERY BOUNDARY LOST"
    assert all(
        clause in block
        for clause in (
            "applicable objective checks pass",
            "stage only attributable explicit paths",
            "existing unambiguous authorized upstream and publication scope",
            "non-force fast-forward push",
            "actual remote tip agree and the tree is clean",
            "uncertain custody park delivery",
            "Preserve explicit task-specific local-only or no-publication holds",
            "Never bypass hooks or native permission denials, disclose secrets, rewrite history",
            "pending human judgment does not block qualified delivery",
        )
    ), "MINI DELIVERY SAFEGUARDS LOST"
    assert not re.search(
        r"never push|do not push|push only when|commit, never push|"
        r"anything outward-facing are theirs to approve",
        brief,
        re.IGNORECASE,
    ), "MINI STALE DELIVERY OVERRIDE"


def test_starter_release_provenance_and_transfer_boundary() -> None:
    """A named source release must not become a fabricated receiver upgrade.

    This source-policy interface has no release automation. Check its initial public
    contract and actual independent copy exclusions; live tag/signature/remote facts
    are verified at release time, not synthesized by the test. Bounded text/Git-free
    recipe reads, no provider, network or release mutation.
    """
    policy = _normalized(REPO_ROOT / "policies/starter-releases.md")
    for clause in (
        "tagged **`v1.0.0`**",
        "**Minor:** a new methodology capability or feature",
        "**Patch:** small fixes or refinements without a new capability",
        "**Major:** a complete rewrite or breaking change",
        "**`outside`:** a repository established to have never adopted",
        "**`pre-1.0.0`:** a repository with verified historical Starter derivation or adoption",
        "**Unknown:** provenance not yet established.",
        "A partial capability transfer records its precise imported items and donor release "
        "separately from the recipient's overall baseline",
    ):
        assert clause in policy, "STARTER RELEASE PROVENANCE LOST: " + clause
    surfaces, exclusions = _stamp_copy_rule()
    for path in ("policies/starter-releases.md", "RELEASES.md"):
        assert _specificity(path, exclusions) > _specificity(path, surfaces), (
            "STARTER RELEASE AUTHORITY LEAKS INTO RECEIVER: " + path
        )
    notes = (REPO_ROOT / "RELEASES.md").read_text()
    assert "## 1.0.0 — 2026-11-07" in notes, "INITIAL STARTER RELEASE NOTES LOST"


def test_scope_and_simplicity_duties_reach_role_assignments() -> None:
    """Guard the shared instruction and its actual loading boundaries, not model behavior."""
    policy = (REPO_ROOT / "policies/four-canonical-agents.md").read_text()
    duties = policy.split("## Scope and simplicity duties\n", 1)
    assert len(duties) == 2, "SHARED ROLE DUTIES MISSING"
    duties = duties[1].split("\n## ", 1)[0]
    for clause in (
        "Planners and coders MUST avoid scope creep and violations of DRY",
        "YAGNI (you aren't gonna need it) and KISS (keep it simple)",
        "Plan reviewers and code critics MUST sweep the whole authorized plan or code change",
        "flag concrete scope creep, duplicated solutions, speculative behaviors "
        "and unjustified complexity",
        "identify the affected location and the simpler in-scope alternative",
        "advisory in primary mode and approval-gated in delegated mode",
    ):
        assert clause in duties, f"SHARED ROLE DUTY LOST: {clause}"
    pointer = 'Read and apply `policies/four-canonical-agents.md` § "Scope and simplicity duties"'
    for role in ("phase-planner", "phase-coder", "plan-reviewer", "code-critic"):
        body = (REPO_ROOT / f".claude/agents/{role}.md").read_text()
        assert pointer in body.split("## Inputs", 1)[0], f"ROLE DUTY LOAD LOST: {role}"
    skill = REPO_ROOT / ".claude/skills/kickoff"
    for resource in ("planning.md", "implementation.md"):
        primary = (skill / resource).read_text().split("### Step ", 1)[0]
        assert "four-canonical-agents.md#scope-and-simplicity-duties" in primary, (
            f"INLINE DUTY LOAD LOST: {resource}"
        )
    dispatch = (skill / "dispatch.md").read_text()
    assert "Every role assignment must require loading and applying" in dispatch and (
        "four-canonical-agents.md#scope-and-simplicity-duties" in dispatch
    ), "DISPATCH DUTY LOAD LOST"
