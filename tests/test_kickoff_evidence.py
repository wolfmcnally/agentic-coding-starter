"""Behavioral tests for run-scoped kickoff evidence."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import yaml
from structured_fixtures import completion as phase_completion
from structured_fixtures import create_records, install_record_tools
from test_check_catalogs import ZONE_MARKERS, write_instruction_resources

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "bin" / "kickoff-evidence"
TREE_ID = ROOT / "bin" / "kickoff-tree-id"
IMPLEMENTATION_ARGV = ("./bin/test", "--changed-from", "@{upstream}")
IMPLEMENTATION_COMMAND = "./bin/test --changed-from '@{upstream}'"
SELECTION_SCRIPT = '#!/bin/sh\nset -eu\ntest "$1" = --changed-from\ntest "$2" = "@{upstream}"\n'
UV = shutil.which("uv")
assert UV is not None
sys.path.insert(0, str(ROOT / "lib"))
from agentic_starter import advisory, workflow  # noqa: E402
from agentic_starter.execution_telemetry import (  # noqa: E402
    attach_review_metrics,
    closed_span,
    closed_spans,
    finalize_trace,
    finish_span,
    start_span,
    start_trace,
)


def link_managed_interpreter(root: Path) -> None:
    """Give a synthetic engine root the managed interpreter a real one has.

    Repo tools run under `#!/usr/bin/env python3`, so an ambient interpreter
    older than 3.11 makes the shared guard re-exec under
    `<repository_root>/.venv/bin/python3`. A real engine root always has that
    venv; a fixture root without one models an engine that cannot exist, and
    the guard then refuses for want of an interpreter instead of proving
    anything about the tool. On a host whose `PATH` already leads with the
    managed venv the guard never fires and the gap stays invisible — Gate 9
    workers inherit the ambient `PATH`, which is where it surfaced.

    The symlink mirrors `tests/test_gate_contracts.py::_copy_gate_repository`;
    `.gitignore` keeps it out of the fixture's tracked content so candidate
    identity is unchanged.
    """
    managed = ROOT / ".venv"
    if managed.is_dir():
        (root / ".venv").symlink_to(managed.resolve(), target_is_directory=True)


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    subprocess.run(["git", "init", "-b", "master"], cwd=root, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "fixture@example.invalid"],
        cwd=root,
        check=True,
    )
    subprocess.run(["git", "config", "user.name", "Fixture"], cwd=root, check=True)
    # `.venv` without a trailing slash: the managed interpreter arrives as a
    # symlink, and a directory-only pattern would leave it tracked.
    (root / ".gitignore").write_text(".kickoff/\n.venv\n__pycache__/\n.collaboration-views/\n")
    link_managed_interpreter(root)
    (root / "projects").mkdir()
    (root / "policies").mkdir()
    (root / "AGENTS.md").write_text("# Synthetic engine\n")
    (root / "phase.md").write_text("# Phase\n")
    (root / "policy.md").write_text("# Policy\n")
    (root / "candidate-partition.yaml").write_text(
        "schema: agentic.candidate-partition.v1\n"
        "active:\n"
        '  - "/candidate-partition.yaml"\n'
        '  - "/.gitignore"\n'
        '  - "/AGENTS.md"\n'
        '  - "/collaboration/**"\n'
        '  - "/phase.md"\n'
        '  - "/policy.md"\n'
        '  - "/code.py"\n'
        '  - "/tracked.txt"\n'
        '  - "/script"\n'
        '  - "/projects/**"\n'
        '  - "/policies/**"\n'
        '  - "/bin/**"\n'
        '  - "/lib/**"\n'
        '  - "/plan/**"\n'
        "bookkeeping:\n"
        '  - "/plan/events/**"\n'
        '  - "/log/entries/**"\n'
        '  - "/EXECUTION_LOG.jsonl"\n'
        '  - "/lessons/**"\n'
        '  - "/lessons-archived/**"\n'
        '  - "/user-actions/**"\n'
        '  - "/user-actions-archived/**"\n'
    )

    (root / "code.py").write_text("VALUE = 1\n")
    (root / "bin").mkdir()
    (root / "bin" / "check").write_text("#!/bin/sh\nexit 0\n")
    (root / "bin" / "check").chmod(0o755)
    (root / "bin/test").write_text(SELECTION_SCRIPT)
    (root / "bin/test").chmod(0o755)
    (root / "bin" / "check-catalogs").write_text("#!/bin/sh\nexit 0\n")
    (root / "bin" / "check-catalogs").chmod(0o755)
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-m", "fixture"], cwd=root, check=True, capture_output=True)
    return root


def run(
    *arguments: str,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    executable = EVIDENCE
    if "--run-dir" in arguments and arguments[0] != "init":
        run_dir = Path(arguments[arguments.index("--run-dir") + 1])
        pinned = run_dir / "tools" / "kickoff-evidence"
        if pinned.is_file():
            executable = pinned
    environment = os.environ.copy()
    if "--run-dir" in arguments:
        directory = Path(arguments[arguments.index("--run-dir") + 1])
        config = directory.parent / "fixture-config.yaml"
        if config.exists():
            environment["KICKOFF_CONFIG_FILE"] = str(config)
    if arguments[0] == "init" and "--preflight-receipt" in arguments:
        receipt = Path(arguments[arguments.index("--preflight-receipt") + 1])
        environment["KICKOFF_CONFIG_FILE"] = str(receipt.parent / "fixture-config.yaml")
        # Fixture receipts are Codex receipts; init must run as the harness that made them.
        for marker in ("CLAUDECODE", "CODEX_THREAD_ID", "ANTIGRAVITY_AGENT"):
            environment.pop(marker, None)
    return subprocess.run(
        [str(executable), *arguments],
        env=environment,
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def open_role_dispatch(
    run_dir: Path,
    registration: Path,
    intelligence_span_id: str | None,
    *,
    dispatch_candidate: str | None = None,
) -> subprocess.CompletedProcess[str]:
    arguments = [
        "record-role-dispatch",
        "--run-dir",
        str(run_dir),
        "--registration",
        str(registration),
        "--state",
        "opened",
        "--idle-telemetry",
        "not-dispatched",
    ]
    if intelligence_span_id is not None:
        arguments.extend(["--intelligence-span-id", intelligence_span_id])
    if dispatch_candidate is not None:
        arguments.extend(["--dispatch-candidate", dispatch_candidate])
    return run(*arguments)


def write_fixture_receipt(
    receipt: Path, *, mode: str = "delegated", executable: Path | None = None
) -> None:
    document = yaml.safe_load((ROOT / "tests/fixtures/kickoff_config_seed.yaml").read_text())
    document["role_models"] = {"default": {role: {"model": "default"} for role in workflow.ROLES}}
    document["workflow"]["mode"] = mode
    config = receipt.parent / "fixture-config.yaml"
    config.write_text(yaml.safe_dump(document))
    resolution = workflow.resolve(document, "codex")
    targets = (
        []
        if mode == "delegated"
        else [
            {
                "cli": "claude",
                "model": "opus",
                "effort": None,
                "write_enabled": False,
                "roles": [role],
                "probe_sha256": "a" * 64,
                "executable": str(executable or "/nonexistent/claude"),
                "version": "stub 1.0" if executable else None,
            }
            for role in ("critic", "reviewer")
        ]
    )
    receipt.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "created_at": "2026-01-01T00:00:00+00:00",
                "config_sha256": hashlib.sha256(config.read_bytes()).hexdigest(),
                "harness": "codex",
                "targets": targets,
                "workflow": resolution,
            }
        )
        + "\n"
    )


def write_gate_manifest(manifest: Path) -> None:
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "commands": [
                    {
                        "operation": "gate.implementation",
                        "attempt": 1,
                        "final": True,
                        "argv": IMPLEMENTATION_ARGV,
                    },
                    {
                        "operation": "gate.focused",
                        "attempt": 1,
                        "final": False,
                        "argv": ["/usr/bin/true"],
                    },
                    {
                        "operation": "gate.focused",
                        "attempt": 2,
                        "final": False,
                        "argv": ["/usr/bin/false"],
                    },
                    {
                        "operation": "gate.implementation",
                        "attempt": 1,
                        "final": True,
                        "argv": ["/usr/bin/true"],
                    },
                    {
                        "operation": "gate.implementation",
                        "attempt": 2,
                        "final": True,
                        "argv": ["/usr/bin/true"],
                    },
                ],
                "preflight_commands": [],
            },
            sort_keys=True,
        )
        + "\n"
    )


def initialize(
    repository: Path,
    run_dir: Path,
    *,
    review_lane: str = "full",
    mode: str = "delegated",
    phase: str = "1.1",
    evidence_lane: str = "full",
    follow_up_route: str = "direct-fix",
    authorities: tuple[str, ...] = ("phase.md::Acceptance", "policy.md"),
    preflight_receipt: Path | None = None,
) -> str:
    receipt = preflight_receipt or run_dir.parent / f"{run_dir.name}-preflight.json"
    if preflight_receipt is None:
        write_fixture_receipt(receipt, mode=mode)
    handle = start_trace(
        engine_root=repository,
        scope_root=repository,
        scope="engine",
        scope_id="engine",
        run_type="kickoff",
        operation=f"phase.{phase}",
    )
    setup = start_span(
        engine_root=repository,
        trace_id=handle.trace_id,
        parent_span_id=handle.span_id,
        category="reconciliation",
        operation="orchestration.setup",
    )
    result = run(
        "init",
        "--run-dir",
        str(run_dir),
        "--root",
        str(repository),
        "--phase",
        phase,
        *[item for authority in authorities for item in ("--authority", authority)],
        "--telemetry-trace-id",
        handle.trace_id,
        "--telemetry-root-span-id",
        handle.span_id,
        "--initial-orchestration-span-id",
        setup.span_id,
        "--preflight-receipt",
        str(receipt),
        "--review-lane",
        review_lane,
        "--evidence-lane",
        evidence_lane,
        "--follow-up-route",
        follow_up_route,
    )
    assert result.returncode == 0, result.stderr
    manifest = run_dir.parent / f"{run_dir.name}-commands.json"
    write_gate_manifest(manifest)
    activated = run(
        "activate-gate-manifest",
        "--run-dir",
        str(run_dir),
        "--manifest",
        str(manifest),
    )
    assert activated.returncode == 0, activated.stderr
    return result.stdout.strip()


@pytest.fixture
def advisory_continuation(repository: Path, tmp_path: Path, request):
    """Two actual pinned watcher dispatches, split across primary runs."""
    executable = tmp_path / "claude"
    report = {"summary": "Bounded fixture review", "findings": []}
    event = json.dumps({"type": "result", "result": json.dumps(report)})
    executable.write_text(
        "#!/bin/sh\n[ \"$1\" = --version ] && echo 'stub 1.0' && exit 0\n"
        f"printf '%s\\n' '{event}'\n"
    )
    executable.chmod(0o755)
    first, second, target = (tmp_path / name for name in ("first", "second", "target"))
    for directory in (first, second, target):
        initialize(repository, directory, mode="primary")
        write_fixture_receipt(
            directory / "role-preflight.json", mode="primary", executable=executable
        )

    historical = getattr(request, "param", None) in {
        "historical-gap",
        "historical-two-roles",
    }
    two_roles = getattr(request, "param", None) == "historical-two-roles"
    code_first = tmp_path / "code-first"
    if two_roles:
        initialize(repository, code_first, mode="primary")
        write_fixture_receipt(
            code_first / "role-preflight.json", mode="primary", executable=executable
        )

    def review(directory: Path, attempt: int, kind: str = "plan"):
        role = "reviewer" if kind == "plan" else "critic"
        plan = tmp_path / f"plan-{attempt}.md"
        plan.write_text(f"# Plan\n\nCheck constant VALUE = 1, pass {attempt}.\n")
        captured = run("capture-plan", "--run-dir", str(directory), "--plan", str(plan))
        assert captured.returncode == 0, captured.stderr
        registration = directory / f"{kind}-registration.json"
        registered = run(
            "register-role-attempt",
            "--run-dir",
            str(directory),
            "--operation",
            f"role.{kind}-review",
            "--attempt",
            str(attempt),
            "--role",
            role,
            "--harness",
            "claude",
            "--model",
            "opus",
            "--reason",
            "initial" if attempt == 1 else "revision",
            "--cause",
            "Review the concrete corrected plan",
            "--output",
            str(registration),
        )
        assert registered.returncode == 0, registered.stderr
        artifact = tmp_path / f"report-{attempt}.json"
        watched = subprocess.run(
            [
                str(directory / "tools/kickoff-config"),
                "watch",
                "--role",
                role,
                "--venue",
                "claude",
                "--model",
                "opus",
                "--effort",
                "default",
                "--phase",
                "1.1",
                "--prompt-file",
                str(plan),
                "--result-file",
                str(artifact),
                "--first-event-timeout",
                "30",
                "--idle-timeout",
                "30",
                "--hard-timeout",
                "60",
                "--telemetry-role-registration",
                str(registration),
            ],
            cwd=repository,
            env={
                **os.environ,
                "KICKOFF_CLI_CLAUDE": str(executable),
                "KICKOFF_CONFIG_FILE": str(directory / "fixture-config.yaml"),
            },
            capture_output=True,
            text=True,
            check=False,
        )
        assert watched.returncode == 0, watched.stderr
        dispatch = [
            json.loads(line)
            for line in (directory / "role-dispatch.jsonl").read_text().splitlines()
        ][-1]
        if historical and directory == first:
            return  # A real returned dispatch whose artifact was never ingested.
        ingested = run(
            "ingest-findings",
            "--run-dir",
            str(directory),
            "--kind",
            kind,
            "--artifact",
            str(artifact),
            "--candidate",
            dispatch["dispatch_candidate_id"],
            "--review-span-id",
            dispatch["intelligence_span_id"],
        )
        assert ingested.returncode == 0, ingested.stderr

    review(first, 1)
    if two_roles:
        review(code_first, 1, "code")
    if historical:
        # Exact legacy registrar behavior in a disposable pinned fixture only.
        # Preserve the production strict guard and the historical bytes thereafter.
        tool = second / "tools/kickoff-evidence"
        old = tool.read_text().replace(
            "    validate_role_continuity(arguments.run_dir, run, by_operation)\n", ""
        )
        tool.write_text(old)
        manifest_path = second / "tools/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for entry in manifest["files"]:
            if entry["path"] == "kickoff-evidence":
                entry["sha256"] = hashlib.sha256(tool.read_bytes()).hexdigest()
        manifest_path.write_text(json.dumps(manifest))
        metadata = json.loads((second / "run.json").read_text())
        metadata["tool_bundle"]["manifest_sha256"] = hashlib.sha256(
            manifest_path.read_bytes()
        ).hexdigest()
        (second / "run.json").write_text(json.dumps(metadata))
    else:
        carried = run("carry-advice", "--run-dir", str(second), "--source-run", str(first))
        assert carried.returncode == 0, carried.stderr
    review(second, 2 if historical else getattr(request, "param", 2))
    if two_roles:
        review(second, 2, "code")
    return repository, first, second, target


@pytest.mark.parametrize("advisory_continuation", [1, 2], indirect=True)
def test_primary_continuation_carries_original_predecessors(advisory_continuation, tmp_path):
    repository, first, second, target = advisory_continuation
    budget = advisory.budget_path(repository, "1.1")
    saved_budget = budget.read_bytes()
    registration = json.loads((second / "role-attempts.jsonl").read_text())
    if registration["attempt"] == 2:
        # Model an authentic old snapshot in this disposable fixture: its
        # manifest binds the old local-only guard. Fixing the target alone
        # cannot repair the source executable that carry actually invokes.
        tool = second / "tools/kickoff-evidence"
        old = tool.read_text().replace(
            "    validate_role_continuity(run_dir, run, by_operation, predecessors=predecessors)",
            "    for operation, attempts in by_operation.items():\n"
            "        if sorted(attempts) != list(range(1, max(attempts) + 1)):\n"
            '            raise EvidenceError(f"role attempts are not contiguous for {operation}")',
        )
        tool.write_text(old)
        manifest_path = second / "tools/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for entry in manifest["files"]:
            if entry["path"] == "kickoff-evidence":
                entry["sha256"] = hashlib.sha256(tool.read_bytes()).hexdigest()
        manifest_path.write_text(json.dumps(manifest))
        metadata = json.loads((second / "run.json").read_text())
        metadata["tool_bundle"]["manifest_sha256"] = hashlib.sha256(
            manifest_path.read_bytes()
        ).hexdigest()
        (second / "run.json").write_text(json.dumps(metadata))
        archive = tmp_path / "old-source-archive"
        shutil.copytree(second / "tools", archive / "tools")
        shutil.copy2(second / "run.json", archive / "run.json")
        refused = run("carry-advice", "--run-dir", str(target), "--source-run", str(second))
        assert refused.returncode == 2 and "not contiguous" in refused.stderr, refused.stderr
        immutable = {
            name: (second / name).read_bytes()
            for name in (
                "role-attempts.jsonl",
                "role-dispatch.jsonl",
                "advisory-reports.json",
            )
        }
        repinned = subprocess.run(
            [str(EVIDENCE), "repin-tools", "--run-dir", str(second)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert repinned.returncode == 0, repinned.stderr
        assert all((second / name).read_bytes() == body for name, body in immutable.items()), (
            "REPIN PRESERVES REVIEW RECORDS"
        )
    carried = run("carry-advice", "--run-dir", str(target), "--source-run", str(second))
    assert carried.returncode == 0, f"CONTINUATION CARRY: {carried.stderr}"
    reports = json.loads((target / "advisory-reports.json").read_text())
    assert [(row["report_id"], row["source_run"]) for row in reports] == [
        ("plan-1", str(first)),
        ("plan-2", str(second)),
    ], "ORIGINAL REPORT PROVENANCE"
    assert budget.read_bytes() == saved_budget, "CARRY MUST NOT CHANGE BUDGET"
    assert len((second / "role-attempts.jsonl").read_text().splitlines()) == 1
    decision = tmp_path / "decision.json"
    decision.write_text(
        json.dumps(
            {
                "delta_assessment": "Both original reviews retained.",
                "requirements_checked": "Constant unchanged; no new advice.",
                "dispositions": [],
            }
        )
    )
    raw_digest = reports[0]["raw_artifact_sha256"]
    raw_object = first / "retained-artifacts" / raw_digest
    original_raw = raw_object.read_bytes()
    for body in (b"changed raw advice", None):
        if body is None:
            raw_object.unlink()
        else:
            raw_object.write_bytes(body)
        for arguments in (
            ("advice-source", "--run-dir", str(first)),
            ("accept-primary", "--run-dir", str(target), "--input", str(decision)),
        ):
            rejected = run(*arguments)
            assert rejected.returncode == 2 and "retained artifact" in rejected.stderr, (
                "DURABILITY RAW ADVICE ACCEPTED: " + rejected.stderr
            )
    raw_object.write_bytes(original_raw)
    assert budget.read_bytes() == saved_budget
    accepted = run("accept-primary", "--run-dir", str(target), "--input", str(decision))
    assert accepted.returncode == 0, f"CONTINUATION ACCEPTANCE: {accepted.stderr}"
    valid = run("validate", "--run-dir", str(target), "--level", "integrity")
    assert valid.returncode == 0, valid.stderr


def test_primary_continuation_refuses_unproved_predecessors(advisory_continuation):
    repository, first, second, target = advisory_continuation
    reports_path = second / "advisory-reports.json"
    budget = advisory.budget_path(repository, "1.1")
    saved = {
        path: path.read_bytes()
        for path in (
            reports_path,
            first / "run.json",
            first / "role-dispatch.jsonl",
            first / "role-attempts.jsonl",
            first / "advisory-reports.json",
            second / "role-attempts.jsonl",
            budget,
        )
    }
    target_before = (target / "advisory-reports.json").read_bytes()
    failures = []
    for case, expected in (
        ("missing", "not contiguous"),
        ("gap", "not contiguous"),
        ("kind", "not contiguous"),
        ("duplicate", "ambiguous advisory predecessor"),
        ("report", "differs from its original"),
        ("phase", "another work item"),
        ("self", "own run"),
        ("claim", "advisory pass sequence"),
        ("dispatch", "span ids do not agree"),
        ("cycle", "cyclic advisory source provenance"),
    ):
        reports = json.loads(saved[reports_path])
        if case == "missing":
            reports = reports[1:]
        elif case == "gap":
            rows = [json.loads(line) for line in saved[second / "role-attempts.jsonl"].splitlines()]
            rows[0]["attempt"] = 3
            (second / "role-attempts.jsonl").write_text(json.dumps(rows[0]) + "\n")
        elif case == "kind":
            reports[0]["kind"] = "code"
        elif case == "duplicate":
            reports.insert(0, reports[0].copy())
        elif case == "report":
            reports[0]["candidate_id"] = "f" * 64
        elif case == "phase":
            metadata = json.loads(saved[first / "run.json"])
            metadata["phase"] = "another-phase"
            (first / "run.json").write_text(json.dumps(metadata))
        elif case == "self":
            reports[0]["source_run"] = str(second)
        elif case == "claim":
            budget.write_bytes(b"\n".join(saved[budget].splitlines()[1:]) + b"\n")
        elif case == "dispatch":
            rows = [json.loads(line) for line in saved[first / "role-dispatch.jsonl"].splitlines()]
            for row in rows:
                row["intelligence_span_id"] = "f" * 32
            (first / "role-dispatch.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in rows)
            )
        elif case == "cycle":
            rows = [json.loads(line) for line in saved[first / "role-attempts.jsonl"].splitlines()]
            rows[0]["attempt"] = 2
            (first / "role-attempts.jsonl").write_text(json.dumps(rows[0]) + "\n")
            (first / "advisory-reports.json").write_text(
                json.dumps([{**reports[1], "source_run": str(second)}])
            )
        reports_path.write_text(json.dumps(reports))
        result = run("advice-source", "--run-dir", str(second))
        if result.returncode == 0 or expected not in result.stderr:
            failures.append((case, result.returncode, result.stderr))
        for path, body in saved.items():
            path.write_bytes(body)
    assert not failures, f"UNPROVED PREDECESSORS ACCEPTED: {failures}"
    assert (target / "advisory-reports.json").read_bytes() == target_before


def complete_orchestration(repository: Path, run_dir: Path) -> None:
    metadata = json.loads((run_dir / "run.json").read_text())
    trace_id = metadata["telemetry_trace_id"]
    root_span_id = metadata["telemetry_root_span_id"]
    finish_span(
        engine_root=repository,
        trace_id=trace_id,
        span_id=metadata["initial_orchestration_span_id"],
        outcome="success",
    )
    existing = closed_spans(
        engine_root=repository,
        trace_id=trace_id,
    )
    for operation in (
        "orchestration.planning",
        "orchestration.implementation",
        "orchestration.acceptance",
        "orchestration.close",
    ):
        if operation not in metadata["required_orchestration_operations"]:
            continue
        if any(
            span["operation"] == operation and span["outcome"] == "success" for span in existing
        ):
            continue
        stage = start_span(
            engine_root=repository,
            trace_id=trace_id,
            parent_span_id=root_span_id,
            category="reconciliation",
            operation=operation,
        )
        finish_span(
            engine_root=repository,
            trace_id=trace_id,
            span_id=stage.span_id,
            outcome="success",
        )
        existing.append(
            closed_span(
                engine_root=repository,
                trace_id=trace_id,
                span_id=stage.span_id,
            )
        )


def finding(
    finding_id: str,
    candidate: str,
    *,
    state: str = "open",
    classification: str = "initial",
    resolved_in: str | None = None,
) -> dict[str, object]:
    return {
        "id": finding_id,
        "severity": "high",
        "authority": "policy.md",
        "evidence": "Observed mismatch",
        "affected_paths": ["code.py"],
        "required_outcome": "Make the behavior exact",
        "introduced_in": candidate,
        "resolved_in": resolved_in,
        "state": state,
        "classification": classification,
        "disposition": None,
    }


def ingest(
    run_dir: Path,
    tmp_path: Path,
    findings: list[dict[str, object]],
    *,
    kind: str = "code",
    candidate: str | None = None,
    review_span_id: str | None = None,
) -> subprocess.CompletedProcess[str]:
    """Ingest findings for a test that is exercising something other than metrics.

    `--review-span-id` is required in production, but these cases have no
    dispatched review pass to name. They pass the explicit opt-out so the
    omission is recorded rather than silent -- which is the whole point of the
    flag. Tests that care about convergence metrics pass `review_span_id`.
    """
    input_path = tmp_path / "findings-input.json"
    input_path.write_text(json.dumps({"findings": findings}))
    expected_candidate = candidate or str(
        findings[0]["resolved_in"] or findings[0]["introduced_in"]
    )
    metrics_argv = (
        ["--review-span-id", review_span_id]
        if review_span_id
        else ["--no-review-span", "test fixture: no review pass was dispatched"]
    )
    return run(
        "ingest-findings",
        "--run-dir",
        str(run_dir),
        "--kind",
        kind,
        "--candidate",
        expected_candidate,
        "--input",
        str(input_path),
        *metrics_argv,
    )


def capture(repository: Path, run_dir: Path) -> str:
    result = run(
        "capture-change",
        "--run-dir",
        str(run_dir),
        "--risk-tag",
        "public-api",
        "--test",
        "./bin/test focused",
        "--unchanged",
        "policy.md",
        "--selection-reason",
        "Exercises the changed behavior",
        cwd=repository,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def tree_manifest_for_test(repository: Path) -> str:
    result = subprocess.run(
        [str(TREE_ID), "--root", str(repository), "--product", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["candidate_id"]


def review_gate_output(run_dir: Path, result: subprocess.CompletedProcess[str]):
    key = result.stdout.split("GATE RECORDED ", 1)[1].split(";", 1)[0]
    reviewed = run(
        "review-gate",
        "--run-dir",
        str(run_dir),
        "--gate",
        key,
        "--warning-count",
        "0",
        "--summary",
        "Complete fixture diagnostics inspected; no warnings.",
    )
    assert reviewed.returncode == 0, reviewed.stderr
    return reviewed


def run_final_gate(
    run_dir: Path, candidate: str, attempt: int = 1, argv: tuple[str, ...] = IMPLEMENTATION_ARGV
):
    repository = Path(json.loads((run_dir / "run.json").read_text())["repository_root"])
    arguments = [
        "run-gate",
        "--run-dir",
        str(run_dir),
        "--candidate",
        candidate,
        "--operation",
        "gate.implementation",
        "--attempt",
        str(attempt),
        "--selection-reason",
        "Authoritative acceptance close",
        "--final",
        "--",
        *argv,
    ]
    result = run(
        *arguments,
        cwd=repository,
    )
    if "GATE RECORDED " in result.stdout:
        review_gate_output(run_dir, result)
    return result


def test_change_manifest_is_candidate_bound_and_detects_authority_drift(
    repository: Path, tmp_path: Path
) -> None:
    custody_dir = tmp_path / "custody"
    custody_dir.mkdir()
    custody_repository = custody_dir / "repo"
    shutil.copytree(repository, custody_repository)
    _assert_bookkeeping_review_custody(custody_repository, custody_dir)
    run_dir = tmp_path / "run"
    reviewed = initialize(repository, run_dir)
    assert len(reviewed) == 64
    assert json.loads((run_dir / "run.json").read_text())["phase"] == "1.1"
    authority = json.loads((run_dir / "authority.json").read_text())
    assert [item["path"] for item in authority["authorities"]] == [
        "phase.md",
        "policy.md",
    ]
    assert (run_dir / "reviewed-candidate.json").is_file()
    assert (run_dir / "findings.json").is_file()
    assert (run_dir / "gates.jsonl").is_file()

    metadata = json.loads((run_dir / "run.json").read_text())
    init_arguments = [
        "init",
        "--root",
        str(repository),
        "--phase",
        "1.1",
        "--authority",
        "phase.md",
        "--preflight-receipt",
        str(tmp_path / "run-preflight.json"),
        "--telemetry-trace-id",
        metadata["telemetry_trace_id"],
        "--telemetry-root-span-id",
        metadata["telemetry_root_span_id"],
        "--initial-orchestration-span-id",
        metadata["initial_orchestration_span_id"],
        "--review-lane",
        "full",
        "--evidence-lane",
        "full",
        "--follow-up-route",
        "direct-fix",
    ]
    # Real OS temporary storage and a persistent-looking symlink to it must
    # refuse before creating run bytes. No injected production bypass.
    with tempfile.TemporaryDirectory() as transient:
        alias = tmp_path / "temporary-alias"
        alias.symlink_to(transient, target_is_directory=True)
        for location in (
            Path(transient) / "run",
            alias / "run",
            Path("/private/tmp") / ("durability-refusal-" + os.urandom(8).hex()),
        ):
            refused = run(*init_arguments, "--run-dir", str(location))
            assert refused.returncode == 2 and "temporary storage" in refused.stderr, (
                "DURABILITY TEMPORARY RUN ADMITTED: " + refused.stderr
            )
            assert not location.exists(), "temporary evidence was published"
    automatic = run(*init_arguments)
    assert automatic.returncode == 0, automatic.stderr
    defaults = list((repository / ".kickoff/runs").iterdir())
    assert len(defaults) == 1 and (defaults[0] / "tools/manifest.json").is_file()

    # Neither the source executable nor its pinned copy may require an
    # ambient interpreter before reaching their own imports and argument parser.
    launch_path = tmp_path / "launch-path"
    launch_path.mkdir()
    (launch_path / "uv").symlink_to(UV)
    assert shutil.which("python3", path=str(launch_path)) is None
    for executable in (EVIDENCE, run_dir / "tools" / "kickoff-evidence"):
        launched = subprocess.run(
            [str(executable), "--help"],
            cwd=repository,
            env={
                **os.environ,
                "PATH": str(launch_path),
                "UV_PYTHON_PREFERENCE": "only-managed",
            },
            text=True,
            capture_output=True,
            check=False,
        )
        assert launched.returncode == 0, launched.stderr
        assert "capture-change" in launched.stdout

    active_digest = json.loads((run_dir / "gate-manifests.jsonl").read_text())["manifest_sha256"]
    original_manifest = json.loads((tmp_path / "run-commands.json").read_text())
    successor = tmp_path / "successor-commands.json"
    successor_document = dict(original_manifest)
    successor_document["commands"] = [
        {
            "operation": "gate.implementation",
            "attempt": 2,
            "final": True,
            "argv": IMPLEMENTATION_ARGV,
        }
    ]
    successor.write_text(json.dumps(successor_document, sort_keys=True) + "\n")
    refused = run(
        "activate-gate-manifest",
        "--run-dir",
        str(run_dir),
        "--manifest",
        str(successor),
    )
    assert refused.returncode != 0
    assert f"must pass --supersedes {active_digest}" in refused.stderr
    replaced = run(
        "activate-gate-manifest",
        "--run-dir",
        str(run_dir),
        "--manifest",
        str(successor),
        "--supersedes",
        active_digest,
    )
    assert replaced.returncode == 0, replaced.stderr

    (repository / "code.py").write_text("VALUE = 2\n")
    (repository / "new.py").write_text("NEW = True\n")
    candidate = capture(repository, run_dir)

    change = json.loads((run_dir / "change.json").read_text())
    assert change["reviewed_candidate_id"] == reviewed
    assert change["candidate_id"] == candidate
    assert [(item["path"], item["change"]) for item in change["changed_files"]] == [
        ("code.py", "modified"),
        ("new.py", "added"),
    ]
    assert change["risk_tags"] == ["public-api"]
    assert not change["rebase_required"]

    (repository / "policy.md").write_text("# Changed policy\n")
    capture(repository, run_dir)
    changed = json.loads((run_dir / "change.json").read_text())
    assert changed["rebase_required"]
    assert changed["authority_drift"][0]["path"] == "policy.md"


def test_finding_state_is_stable_validated_and_reopen_is_counted(
    repository: Path, tmp_path: Path
) -> None:
    run_dir = tmp_path / "run"
    candidate = initialize(repository, run_dir)
    result = ingest(run_dir, tmp_path, [finding("CODE-F001", candidate)])
    assert result.returncode == 0, result.stderr

    addressed = finding("CODE-F001", candidate, state="addressed")
    result = ingest(run_dir, tmp_path, [addressed])
    assert result.returncode == 0, result.stderr

    verified = finding(
        "CODE-F001",
        candidate,
        state="verified",
        resolved_in=candidate,
    )
    assert ingest(run_dir, tmp_path, [verified]).returncode == 0
    closed = finding(
        "CODE-F001",
        candidate,
        state="closed",
        resolved_in=candidate,
    )
    assert ingest(run_dir, tmp_path, [closed]).returncode == 0
    reopened = finding(
        "CODE-F001",
        candidate,
        state="open",
        classification="newly-exposed-by-resolution",
    )
    assert ingest(run_dir, tmp_path, [reopened]).returncode == 0

    ledger = json.loads((run_dir / "findings.json").read_text())
    assert ledger["reopened_count"] == 1
    assert ledger["findings"][0]["state"] == "open"


def test_role_artifacts_feed_findings_and_change_metadata_without_reparsing(
    repository: Path, tmp_path: Path
) -> None:
    run_dir = tmp_path / "run"
    candidate = initialize(repository, run_dir)
    review_artifact = tmp_path / "review.md"
    review_artifact.write_text(
        "## Finding Evidence\n```json\n"
        + json.dumps({"findings": [finding("CODE-F001", candidate)]})
        + "\n```\n\n## Verdict: REVISE\n"
    )

    review = run(
        "ingest-findings",
        "--run-dir",
        str(run_dir),
        "--kind",
        "code",
        "--candidate",
        candidate,
        "--no-review-span",
        "test fixture: no review pass was dispatched",
        "--artifact",
        str(review_artifact),
    )
    assert review.returncode == 0, review.stderr
    digest = hashlib.sha256(review_artifact.read_bytes()).hexdigest()
    raw_object = run_dir / "retained-artifacts" / digest
    original = raw_object.read_bytes()
    review_artifact.unlink()
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0
    for body in (b"changed raw ingest", None):
        if body is None:
            raw_object.unlink()
        else:
            raw_object.write_bytes(body)
        rejected = run("validate", "--run-dir", str(run_dir))
        assert rejected.returncode == 2 and "retained artifact" in rejected.stderr, (
            "DURABILITY RAW INGEST ACCEPTED: " + rejected.stderr
        )
    raw_object.write_bytes(original)
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0

    (repository / "code.py").write_text("VALUE = 2\n")
    coder_artifact = tmp_path / "coder.md"
    coder_artifact.write_text(
        "### Change Evidence\n```json\n"
        + json.dumps(
            {
                "risk_tags": ["public-api"],
                "selected_tests": ["./bin/test focused"],
                "selection_reason": "Exercises the public behavior",
                "intentionally_unchanged": ["policy.md"],
                "rebase_reasons": [],
                "failure_analysis": "",
                "falsifiers": [],
                "gate_status": {"focused": "green", "reason": ""},
            }
        )
        + "\n```\n"
    )
    change = run(
        "capture-change",
        "--run-dir",
        str(run_dir),
        "--metadata-artifact",
        str(coder_artifact),
    )
    assert change.returncode == 0, change.stderr
    manifest = json.loads((run_dir / "change.json").read_text())
    assert manifest["risk_tags"] == ["public-api"]
    assert manifest["selection_reason"] == "Exercises the public behavior"


def test_revision_round_requires_and_carries_failure_analysis(
    repository: Path, tmp_path: Path
) -> None:
    run_dir = tmp_path / "run"
    initialize(repository, run_dir)
    (repository / "code.py").write_text("VALUE = 2\n")
    first_candidate = capture(repository, run_dir)
    marked = run(
        "mark-reviewed",
        "--run-dir",
        str(run_dir),
        "--expected-candidate",
        first_candidate,
        cwd=repository,
    )
    assert marked.returncode == 0, marked.stderr

    (repository / "code.py").write_text("VALUE = 3\n")
    without_analysis = run(
        "capture-change",
        "--run-dir",
        str(run_dir),
        "--risk-tag",
        "public-api",
        "--test",
        "./bin/test focused",
        "--selection-reason",
        "Exercises the revised behavior",
        cwd=repository,
    )
    assert without_analysis.returncode == 2
    assert "failure_analysis must be nonempty on a revision round" in without_analysis.stderr

    analysis = "Initial fix patched the symptom; the guard belonged one call earlier."
    with_analysis = run(
        "capture-change",
        "--run-dir",
        str(run_dir),
        "--risk-tag",
        "public-api",
        "--test",
        "./bin/test focused",
        "--selection-reason",
        "Exercises the revised behavior",
        "--failure-analysis",
        analysis,
        cwd=repository,
    )
    assert with_analysis.returncode == 0, with_analysis.stderr
    revised_candidate = with_analysis.stdout.strip()
    assert json.loads((run_dir / "change.json").read_text())["failure_analysis"] == analysis

    assert (
        ingest(
            run_dir,
            tmp_path,
            [finding("CODE-F001", revised_candidate)],
            candidate=revised_candidate,
        ).returncode
        == 0
    )
    output = tmp_path / "revision-packet.md"
    packet = run(
        "packet",
        "--run-dir",
        str(run_dir),
        "--kind",
        "code",
        "--output",
        str(output),
    )
    assert packet.returncode == 0, packet.stderr
    text = output.read_text()
    assert "## Failure analysis" in text
    assert analysis in text
    packet_digest = packet.stdout.strip()
    packet_object = run_dir / "retained-artifacts" / packet_digest
    output.unlink()
    assert packet_object.read_text() == text
    packet_object.write_bytes(b"damaged packet")
    rejected_packet = run("validate", "--run-dir", str(run_dir))
    assert (
        rejected_packet.returncode == 2
        and "retained artifact bytes changed" in rejected_packet.stderr
    ), "DURABILITY PACKET CORRUPTION ACCEPTED"
    packet_object.write_text(text)
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0


def test_final_command_must_pass_under_the_active_manifest(
    repository: Path, tmp_path: Path
) -> None:
    run_dir = tmp_path / "run"
    candidate = initialize(repository, run_dir)
    complete_orchestration(repository, run_dir)
    first = run_final_gate(run_dir, candidate)
    assert first.returncode == 0, first.stderr
    validation = ("validate", "--run-dir", str(run_dir), "--level", "acceptance")
    required = ("--required-final-command", IMPLEMENTATION_COMMAND)
    original = run(*validation, *required)
    assert original.returncode == 0, original.stderr

    # Same product, new manifest. A different final check succeeds before the
    # prescribed selector is rerun. Neither result alone proves acceptance.
    old = json.loads((run_dir / "gate-manifests.jsonl").read_text())["manifest_sha256"]
    successor = tmp_path / "successor.json"
    extra = ("/usr/bin/true",)
    commands = [
        {"operation": "gate.implementation", "attempt": attempt, "final": True, "argv": argv}
        for attempt, argv in ((2, extra), (3, IMPLEMENTATION_ARGV))
    ]
    successor.write_text(
        json.dumps({"schema_version": 1, "commands": commands, "preflight_commands": []})
    )
    activated = run(
        "activate-gate-manifest",
        "--run-dir",
        str(run_dir),
        "--manifest",
        str(successor),
        "--supersedes",
        old,
    )
    assert activated.returncode == 0, activated.stderr
    other = run_final_gate(run_dir, candidate, 2, extra)
    assert other.returncode == 0, other.stderr
    for flags in (required, ()):
        refused = run(*validation, *flags)
        assert refused.returncode == 2 and "active command manifest" in refused.stderr, (
            "MIXED FINAL GATES ACCEPTED",
            refused.stdout,
            refused.stderr,
        )
    override = run(*validation, "--required-final-command", extra[0])
    assert override.returncode == 2 and "implementation must end with" in override.stderr
    rerun = run_final_gate(run_dir, candidate, 3)
    assert rerun.returncode == 0, rerun.stderr
    accepted = run(*validation, *required)
    assert accepted.returncode == 0, accepted.stderr


@pytest.mark.parametrize("state", ["open", "addressed", "blocked-owner"])
def test_final_validation_rejects_blocking_findings(
    repository: Path,
    tmp_path: Path,
    state: str,
) -> None:
    run_dir = tmp_path / "run"
    candidate = initialize(repository, run_dir)
    item = finding("CODE-F001", candidate, state=state)
    assert ingest(run_dir, tmp_path, [item]).returncode == 0
    complete_orchestration(repository, run_dir)
    assert run_final_gate(run_dir, candidate).returncode == 0

    result = run(
        "validate",
        "--run-dir",
        str(run_dir),
        "--level",
        "acceptance",
        "--required-final-command",
        IMPLEMENTATION_COMMAND,
    )

    assert result.returncode == 2
    assert "phase-close findings remain unresolved: CODE-F001" in result.stderr


def test_validate_detects_corrupt_evidence(repository: Path, tmp_path: Path) -> None:
    _assert_failed_close_is_truthful_terminal_and_idempotent(repository, tmp_path)
    run_dir = repository / ".kickoff/corrupt-evidence/run"
    run_dir.parent.mkdir(parents=True)
    initialize(repository, run_dir, phase="failed-work-package")
    valid = run("validate", "--run-dir", str(run_dir))
    assert valid.returncode == 0, valid.stderr
    assert "EVIDENCE VALID" in valid.stdout

    artifact = tmp_path / "disposable-proof.txt"
    artifact.write_bytes(b"genuine retained proof\n")
    candidate = json.loads((run_dir / "run.json").read_text())["initial_product_candidate_id"]
    recorded = run(
        "record-gate",
        "--run-dir",
        str(run_dir),
        "--candidate",
        candidate,
        "--selection-reason",
        "retention boundary",
        "--exit-code",
        "0",
        "--warning-count",
        "0",
        "--artifact",
        str(artifact),
        "--",
        "/usr/bin/true",
    )
    assert recorded.returncode == 0, recorded.stderr
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    artifact.unlink()
    retained = run_dir / "retained-artifacts" / digest
    assert retained.read_bytes() == b"genuine retained proof\n"
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0
    for body in (b"changed", None):
        if body is None:
            retained.unlink()
        else:
            retained.write_bytes(body)
        rejected = run("validate", "--run-dir", str(run_dir))
        assert rejected.returncode == 2 and "retained artifact" in rejected.stderr, (
            "DURABILITY IMPORTED BYTES ACCEPTED: " + rejected.stderr
        )
    retained.write_bytes(b"genuine retained proof\n")
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0

    (run_dir / "findings.json").write_text("{broken")
    invalid = run("validate", "--run-dir", str(run_dir))
    assert invalid.returncode == 2
    assert "invalid JSON" in invalid.stderr


def _assert_failed_close_is_truthful_terminal_and_idempotent(
    repository: Path, tmp_path: Path
) -> None:
    run_dir = repository / ".kickoff/failed-close/run"
    run_dir.parent.mkdir(parents=True)
    create_records(repository, {"failed-work-package": {"state": "in-progress"}})
    initialize(repository, run_dir, phase="failed-work-package", follow_up_route="full-cycle")
    status = run("status", "--run-dir", str(run_dir))
    assert status.returncode == 0, status.stderr
    observed = json.loads(status.stdout)
    assert observed["missing_acceptance_role_operations"]
    assert run("validate", "--run-dir", str(run_dir), "--level", "integrity").returncode == 0
    acceptance = run("validate", "--run-dir", str(run_dir), "--level", "acceptance")
    assert acceptance.returncode == 2
    assert "missing required initial role attempt" in acceptance.stderr

    metadata = json.loads((run_dir / "run.json").read_text())
    failure = {
        "affected_contract": "phase acceptance",
        "causal_generator": "run stopped before required roles completed",
        "execution_boundary": "role dispatch",
        "failed_operation": "phase.failed-work-package",
        "novelty": "known",
        "park_id": "a" * 32,
        "phase": "failed-work-package",
        "remaining_budget": 0,
        "resume_permitted": False,
        "resume_refusal_reason": "operator decision required",
        "self_resume_consumed": False,
        "terminal_condition": "run cannot accept",
        "trace_id": metadata["telemetry_trace_id"],
    }
    failure_path = tmp_path / "failed-close.json"
    failure_path.write_text(json.dumps(failure) + "\n")
    log_text = "## 2026-01-01 10:00 — PARK\n\nPhase 1.1 — failed\n\nLessons:\n- none\n"
    log_block = tmp_path / "failed-close.md"
    log_block.write_text(log_text.replace("Lessons:", "Lessons (per the policy):"))
    arguments = (
        "close",
        "--run-dir",
        str(run_dir),
        "--outcome",
        "failed",
        "--reason-code",
        "required-roles-missing",
        "--log-block",
        str(log_block),
        "--failure-record",
        str(failure_path),
    )
    unwitnessed = run(*arguments)
    assert unwitnessed.returncode == 2
    assert "terminal body lacks Lessons witness" in unwitnessed.stderr
    assert not (run_dir / "closure.json").exists()
    assert not list((repository / "log/entries").glob("*.md"))
    log_block.write_text(log_text)
    first = run(*arguments)
    second = run(*arguments)
    assert first.returncode == second.returncode == 0, first.stderr + second.stderr
    assert (
        sum(path.read_text().count(log_text) for path in (repository / "log/entries").glob("*.md"))
        == 1
    )
    rows = [
        json.loads(line)
        for line in (repository / ".kickoff" / "failure-signatures.jsonl").read_text().splitlines()
    ]
    assert rows == [failure]
    closure = json.loads((run_dir / "closure.json").read_text())
    assert closure["status"] == "complete" and closure["outcome"] == "failed"


def test_complete_synthetic_kickoff_cross_validates_roles_revision_and_gates(
    repository: Path, tmp_path: Path
) -> None:
    """The one thorough lifecycle: every general refusal, retry, delivery and stale-gate check."""
    _assert_complete_synthetic_kickoff(repository, tmp_path / "major", phase="1", thorough=True)


def test_primary_mode_kickoff_records_advice_dispositions_and_stale_acceptance(
    repository: Path, tmp_path: Path
) -> None:
    _assert_complete_synthetic_kickoff(repository, tmp_path / "primary", phase="1", primary=True)


def test_child_close_moves_a_stranded_next_marker_only_in_pairs(
    repository: Path, tmp_path: Path
) -> None:
    _assert_complete_synthetic_kickoff(repository, tmp_path / "child", phase="1.1")


def test_nested_final_child_close_requires_an_accepted_parent_chain(
    repository: Path, tmp_path: Path
) -> None:
    parent_run = _assert_complete_synthetic_kickoff(
        repository,
        tmp_path / "parent",
        phase="1",
        final_child=True,
        nested=True,
        accept_only=True,
    )
    middle_run = _assert_complete_synthetic_kickoff(
        repository,
        tmp_path / "middle-child",
        phase="1.1",
        final_child=True,
        nested=True,
        parent_run=parent_run,
        accept_only=True,
    )
    _assert_complete_synthetic_kickoff(
        repository,
        tmp_path / "final-child",
        phase="1.1.1",
        final_child=True,
        nested=True,
        parent_run=middle_run,
    )


def _assert_complete_synthetic_kickoff(
    repository: Path,
    tmp_path: Path,
    *,
    phase: str,
    final_child: bool = False,
    nested: bool = False,
    accept_only: bool = False,
    parent_run: Path | None = None,
    primary: bool = False,
    thorough: bool = False,
    owner_exception: bool = False,
) -> Path | None:
    """Drive one synthetic phase through the real evidence tool.

    Only the thorough run repeats the general refusal, retry, delivery and stale-gate
    checks; the scenario runs keep the assertions that distinguish their scenario.
    """
    case = phase
    phase_names = {
        "1": "qualification-work-package",
        "1.1": "qualification-child-package",
        "1.1.1": "nested-child-package",
    }
    phase = phase_names[case]
    tmp_path = repository / ".kickoff/fixture-scenarios" / tmp_path.name
    tmp_path.mkdir(parents=True)
    (repository / "code.py").write_text("VALUE = 1\n")
    write_instruction_resources(repository)
    install_record_tools(repository)
    (repository / "briefs").mkdir(exist_ok=True)
    (repository / "briefs/design.md").write_text("# Design\n\nDeliver VALUE = 2.\n")
    (repository / "policies/delivery.md").write_text(
        "# Delivery\n\nKeep governing bytes unchanged through accepted close.\n"
    )
    (repository / "AGENTS.md").write_text(
        "# Synthetic engine\n\n[Design](briefs/design.md)\n[Delivery](policies/delivery.md)\n"
        + ZONE_MARKERS
    )
    phases = {
        "prepared-work-package": {"state": "completed"},
        "qualification-work-package": {
            "state": "in-progress",
            "depends_on": ["prepared-work-package"],
        },
    }
    if case != "1" or final_child:
        phases["qualification-child-package"] = {
            "state": "in-progress",
            "parent": "qualification-work-package",
        }
        if nested:
            phases["nested-child-package"] = {
                "state": "in-progress",
                "parent": "qualification-child-package",
            }
        if not final_child:
            phases["next-child-package"] = {"parent": "qualification-work-package"}
        phases["next-major-package"] = {}
    create_records(repository, phases)
    tracked = subprocess.check_output(
        ["git", "ls-files", "--", "collaboration/manifest.json"], cwd=repository
    )
    if not tracked:
        subprocess.run(
            ["git", "add", "AGENTS.md", "plan", "log", "collaboration/manifest.json"],
            cwd=repository,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "commit", "-q", "-m", "Explicit synthetic initial conditions"],
            cwd=repository,
            check=True,
            capture_output=True,
        )
    index = repository / "plan/INDEX.md"
    index.write_text("# Plan\n\n## Cross-cutting concerns\n\nRetain both close gates.\n")
    captured_index = index.read_bytes()
    shutil.copy2(ROOT / "bin/check-catalogs", repository / "bin/check-catalogs")
    # The implementation selection checks the product. Handoff also checks catalogs.
    product_check = (
        f"{sys.executable} -c \"import runpy; assert runpy.run_path('code.py')['VALUE'] == 2\"\n"
    )
    (repository / "bin/test").write_text(SELECTION_SCRIPT + product_check)
    (repository / "bin/check").write_text(
        '#!/bin/sh\nset -eu\ntest "$1" = all\n' + product_check + "exec ./bin/check-catalogs\n"
    )
    partition = repository / "candidate-partition.yaml"
    if '"/.claude/**"' not in partition.read_text():
        partition.write_text(
            partition.read_text().replace(
                "active:\n", 'active:\n  - "/.claude/**"\n  - "/briefs/**"\n'
            )
        )
    authorities = (
        "plan/INDEX.md",
        f"plan/phases/{phase}.md",
        "briefs/design.md",
        "plan/phases/prepared-work-package.md",
        "AGENTS.md",
        "policies/delivery.md",
    )
    governing_bytes = {name: (repository / name).read_bytes() for name in authorities}
    root = start_trace(
        engine_root=repository,
        scope_root=repository,
        scope="engine",
        scope_id="engine",
        run_type="kickoff",
        operation=f"phase.{phase}",
    )
    setup = start_span(
        engine_root=repository,
        trace_id=root.trace_id,
        parent_span_id=root.span_id,
        category="reconciliation",
        operation="orchestration.setup",
    )
    run_dir = tmp_path / "run"
    receipt = tmp_path / "preflight.json"
    write_fixture_receipt(
        receipt,
        mode="primary" if primary else "delegated",
        executable=tmp_path / "claude",
    )
    initialized = run(
        "init",
        "--run-dir",
        str(run_dir),
        "--root",
        str(repository),
        "--phase",
        phase,
        *[item for authority in authorities for item in ("--authority", authority)],
        "--telemetry-trace-id",
        root.trace_id,
        "--telemetry-root-span-id",
        root.span_id,
        "--initial-orchestration-span-id",
        setup.span_id,
        "--preflight-receipt",
        str(receipt),
        "--review-lane",
        "full",
        "--evidence-lane",
        "full",
        "--follow-up-route",
        "initial",
    )
    assert initialized.returncode == 0, initialized.stderr
    initial_product = initialized.stdout.strip()
    authority = json.loads((run_dir / "authority.json").read_text())["authorities"]
    assert [item["path"] for item in authority[: len(authorities)]] == list(authorities)
    assert {item["locator"] for item in authority[len(authorities) :]} == {
        "phase-custody",
        "phase-definition",
    }
    assert all(item["locator"] is None for item in authority[: len(authorities)])
    for item in authority[: len(authorities)]:
        assert item["content_sha256"] == hashlib.sha256(governing_bytes[item["path"]]).hexdigest()
    assert index.read_bytes() == captured_index
    gate_manifest = tmp_path / "gate-manifest.json"
    write_gate_manifest(gate_manifest)
    activated = run(
        "activate-gate-manifest",
        "--run-dir",
        str(run_dir),
        "--manifest",
        str(gate_manifest),
    )
    assert activated.returncode == 0, activated.stderr

    primary_report = {
        "summary": "Check completed.",
        "findings": [
            {
                "id": "F1",
                "severity": "critical",
                "affected_paths": ["code.py"],
                "evidence": "VALUE is a constant.",
                "consequence": "Suggestion assumes runtime configuration.",
                "suggestion": "Introduce a configuration service.",
            }
        ],
    }

    def role_attempt(
        operation: str,
        role: str,
        harness: str,
        attempt: int,
        reason: str,
        outcome: str = "success",
        exit_code: int = 0,
        model: str | None = None,
        effort: str | None = None,
    ) -> None:
        handoff = run_dir / (
            "plan-registration.json"
            if role == "reviewer" and harness == "claude"
            else "code-registration.json"
            if role == "critic" and harness == "claude"
            else f"{operation}-{attempt}.json"
        )
        arguments = [
            "register-role-attempt",
            "--run-dir",
            str(run_dir),
            "--operation",
            operation,
            "--attempt",
            str(attempt),
            "--role",
            role,
            "--harness",
            harness,
            "--reason",
            reason,
            "--output",
            str(handoff),
        ]
        if model:
            arguments.extend(["--model", model])
        if effort:
            arguments.extend(["--effort", effort])
        if primary and attempt > 1:
            arguments.extend(["--cause", "Check the concrete correction once"])
        registered = run(*arguments)
        assert registered.returncode == 0, registered.stderr
        if harness in {"claude", "codex"}:
            executable = tmp_path / harness
            event = (
                '{"type":"result","result":"OK"}'
                if harness == "claude"
                else '{"type":"turn.completed"}'
            )
            if primary:
                event = json.dumps({"type": "result", "result": json.dumps(primary_report)})
            artifact = tmp_path / f"{operation}-{attempt}-artifact.txt"
            populate = "" if harness == "claude" else f"printf '%s' 'CODEX' > {artifact}\n"
            answer_version = "[ \"$1\" = --version ] && echo 'stub 1.0' && exit 0\n"
            if owner_exception and role == "critic" and attempt == 3:
                version_marker = tmp_path / "versions-seen"
                answer_version = (
                    '[ "$1" = --version ] && { '
                    f'if [ -f "{version_marker}" ]; then rm "$0"; '
                    f'else touch "{version_marker}"; fi; '
                    "echo 'stub 1.0'; exit 0; }\n"
                )
            executable.write_text(
                f"#!/bin/sh\n{answer_version}printf '%s\\n' '{event}'\n{populate}exit {exit_code}\n"
            )
            executable.chmod(0o755)
            prompt = tmp_path / f"{operation}-{attempt}-prompt.md"
            prompt.write_text("Adopt your canonical persona and report.\n")
            artifact_flag = "--result-file" if harness == "claude" else "--required-output-file"
            watcher_arguments = [
                UV,
                "run",
                "--script",
                str(run_dir / "tools" / "kickoff-config"),
                "watch",
                "--role",
                role,
                "--venue",
                harness,
                "--model",
                model or harness,
                "--effort",
                effort or "default",
                "--phase",
                phase,
                "--prompt-file",
                str(prompt),
                artifact_flag,
                str(artifact),
                "--first-event-timeout",
                "30",
                "--idle-timeout",
                "30",
                "--hard-timeout",
                "60",
                "--telemetry-role-registration",
                str(handoff),
            ]
            if owner_exception and role == "critic" and attempt in {3, 4}:
                evidence = tmp_path / "owner-evidence.json"
                evidence.write_text(
                    json.dumps(
                        {
                            "source": "fixture operator conversation",
                            "reference": "fixture-owner-request",
                            "statement": "Permit one extra review of VALUE = 2.",
                        }
                    )
                )
                granted = run(
                    "grant-advice-exception",
                    "--run-dir",
                    str(run_dir),
                    "--registration",
                    str(handoff),
                    "--owner-evidence",
                    str(evidence),
                    "--scope",
                    "Review the exact VALUE = 2 correction once",
                )
                assert granted.returncode == 0, granted.stderr
            if primary and attempt == 1:
                # A different install of the venue than preflight proved is
                # refused before anything is claimed, so it costs no pass.
                stale = tmp_path / "stale" / harness
                stale.parent.mkdir(exist_ok=True)
                stale.write_text("#!/bin/sh\necho 'stub 0.9'\n")
                stale.chmod(0o755)
                refused = subprocess.run(
                    watcher_arguments,
                    cwd=repository,
                    env={**os.environ, f"KICKOFF_CLI_{harness.upper()}": str(stale)},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                assert refused.returncode != 0, refused.stdout
                assert "differs from the one preflight proved" in refused.stderr
                assert not (run_dir / f"advice-launch-{role}-{attempt}.json").exists()
                # The same path reporting another version is refused too.
                proved = executable.read_text()
                executable.write_text(proved.replace("stub 1.0", "stub 1.1"))
                replaced = subprocess.run(
                    watcher_arguments,
                    cwd=repository,
                    env={
                        **os.environ,
                        f"KICKOFF_CLI_{harness.upper()}": str(executable),
                    },
                    capture_output=True,
                    text=True,
                    check=False,
                )
                executable.write_text(proved)
                assert replaced.returncode != 0, replaced.stdout
                assert "(stub 1.1)" in replaced.stderr
                assert not (run_dir / f"advice-launch-{role}-{attempt}.json").exists()
            watched = subprocess.run(
                watcher_arguments,
                cwd=repository,
                env={
                    **os.environ,
                    f"KICKOFF_CLI_{harness.upper()}": str(executable),
                },
                capture_output=True,
                text=True,
                check=False,
            )
            if primary and (
                (owner_exception and attempt == 5) or (attempt == 3 and not owner_exception)
            ):
                assert watched.returncode != 0 and "maximum two" in watched.stderr, watched.stderr
            elif owner_exception and attempt == 3:
                assert watched.returncode != 0 and "No such file or directory" in watched.stderr, (
                    watched.stderr
                )
                assert (
                    len(
                        [
                            r
                            for r in advisory.launches(repository, phase)
                            if r["operation"] == "role.code-review"
                        ]
                    )
                    == 2
                )
            else:
                assert watched.returncode == exit_code, watched.stderr
            return  # A real returned dispatch whose artifact was never ingested.
        metadata = {"role": role, "harness": harness}
        if model:
            metadata["model"] = model
        if effort:
            metadata["effort"] = effort
        intelligence = start_span(
            engine_root=repository,
            trace_id=root.trace_id,
            parent_span_id=root.span_id,
            category="intelligence",
            operation=operation,
            attempt=attempt,
            **metadata,
        )
        opened = open_role_dispatch(run_dir, handoff, intelligence.span_id)
        assert opened.returncode == 0, opened.stderr
        if role == "coder":
            (repository / "code.py").write_text("VALUE = 2\n")
        wait = start_span(
            engine_root=repository,
            trace_id=root.trace_id,
            parent_span_id=intelligence.span_id,
            category="wait",
            operation=operation,
            attempt=attempt,
            **metadata,
        )
        finish_span(
            engine_root=repository,
            trace_id=root.trace_id,
            span_id=wait.span_id,
            outcome=outcome,
            exit_code=exit_code,
        )
        finish_span(
            engine_root=repository,
            trace_id=root.trace_id,
            span_id=intelligence.span_id,
            outcome=outcome,
            exit_code=exit_code,
        )
        dispatched = run(
            "record-role-dispatch",
            "--run-dir",
            str(run_dir),
            "--registration",
            str(handoff),
            "--state",
            "accepted",
            "--idle-telemetry",
            ("unavailable" if harness == "native" else "available"),
            "--intelligence-span-id",
            intelligence.span_id,
            "--wait-span-id",
            wait.span_id,
        )
        assert dispatched.returncode == 0, dispatched.stderr

    if primary:
        plan = tmp_path / "primary-plan.md"
        plan.write_text("# Plan\n\nImplement VALUE = 2 and run the complete gate.\n")
        captured_plan = run("capture-plan", "--run-dir", str(run_dir), "--plan", str(plan))
        assert captured_plan.returncode == 0, captured_plan.stderr
        role_attempt("role.plan-review", "reviewer", "claude", 1, "initial", model="opus")
        (repository / "code.py").write_text("VALUE = 2\n")
        implemented = capture(repository, run_dir)
        role_attempt("role.code-review", "critic", "claude", 1, "initial", model="opus")
        role_attempt("role.code-review", "critic", "claude", 2, "revision", model="opus")
        role_attempt("role.code-review", "critic", "claude", 3, "revision", model="opus")
        if owner_exception:
            role_attempt("role.code-review", "critic", "claude", 4, "revision", model="opus")
            role_attempt("role.code-review", "critic", "claude", 5, "revision", model="opus")
    elif not thorough:
        role_attempt("role.plan", "planner", "native", 1, "initial")
        role_attempt("role.plan-review", "reviewer", "native", 1, "initial")
        role_attempt("role.implement", "coder", "native", 1, "initial")
        implemented = capture(repository, run_dir)
        assert implemented != initial_product
        # A chained scenario reuses a repository holding earlier phases' log and ledger
        # residue; the product delta must still be the code change alone.
        change = json.loads((run_dir / "change.json").read_text())
        assert [item["path"] for item in change["changed_files"]] == ["code.py"]
        assert change["authority_drift"] == []
        role_attempt("role.code-review", "critic", "native", 1, "initial")
    else:
        role_attempt(
            "role.plan",
            "planner",
            "claude",
            1,
            "initial",
            outcome="error",
            exit_code=1,
            model="opus",
            effort="high",
        )
        role_attempt(
            "role.plan",
            "planner",
            "claude",
            2,
            "revision",
            model="opus",
            effort="high",
        )
        role_attempt("role.plan-review", "reviewer", "native", 1, "initial")
        role_attempt("role.implement", "coder", "native", 1, "initial")
        implemented = capture(repository, run_dir)
        assert implemented != initial_product
        change = json.loads((run_dir / "change.json").read_text())
        assert [item["path"] for item in change["changed_files"]] == ["code.py"]
        assert change["authority_drift"] == []
        role_attempt(
            "role.code-review",
            "critic",
            "codex",
            1,
            "initial",
            model="sol",
            effort="high",
        )
    dispatches = [
        dispatch
        for line in (run_dir / "role-dispatch.jsonl").read_text().splitlines()
        for dispatch in [json.loads(line)]
        if dispatch.get("state") != "opened"
    ]
    if primary:
        assert len(dispatches) == (6 if owner_exception else 4)
        assert sum(d["accepted"] for d in dispatches) == (4 if owner_exception else 3)
        assert {d["operation"] for d in dispatches} == {
            "role.plan-review",
            "role.code-review",
        }
        for dispatch in dispatches:
            if not dispatch["accepted"]:
                continue
            report = tmp_path / f"{dispatch['operation']}-{dispatch['attempt']}-artifact.txt"
            assert json.loads(report.read_text()) == primary_report
            ingested = run(
                "ingest-findings",
                "--run-dir",
                str(run_dir),
                "--kind",
                "plan" if dispatch["operation"] == "role.plan-review" else "code",
                "--artifact",
                str(report),
                "--candidate",
                dispatch["dispatch_candidate_id"],
                "--review-span-id",
                dispatch["intelligence_span_id"],
            )
            assert ingested.returncode == 0, ingested.stderr
        # Advice-driven correction changes final identity without another model call.
        (repository / "code.py").write_text("VALUE = 2  # Required constant.\n")
        implemented = capture(repository, run_dir)
        decision = tmp_path / "primary-decision-input.json"
        decision.write_text(
            json.dumps(
                {
                    "delta_assessment": "Added a comment after advice; behavior unchanged.",
                    "requirements_checked": "Constant remains 2; full gate required.",
                    "dispositions": [
                        {
                            "finding": identifier + ":F1",
                            "action": "decline",
                            "reason": "Requirement specifies a constant; no service needed.",
                            "verification": "",
                        }
                        for identifier in (
                            ["plan-1", "code-1", "code-2", "code-3"]
                            if owner_exception
                            else ["plan-1", "code-1", "code-2"]
                        )
                    ],
                }
            )
        )
        if owner_exception:
            budget = advisory.budget_path(repository, phase)
            clean_budget = budget.read_bytes()
            rows = [json.loads(line) for line in clean_budget.decode().splitlines()]
            permit = next(row for row in rows if "exception" in row)
            permit["exception"]["owner_evidence"]["statement"] = "Tampered approval"
            budget.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
            refused = run("accept-primary", "--run-dir", str(run_dir), "--input", str(decision))
            assert refused.returncode != 0 and "receipt digest mismatch" in refused.stderr, (
                refused.stderr
            )
            budget.write_bytes(clean_budget)
            registration_path = run_dir / "role-attempts.jsonl"
            clean_registrations = registration_path.read_bytes()
            registrations = [json.loads(line) for line in clean_registrations.decode().splitlines()]
            next(r for r in registrations if r["role"] == "critic" and r["attempt"] == 4)[
                "registered_at"
            ] = "changed"
            registration_path.write_text(
                "".join(json.dumps(row, sort_keys=True) + "\n" for row in registrations)
            )
            refused = run("accept-primary", "--run-dir", str(run_dir), "--input", str(decision))
            assert refused.returncode != 0 and "exception registration differs" in refused.stderr, (
                refused.stderr
            )
            registration_path.write_bytes(clean_registrations)
        accepted = run("accept-primary", "--run-dir", str(run_dir), "--input", str(decision))
        assert accepted.returncode == 0, accepted.stderr
        saved = (run_dir / "primary-decision.json").read_bytes()
        altered = json.loads(saved)
        altered["candidate_id"] = initial_product
        (run_dir / "primary-decision.json").write_text(json.dumps(altered))
        stale = run("validate", "--run-dir", str(run_dir), "--level", "acceptance")
        assert stale.returncode != 0 and "stale" in stale.stderr, stale.stderr
        (run_dir / "primary-decision.json").write_bytes(saved)
        continuation = tmp_path / "continuation"
        initialize(repository, continuation, mode="primary", phase=phase)
        carried = run("carry-advice", "--run-dir", str(continuation), "--source-run", str(run_dir))
        assert carried.returncode == 0, carried.stderr
        carried_rows = json.loads((continuation / "advisory-reports.json").read_text())
        assert len(carried_rows) == (4 if owner_exception else 3) and all(
            r["source_run"] == str(run_dir.resolve()) for r in carried_rows
        )
        decision_again = run(
            "accept-primary", "--run-dir", str(continuation), "--input", str(decision)
        )
        assert decision_again.returncode == 0, decision_again.stderr
    else:
        for dispatch in dispatches:
            if dispatch["operation"] in {"role.plan-review", "role.code-review"}:
                attach_review_metrics(
                    engine_root=repository,
                    trace_id=root.trace_id,
                    span_id=dispatch["intelligence_span_id"],
                    findings_reported=0,
                    actionable_findings=0,
                )
        if thorough:
            assert len(dispatches) == 5
            assert sum(item["idle_telemetry"] == "available" for item in dispatches) == 3
            assert sum(item["idle_telemetry"] == "unavailable" for item in dispatches) == 2
        else:
            assert len(dispatches) == 4
            assert all(item["idle_telemetry"] == "unavailable" for item in dispatches)
    candidate = tree_manifest_for_test(repository)
    assert candidate == implemented
    reviewed = run("mark-reviewed", "--run-dir", str(run_dir), "--expected-candidate", candidate)
    assert reviewed.returncode == 0, reviewed.stderr
    full_tree = subprocess.run(
        [str(TREE_ID), "--root", str(repository)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert full_tree.returncode == 0, full_tree.stderr
    assert full_tree.stdout.strip() != candidate
    if thorough:
        wrong_identity = run(
            "run-gate",
            "--run-dir",
            str(run_dir),
            "--candidate",
            full_tree.stdout.strip(),
            "--operation",
            "gate.focused",
            "--selection-reason",
            "full-tree identity must not substitute for product identity",
            "--",
            "/usr/bin/true",
            cwd=repository,
        )
        assert wrong_identity.returncode != 0
        assert "candidate mismatch" in wrong_identity.stderr
    focused = run(
        "run-gate",
        "--run-dir",
        str(run_dir),
        "--candidate",
        candidate,
        "--operation",
        "gate.focused",
        "--selection-reason",
        "focused proof",
        "--",
        "/usr/bin/true",
        cwd=repository,
    )
    assert focused.returncode == 0, focused.stderr
    if thorough:
        missing_artifact = tmp_path / "failed-gate-artifact.txt"
        failed_gate = run(
            "run-gate",
            "--run-dir",
            str(run_dir),
            "--candidate",
            candidate,
            "--operation",
            "gate.focused",
            "--attempt",
            "2",
            "--selection-reason",
            "failed artifact producer",
            "--artifact",
            str(missing_artifact),
            "--",
            "/usr/bin/false",
            cwd=repository,
        )
        assert failed_gate.returncode == 1 and "recorded with no digest" in failed_gate.stderr, (
            "DURABILITY FAILED GATE NOT RECORDED"
        )
        before_retry = run("validate", "--run-dir", str(run_dir))
        assert before_retry.returncode == 0, (
            "DURABILITY MISSING ARTIFACT STRANDED RUN: " + before_retry.stderr
        )
        failed_row = json.loads((run_dir / "gates.jsonl").read_text().splitlines()[-1])
        assert (
            failed_row["artifact_required"]
            and failed_row["artifact_sha256"] is None
            and failed_row["exit_code"] == 1
        )
        review_gate_output(run_dir, failed_gate)
    complete_orchestration(repository, run_dir)
    if thorough:
        review_gate_output(run_dir, focused)
        missing_final = run(
            "run-gate",
            "--run-dir",
            str(run_dir),
            "--candidate",
            candidate,
            "--operation",
            "gate.implementation",
            "--attempt",
            "2",
            "--selection-reason",
            "missing final output",
            "--artifact",
            str(tmp_path / "missing-final.txt"),
            "--final",
            "--",
            "/usr/bin/true",
            cwd=repository,
        )
        assert missing_final.returncode == 2 and "capture is incomplete" in missing_final.stderr, (
            "DURABILITY MISSING FINAL CAPTURE REPORTED GREEN"
        )
        review_gate_output(run_dir, missing_final)
        no_seal = run("validate", "--run-dir", str(run_dir), "--level", "acceptance")
        assert no_seal.returncode == 2 and "no successful final gate" in no_seal.stderr, (
            "DURABILITY OUTPUTLESS FINAL WAS ACCEPTED: " + no_seal.stderr
        )
    artifact = tmp_path / "gate.txt"
    artifact.write_text("PASS\n")
    final = run(
        "run-gate",
        "--run-dir",
        str(run_dir),
        "--candidate",
        candidate,
        "--operation",
        "gate.implementation",
        "--selection-reason",
        "final proof",
        "--artifact",
        str(artifact),
        "--final",
        "--",
        *IMPLEMENTATION_ARGV,
        cwd=repository,
    )
    assert final.returncode == 0, final.stderr
    gates = [json.loads(line) for line in (run_dir / "gates.jsonl").read_text().splitlines()]
    assert gates[-1]["artifact_sha256"] == hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert gates[-1]["final"]
    assert all(gate["warning_count"] is None for gate in gates)
    if thorough:
        artifact.unlink()
        for key in ("artifact_sha256", "diagnostics_sha256"):
            stored = run_dir / "retained-artifacts" / gates[-1][key]
            original = stored.read_bytes()
            for changed in (b"altered retained gate evidence", None):
                if changed is None:
                    stored.unlink()
                else:
                    stored.write_bytes(changed)
                refused = run("validate", "--run-dir", str(run_dir))
                assert refused.returncode == 2 and "retained artifact" in refused.stderr, (
                    "DURABILITY GATE BYTES ACCEPTED: " + refused.stderr
                )
            stored.write_bytes(original)
    if not thorough:
        review_gate_output(run_dir, focused)
        review_gate_output(run_dir, final)
    if thorough:
        unreviewed = run("validate", "--run-dir", str(run_dir), "--level", "acceptance")
        assert unreviewed.returncode == 2
        assert "gate diagnostics remain unreviewed" in unreviewed.stderr
        wrong_review = run(
            "review-gate",
            "--run-dir",
            str(run_dir),
            "--gate",
            "f" * 64,
            "--warning-count",
            "0",
            "--summary",
            "Wrong execution must refuse.",
        )
        assert wrong_review.returncode == 2
        review_gate_output(run_dir, focused)
        reviewed = review_gate_output(run_dir, final)
        review_bytes = (run_dir / "gate-reviews.jsonl").read_bytes()
        review_gate_output(run_dir, final)
        assert (run_dir / "gate-reviews.jsonl").read_bytes() == review_bytes
        key = final.stdout.split("GATE RECORDED ", 1)[1].split(";", 1)[0]
        correction = [
            "review-gate",
            "--run-dir",
            str(run_dir),
            "--gate",
            key,
            "--warning-count",
            "2",
            "--summary",
            "Two explained fixture warnings; correcting the observation.",
        ]
        assert run(*correction).returncode == 2
        corrected = run(*correction, "--supersedes", reviewed.stdout.split()[2])
        assert corrected.returncode == 0, corrected.stderr
        assert len((run_dir / "gates.jsonl").read_text().splitlines()) == 4
        assert len((run_dir / "gate-reviews.jsonl").read_text().splitlines()) == 5
    validated = run(
        "validate",
        "--run-dir",
        str(run_dir),
        "--level",
        "acceptance",
        "--required-final-command",
        IMPLEMENTATION_COMMAND,
    )
    assert validated.returncode == 0, validated.stderr
    finish_span(
        engine_root=repository,
        trace_id=root.trace_id,
        span_id=root.span_id,
        outcome="success",
    )
    finalize_trace(engine_root=repository, trace_id=root.trace_id)
    if not (thorough or primary):
        json_summary = None
    else:
        json_summary = run("timing-summary", "--run-dir", str(run_dir), "--format", "json")
    if json_summary is not None:
        markdown = run("timing-summary", "--run-dir", str(run_dir), "--format", "markdown")
        assert json_summary.returncode == markdown.returncode == 0
        projection = json.loads(json_summary.stdout)
        if primary:
            assert projection["authority_mode"] == "primary"
            assert projection["advisory_reports"] == (4 if owner_exception else 3)
            assert len(projection["primary_dispositions"]) == (4 if owner_exception else 3)
        else:
            assert projection["retry_ns"] > 0
            assert projection["failed_ns"] > 0
        for slow in projection["slowest_spans"]:
            assert slow["operation"] in markdown.stdout

        assert f"Execution trace: {projection['trace_id']}" in markdown.stdout

    close_text = (
        f"## 2026-01-01 10:00 — END\n\nPhase {phase} — accepted implementation\n"
        "\nStatus bookkeeping and handoff remain pending.\n\nLessons:\n- none\n"
    )
    close_block = tmp_path / "accepted-close.md"
    close_block.write_text(close_text)
    close_arguments = (
        "close",
        "--run-dir",
        str(run_dir),
        "--outcome",
        "accepted",
        "--reason-code",
        "all-gates-green",
        "--log-block",
        str(close_block),
        "--required-final-command",
        IMPLEMENTATION_COMMAND,
    )
    if thorough or primary:
        for relative, replacement, diagnostic in (
            (
                "policies/delivery.md",
                b"# Delivery\n\nGoverning edits are now permitted.\n",
                "declared authority changed; re-review in a fresh evidence run",
            ),
            (
                "plan/INDEX.md",
                captured_index.replace(b"Retain both close gates.", b"Omit the handoff gate."),
                "declared authority changed; re-review in a fresh evidence run",
            ),
        ):
            target = repository / relative
            try:
                target.write_bytes(replacement)
                refused = run(*close_arguments)
                assert refused.returncode == 2, refused.stdout + refused.stderr
                expected = "primary acceptance is stale" if primary else diagnostic
                assert expected in refused.stderr
                assert not (run_dir / "closure.json").exists()
            finally:
                target.write_bytes(governing_bytes[relative])
    assert all((repository / name).read_bytes() == body for name, body in governing_bytes.items())
    if parent_run is not None:
        close_arguments += ("--parent-run", str(parent_run))
    if accept_only:
        closed = run(*close_arguments)
        assert closed.returncode == 0, closed.stderr
        return run_dir
    ledger_after = tmp_path / "phase-transition.json"
    ancestors = (
        ["qualification-child-package", "qualification-work-package"]
        if case == "1.1.1"
        else ["qualification-work-package"]
        if parent_run is not None
        else []
    )
    proposed = phase_completion(
        repository,
        phase,
        ancestors=ancestors,
        remaining="An unstarted sibling remains" if case == "1.1" and not final_child else None,
    )
    ledger_after.write_text(json.dumps(proposed))
    close_arguments += ("--ledger-after", str(ledger_after))
    if thorough:
        invalid = json.loads(json.dumps(proposed))
        invalid["events"][0]["previous"] = "0" * 32
        ledger_after.write_text(json.dumps(invalid))
        refused = run(*close_arguments)
        assert refused.returncode == 2 and "transition is stale" in refused.stderr, refused.stderr
        assert not (run_dir / "closure.json").exists()
        ledger_after.write_text(json.dumps(proposed))
    if parent_run is not None:
        wrong_parent = run(*close_arguments, "--parent-run", str(run_dir))
        assert wrong_parent.returncode == 2
        assert "missing evidence file: closure.json" in wrong_parent.stderr
        parent_closure = parent_run / "closure.json"
        clean_closure = parent_closure.read_bytes()
        try:
            invalid_parent = json.loads(clean_closure)
            invalid_parent["status"] = "failed"
            parent_closure.write_text(json.dumps(invalid_parent))
            refused_parent = run(*close_arguments)
            assert (
                refused_parent.returncode == 2
                and "not a genuine matching accepted closure" in refused_parent.stderr
            ), refused_parent.stderr
        finally:
            parent_closure.write_bytes(clean_closure)
    closed = run(*close_arguments)
    assert closed.returncode == 0, closed.stderr
    if thorough:
        repeated = run(*close_arguments)
        assert repeated.returncode == 0, repeated.stderr
    assert (
        sum(
            path.read_text().count(close_text) for path in (repository / "log/entries").glob("*.md")
        )
        == 1
    )
    closure = json.loads((run_dir / "closure.json").read_text())
    assert closure["status"] == "complete" and closure["outcome"] == "accepted"
    assert index.read_bytes() == captured_index
    if accept_only:
        return run_dir
    if thorough:
        record_path = run_dir / "closure.json"
        clean_record = record_path.read_bytes()
        try:
            corrupted = json.loads(clean_record)
            corrupted["ledger_transition"]["after_sha256"] = corrupted["ledger_transition"][
                "before_sha256"
            ]
            record_path.write_text(json.dumps(corrupted))
            refused_record = run(*close_arguments, "--verify-handoff")
            assert refused_record.returncode == 2
            assert "not a genuine matching accepted closure" in refused_record.stderr
        finally:
            record_path.write_bytes(clean_record)
    retried = run(*close_arguments)
    assert retried.returncode == 0, retried.stderr
    verified = run(*close_arguments, "--verify-handoff")
    assert verified.returncode == 0, verified.stderr
    if primary:
        live_files = (
            subprocess.check_output(
                ["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=repository
            )
            .decode()
            .split("\0")
        )
        subprocess.run(
            ["git", "add", "--", *sorted(set(name for name in live_files if name))],
            cwd=repository,
            check=True,
        )
        staged_command = [
            str(ROOT / "bin/multioperator"),
            "validate",
            "--root",
            str(repository),
            "--staged",
        ]
        staged_ok = subprocess.run(staged_command, capture_output=True, text=True)
        assert staged_ok.returncode == 0, (
            "ACCEPTED PHASE CANNOT PASS STAGED VALIDATION: " + staged_ok.stderr
        )
        execution = repository / "EXECUTION_LOG.jsonl"
        execution_original = execution.read_bytes()
        try:
            execution.write_bytes(b"different staged ledger\n")
            subprocess.run(["git", "add", "--", "EXECUTION_LOG.jsonl"], cwd=repository, check=True)
            execution.write_bytes(execution_original)
            refused_staged = subprocess.run(staged_command, capture_output=True, text=True)
            assert refused_staged.returncode == 2 and "execution_prefix" in refused_staged.stderr, (
                "STAGED CLOSE USED WORKING LEDGER"
            )
        finally:
            execution.write_bytes(execution_original)
            subprocess.run(["git", "add", "--", "EXECUTION_LOG.jsonl"], cwd=repository, check=True)
        assert subprocess.run(staged_command, capture_output=True, text=True).returncode == 0
    # Genuine accepted completion still depends on retained original inputs and closing-log bytes.
    if primary or thorough:
        closure_value = json.loads((run_dir / "closure.json").read_text())
        retained_path = repository / next(
            name for name in closure_value["qualification"]["files"] if name.endswith("gates.jsonl")
        )
        retained_bytes = retained_path.read_bytes()
        try:
            retained_path.unlink()
            missing_input = run(*close_arguments, "--verify-handoff")
            assert missing_input.returncode == 2, "PHASE CLOSE LOST INPUT ADMITTED"
            retained_path.write_bytes(retained_bytes + b" ")
            mutated_input = run(*close_arguments, "--verify-handoff")
            assert mutated_input.returncode == 2, "PHASE CLOSE MUTATED INPUT ADMITTED"
        finally:
            retained_path.write_bytes(retained_bytes)
        for key in ("execution_prefix", "budget_prefix"):
            prefix = closure_value["qualification"][key]
            if prefix is None:
                continue
            retained_ledger = repository / prefix["path"]
            original_ledger = retained_ledger.read_bytes()
            try:
                assert original_ledger
                retained_ledger.write_bytes(bytes([original_ledger[0] ^ 1]) + original_ledger[1:])
                invalid_ledger = subprocess.run(
                    [
                        str(ROOT / "bin/multioperator"),
                        "validate",
                        "--root",
                        str(repository),
                    ],
                    capture_output=True,
                    text=True,
                )
                assert invalid_ledger.returncode == 2 and key in invalid_ledger.stderr, (
                    "PHASE CLOSE MUTATED LEDGER PREFIX ADMITTED"
                )
            finally:
                retained_ledger.write_bytes(original_ledger)
        close_entry = next(
            path
            for path in (repository / "log/entries").glob("*.md")
            if close_text in path.read_text()
        )
        entry_bytes = close_entry.read_bytes()
        try:
            close_entry.unlink()
            missing_log = run(*close_arguments, "--verify-handoff")
            assert missing_log.returncode == 2 and "log entry is missing" in missing_log.stderr, (
                "PHASE CLOSE LOST LOG ADMITTED"
            )
        finally:
            close_entry.write_bytes(entry_bytes)
        assert run(*close_arguments, "--verify-handoff").returncode == 0
    if not thorough:
        return None
    handoff = subprocess.run(
        [str(repository / "bin/check"), "all"],
        cwd=repository,
        text=True,
        capture_output=True,
        check=False,
    )
    assert handoff.returncode == 0, handoff.stdout + handoff.stderr
    assert "CATALOGS OK" in handoff.stdout

    # Delivery is a real ordinary commit and fast-forward to a disposable remote.
    remote = tmp_path / "delivery.git"
    subprocess.run(["git", "init", "--bare", "-q", "-b", "master", str(remote)], check=True)
    subprocess.run(
        ["git", "push", str(remote), "master"],
        cwd=repository,
        capture_output=True,
        check=True,
    )
    paths = (
        subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"],
            cwd=repository,
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .split("\0")
    )
    paths = sorted(set(item for item in paths if item))
    subprocess.run(["git", "add", "--", *paths], cwd=repository, check=True)
    subprocess.run(
        ["git", "commit", "-q", "-m", "Deliver qualified fixture"],
        cwd=repository,
        check=True,
    )
    subprocess.run(
        ["git", "push", str(remote), "master"],
        cwd=repository,
        capture_output=True,
        check=True,
    )
    local_head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=repository, capture_output=True, check=True
    ).stdout
    remote_head = subprocess.run(
        ["git", "--git-dir", str(remote), "rev-parse", "master"],
        capture_output=True,
        check=True,
    ).stdout
    assert local_head == remote_head
    clean = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repository,
        capture_output=True,
        check=True,
    )
    assert not clean.stdout

    # Actual post-delivery disposition, without manufacturing another phase run.
    completion = tmp_path / "completion.json"
    proof = tmp_path / "canonical-proof.txt"
    proof.write_bytes(b"required canonical fixture evidence")
    reference = {
        "path": str(proof),
        "sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
    }
    build = tmp_path / "incremental-build"
    build.mkdir()
    retired_output = tmp_path / "disposable-output"
    worktree = tmp_path / "temporary\nworktree"
    subprocess.run(
        ["git", "worktree", "add", "-b", "delivered-temp", str(worktree)],
        cwd=repository,
        capture_output=True,
        check=True,
    )
    retirement = {
        "integration": reference,
        "released_ownership": reference,
        "terminal": reference,
        "tip": None,
        "integrated_into": None,
    }
    resources = [
        {
            "kind": "generated-output",
            "target": str(build),
            "disposition": "retained",
            "reason": "Current incremental compiler output",
            "required_evidence": [],
            "retirement": None,
        },
        {
            "kind": "generated-output",
            "target": str(retired_output),
            "disposition": "retired",
            "reason": "Disposable output removed after integration",
            "required_evidence": [reference],
            "retirement": retirement,
        },
        {
            "kind": "worktree",
            "target": str(worktree),
            "disposition": "retired",
            "reason": "Scope writer released; source integrated",
            "required_evidence": [reference],
            "retirement": retirement,
        },
        {
            "kind": "branch",
            "target": "delivered-temp",
            "disposition": "retired",
            "reason": "Exact temporary tip integrated",
            "required_evidence": [],
            "retirement": {
                **retirement,
                "tip": local_head.decode().strip(),
                "integrated_into": local_head.decode().strip(),
            },
        },
    ]
    record = {
        "scope": "Delivered synthetic library",
        "inventory_complete": True,
        "resources": resources[:3],
    }

    def completion_result():
        completion.write_text(json.dumps(record))
        return run(
            "verify-completion",
            "--repository",
            str(repository),
            "--record",
            str(completion),
        )

    result = completion_result()
    assert result.returncode == 2 and "still exists or is registered" in result.stderr, (
        "COMPLETION ACTIVE RESOURCE ACCEPTED: " + result.stderr
    )
    moved_worktree = tmp_path / "moved-worktree"
    worktree.rename(moved_worktree)
    result = completion_result()
    assert result.returncode == 2 and "still exists or is registered" in result.stderr, (
        "COMPLETION REGISTERED RESOURCE HIDDEN: " + result.stderr
    )
    moved_worktree.rename(worktree)
    subprocess.run(["git", "worktree", "remove", str(worktree)], cwd=repository, check=True)
    record["resources"] = resources
    result = completion_result()
    assert result.returncode == 2 and "still exists or is registered" in result.stderr, (
        "COMPLETION LIVE BRANCH HIDDEN: " + result.stderr
    )
    subprocess.run(
        ["git", "branch", "-d", "delivered-temp"],
        cwd=repository,
        capture_output=True,
        check=True,
    )
    result = completion_result()
    assert result.returncode == 0 and json.loads(result.stdout)["complete"], (
        "COMPLETION VALID DISPOSITION REFUSED: " + result.stderr
    )
    assert build.is_dir(), "COMPLETION USEFUL BUILD REMOVED"
    assert proof.read_bytes() == b"required canonical fixture evidence", (
        "COMPLETION EVIDENCE ALTERED"
    )
    # Each refusal reaches the changed completion boundary, not an earlier phase gate.
    cases = [
        (record, "inventory_complete", False, "complete resource inventory"),
        (resources[0], "reason", "", "current reason"),
        (
            resources[0],
            "target",
            str(tmp_path / "absent-build"),
            "retained completion resource is absent",
        ),
        (resources[1], "retirement", None, "retirement requires"),
        (
            resources[1],
            "required_evidence",
            [{**reference, "sha256": "0" * 64}],
            "evidence digest mismatch",
        ),
        (resources[3]["retirement"], "tip", "0" * 40, "Git readback failed"),
    ]
    tree = subprocess.run(
        ["git", "rev-parse", "HEAD^{tree}"],
        cwd=repository,
        capture_output=True,
        check=True,
        text=True,
    ).stdout.strip()
    unintegrated = subprocess.run(
        ["git", "commit-tree", tree, "-m", "Unintegrated synthetic history"],
        cwd=repository,
        capture_output=True,
        check=True,
        text=True,
    ).stdout.strip()
    cases.append((resources[3]["retirement"], "tip", unintegrated, "Git readback failed"))
    for owner, key, broken, diagnostic in cases:
        original = owner[key]
        owner[key] = broken
        try:
            result = completion_result()
            assert result.returncode == 2 and diagnostic in result.stderr, (
                "COMPLETION FALSE CLAIM ACCEPTED: " + diagnostic + result.stderr
            )
        finally:
            owner[key] = original
    resources[0]["disposition"] = "blocked"
    resources[0]["reason"] = (
        "Current writer has not released this build; next action is owner handoff"
    )
    result = completion_result()
    assert result.returncode == 2 and json.loads(result.stdout)["blocked"] == 1, (
        "COMPLETION BLOCKER HIDDEN: " + result.stdout + result.stderr
    )
    record["resources"] = []
    result = completion_result()
    assert result.returncode == 0 and json.loads(result.stdout)["resources"] == 0, (
        "COMPLETION EMPTY INVENTORY REFUSED: " + result.stderr
    )

    (repository / "code.py").write_text("VALUE = 3\n")
    stale = run(
        "record-gate",
        "--run-dir",
        str(run_dir),
        "--candidate",
        candidate,
        "--selection-reason",
        "Final authoritative gate",
        "--exit-code",
        "0",
        "--warning-count",
        "0",
        "--",
        *IMPLEMENTATION_ARGV,
    )
    assert stale.returncode == 2
    assert "candidate mismatch" in stale.stderr


REVIEWER_PERSONAS = (
    ".claude/agents/plan-reviewer.md",
    ".claude/agents/code-critic.md",
)


# --- The pre-finalization latch and the derived-metrics overlay ----------------
#
# Two halves of one contract. The latch refuses an unmeasured review pass while
# the trace is still open, which is the only window in which an honest re-ingest
# can repair it. The overlay is the sanctioned recovery for the residue the
# latch cannot reach: a pass that really succeeded, whose batch was structurally
# refused, discovered after the trace closed.


def review_artifact(path: Path, findings: list[dict[str, object]], **extra: object) -> Path:
    """A critic artifact in the markdown envelope the native venues emit."""
    document: dict[str, object] = {"verdict": "REVISE", "findings": findings, **extra}
    path.write_text(
        "## Finding Evidence\n```json\n" + json.dumps(document) + "\n```\n\n## Verdict: REVISE\n",
        encoding="utf-8",
    )
    return path


def ingest_artifact(
    run_dir: Path, candidate: str, artifact: Path, span_id: str
) -> subprocess.CompletedProcess[str]:
    return run(
        "ingest-findings",
        "--run-dir",
        str(run_dir),
        "--kind",
        "code",
        "--candidate",
        candidate,
        "--review-span-id",
        span_id,
        "--artifact",
        str(artifact),
    )


# --- Candidate drift under an in-flight dispatch ------------------------------
#
# `kickoff-tree-id` hashes nonignored untracked files, so any write by any
# session moves the candidate. The three acceptance checks below are exercised
# for independence on purpose: each of the first three tests constructs a drift
# that passes the other two checks and fails only its own, because a layered
# rule whose layers are never isolated is one check plus two decorations.


DRIFT_MARKERS = ("drift-partition:", "drift-reviewed-surface:", "drift-authority:")


def write_repo_file(repository: Path, relative: str, text: str) -> None:
    target = repository / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def dispatch_rows(run_dir: Path) -> list[dict[str, object]]:
    return [
        row
        for line in (run_dir / "role-dispatch.jsonl").read_text().splitlines()
        if line.strip()
        for row in [json.loads(line)]
        if row.get("state") != "opened"
    ]


def drifting_attempt(
    repository: Path,
    run_dir: Path,
    mutate,
    *,
    operation: str = "role.code-review",
    role: str = "critic",
    attempt: int = 1,
    accepted: bool = True,
    record_open_candidate: bool = True,
) -> tuple[str, str, str]:
    """One dispatch whose tree moved between dispatch-open and dispatch-return.

    Returns `(dispatch candidate, return candidate, intelligence span id)`.
    """
    metadata = json.loads((run_dir / "run.json").read_text())
    trace_id = metadata["telemetry_trace_id"]
    root_span_id = metadata["telemetry_root_span_id"]
    handoff = run_dir / f"{operation}-{attempt}.json"
    registered = run(
        "register-role-attempt",
        "--run-dir",
        str(run_dir),
        "--operation",
        operation,
        "--attempt",
        str(attempt),
        "--role",
        role,
        "--harness",
        "native",
        "--reason",
        "initial",
        "--output",
        str(handoff),
    )
    assert registered.returncode == 0, registered.stderr
    opened = run("current-candidate", "--run-dir", str(run_dir), "--reason", "dispatch")
    assert opened.returncode == 0, opened.stderr
    dispatch_candidate = opened.stdout.strip()
    intelligence = start_span(
        engine_root=repository,
        trace_id=trace_id,
        parent_span_id=root_span_id,
        category="intelligence",
        operation=operation,
        attempt=attempt,
        role=role,
        harness="native",
    )
    dispatch_opened = open_role_dispatch(
        run_dir,
        handoff,
        intelligence.span_id,
        dispatch_candidate=(dispatch_candidate if record_open_candidate else None),
    )
    assert dispatch_opened.returncode == 0, dispatch_opened.stderr
    wait = start_span(
        engine_root=repository,
        trace_id=trace_id,
        parent_span_id=intelligence.span_id,
        category="wait",
        operation=operation,
        attempt=attempt,
        role=role,
        harness="native",
    )
    mutate(repository)
    for span_id in (wait.span_id, intelligence.span_id):
        finish_span(
            engine_root=repository,
            trace_id=trace_id,
            span_id=span_id,
            outcome="success",
            exit_code=0,
        )
    arguments = [
        "record-role-dispatch",
        "--run-dir",
        str(run_dir),
        "--registration",
        str(handoff),
        "--state",
        "accepted" if accepted else "rejected",
        "--idle-telemetry",
        "unavailable" if accepted else "not-dispatched",
        "--intelligence-span-id",
        intelligence.span_id,
    ]
    if accepted:
        arguments.extend(["--wait-span-id", wait.span_id])
    dispatched = run(*arguments)
    assert dispatched.returncode == 0, dispatched.stderr
    row = [
        item
        for item in dispatch_rows(run_dir)
        if item["operation"] == operation and item["attempt"] == attempt
    ][0]
    return dispatch_candidate, str(row["return_candidate_id"]), intelligence.span_id


def add_lesson(repository: Path) -> None:
    write_repo_file(repository, "lessons/silent-guard-drift.md", "# Lesson\n")


def stale_batch(tmp_path: Path, dispatch: str, name: str = "critic.md") -> Path:
    """A critic batch stamped with the candidate the critic was dispatched at."""
    return review_artifact(
        tmp_path / name,
        [
            finding(
                "CODE-F002",
                dispatch,
                state="rejected-with-evidence",
                resolved_in=dispatch,
            )
        ],
    )


def _assert_bookkeeping_review_custody(repository: Path, tmp_path: Path) -> None:
    """Bookkeeping preserves review identity without an exception ledger."""
    run_dir = tmp_path / "run"
    initialize(repository, run_dir)
    dispatch, returned, span_id = drifting_attempt(repository, run_dir, add_lesson)
    assert dispatch == returned
    assert not (run_dir / "candidate-drift.jsonl").exists()
    assert (
        ingest_artifact(run_dir, returned, stale_batch(tmp_path, dispatch), span_id).returncode == 0
    )
    assert run("validate", "--run-dir", str(run_dir)).returncode == 0
    assert "accept-candidate-drift" not in run("--help").stdout
    # The same pass cannot hide an active edit behind an old resolution stamp.
    (repository / "code.py").write_text("VALUE = 2\n")
    current = run(
        "current-candidate", "--run-dir", str(run_dir), "--reason", "active edit"
    ).stdout.strip()
    assert current != returned
    refused = ingest_artifact(run_dir, current, stale_batch(tmp_path, dispatch), span_id)
    assert refused.returncode == 2
    assert "resolved_in does not match" in refused.stderr
    # Even bookkeeping is protected when it is explicitly reviewed.
    captured = capture(repository, run_dir)
    assert captured == current
    reviewed = finding("CODE-F003", current, state="rejected-with-evidence", resolved_in=current)
    reviewed["affected_paths"] = ["lessons/silent-guard-drift.md"]
    assert ingest(run_dir, tmp_path, [reviewed], candidate=current).returncode == 0
    (repository / "lessons/silent-guard-drift.md").write_text("changed after review\n")
    protected = run("validate", "--run-dir", str(run_dir))
    assert protected.returncode == 2
    assert "reviewed bookkeeping changed" in protected.stderr

    marked = run("mark-reviewed", "--run-dir", str(run_dir), "--expected-candidate", current)
    assert marked.returncode == 2
    assert "reviewed bookkeeping changed" in marked.stderr

    # A gate that changes only bookkeeping still fails its full-tree custody check.
    (repository / "bin/test").write_text(
        "#!/bin/sh\nprintf 'gate mutation\\n' >> EXECUTION_LOG.jsonl\n"
    )
    gate_dir = tmp_path / "mutating-gate"
    gate_candidate = initialize(repository, gate_dir, evidence_lane="light")
    gate_result = run(
        "run-gate",
        "--run-dir",
        str(gate_dir),
        "--candidate",
        gate_candidate,
        "--operation",
        "gate.implementation",
        "--attempt",
        "1",
        "--final",
        "--selection-reason",
        "prove bookkeeping cannot hide gate mutation",
        "--",
        *IMPLEMENTATION_ARGV,
    )
    assert gate_result.returncode == 2, gate_result.stderr
    gate_row = json.loads((gate_dir / "gates.jsonl").read_text())
    assert gate_row["candidate_id"] != gate_row["candidate_after_id"]
    assert gate_row["product_candidate_id"] == gate_row["product_candidate_after_id"]

    # Explicitly declared bookkeeping authority is independently protected.
    authority_dir = tmp_path / "bookkeeping-authority"
    initialize(repository, authority_dir, authorities=("phase.md", "EXECUTION_LOG.jsonl"))
    with (repository / "EXECUTION_LOG.jsonl").open("a") as log:
        log.write("changed declared authority\n")
    refused_authority = run("validate", "--run-dir", str(authority_dir))
    assert refused_authority.returncode == 2
    assert "reviewed bookkeeping changed" in refused_authority.stderr


def test_owner_exception_uses_pinned_watcher_and_acceptance(
    repository: Path, tmp_path: Path
) -> None:
    """One extra independent launch completes the real primary evidence lifecycle."""
    _assert_complete_synthetic_kickoff(
        repository,
        tmp_path / "exception",
        phase="1",
        primary=True,
        owner_exception=True,
    )


def test_owner_exception_budget_is_scoped_atomic_and_auditable(tmp_path: Path) -> None:
    """The actual shared ledger boundary guards one launch, including recovery."""
    from concurrent.futures import ThreadPoolExecutor

    root = tmp_path / "repo"
    root.mkdir()
    run_dir = tmp_path / "run"
    operation = "role.code-review"
    evidence = {
        "source": "fixture authenticated operator channel",
        "reference": "fixture request",
        "statement": "One extra independent review of this exact correction.",
    }
    registration = {"operation": operation, "attempt": 3}
    for attempt in (1, 2):
        advisory.start(
            root,
            "1",
            run_dir,
            operation,
            attempt,
            "Initial review" if attempt == 1 else "Concrete correction",
        )
    ledger = advisory.budget_path(root, "1")
    original = ledger.read_bytes()
    with pytest.raises(advisory.AdvisoryError, match="maximum two"):
        advisory.start(root, "1", run_dir, operation, 3, "Another correction")
    for bad in ({}, {**evidence, "statement": ""}):
        with pytest.raises(advisory.AdvisoryError, match="owner evidence"):
            advisory.grant_exception(root, "1", run_dir, registration, "a" * 64, "Exact fix", bad)
    permit = advisory.grant_exception(
        root, "1", run_dir, registration, "a" * 64, "Exact fix", evidence
    )
    prefix = ledger.read_bytes()
    assert prefix.startswith(original)
    with pytest.raises(advisory.AdvisoryError, match="pending or consumed"):
        advisory.grant_exception(root, "1", run_dir, registration, "a" * 64, "Exact fix", evidence)
    for candidate, target, record in [
        ("b" * 64, run_dir, registration),
        ("a" * 64, tmp_path / "other", registration),
        ("a" * 64, run_dir, {**registration, "attempt": 4}),
        ("a" * 64, run_dir, {**registration, "operation": "role.plan-review"}),
    ]:
        with pytest.raises(advisory.AdvisoryError, match="maximum two"):
            advisory.start(
                root,
                "1",
                target,
                operation,
                3,
                "Exact fix",
                registration=record,
                candidate=candidate,
            )
    for field, value in [
        ("phase", "2"),
        ("repository", str(tmp_path / "elsewhere")),
        ("operation", "role.plan-review"),
        ("prefix_sha256", "b" * 64),
        ("owner_evidence", {}),
    ]:
        rows = [json.loads(line) for line in prefix.decode().splitlines()]
        rows[-1]["exception"][field] = value
        # Keep the content digest honest: scope/prefix validation must reject independently.
        rows[-1]["exception_sha256"] = advisory.digest(rows[-1]["exception"])
        text = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        with pytest.raises(advisory.AdvisoryError, match="exception"):
            advisory.validate_budget(root, "1", text)

    def launch() -> dict:
        return advisory.start(
            root,
            "1",
            run_dir,
            operation,
            3,
            "Exact fix",
            registration=registration,
            candidate="a" * 64,
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(launch) for _ in range(2)]
        outcomes = []
        for future in futures:
            try:
                outcomes.append(future.result())
            except advisory.AdvisoryError as error:
                assert "already launched" in str(error)
    assert len(outcomes) == 1
    claim = outcomes[0]
    assert claim["exception_sha256"] == permit and claim["pass"] == 3
    # This is the watcher's existing no-child cancellation, never a launched failure.
    advisory.cancel_unstarted(root, "1", claim)
    assert len(advisory.launches(root, "1")) == 2
    with pytest.raises(advisory.AdvisoryError, match="retry changed"):
        advisory.grant_exception(root, "1", run_dir, registration, "b" * 64, "Exact fix", evidence)
    replacement = {**registration, "attempt": 4}
    advisory.grant_exception(root, "1", run_dir, replacement, "a" * 64, "Exact fix", evidence)
    launched = advisory.start(
        root,
        "1",
        run_dir,
        operation,
        4,
        "Retry unstarted child",
        registration=replacement,
        candidate="a" * 64,
    )
    assert launched["pass"] == 3 and ledger.read_bytes().startswith(prefix)
    # Any real child, including an error/timeout, remains charged unless watcher reports no child.
    with pytest.raises(advisory.AdvisoryError, match="prefix mismatch"):
        advisory.grant_exception(
            root,
            "1",
            run_dir,
            {**replacement, "attempt": 5},
            "a" * 64,
            "Exact fix",
            evidence,
        )
    with pytest.raises(advisory.AdvisoryError, match="maximum two"):
        advisory.start(
            root,
            "1",
            run_dir,
            operation,
            5,
            "Fourth pass",
            registration=replacement,
            candidate="a" * 64,
        )
    rows = advisory.validate_budget(root, "1", ledger.read_text())
    assert len(advisory.active_launches(rows)) == 3
    rows[-1]["candidate_id"] = "b" * 64
    with pytest.raises(advisory.AdvisoryError, match="mismatched"):
        advisory.validate_budget(
            root, "1", "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        )


@pytest.mark.parametrize("advisory_continuation", ["historical-gap"], indirect=True)
def test_historical_advice_attestation_preserves_originals(advisory_continuation, tmp_path):
    repository, first, second, target = advisory_continuation
    budget = advisory.budget_path(repository, "1.1")
    saved_budget = budget.read_bytes()
    originals = {
        p: p.read_bytes() for root in (first, second) for p in root.rglob("*") if p.is_file()
    }
    refused = run("carry-advice", "--run-dir", str(target), "--source-run", str(second))
    assert refused.returncode != 0
    assert "not contiguous" in refused.stderr
    assert json.loads((first / "advisory-reports.json").read_text()) == []
    attested = run(
        "attest-advice-source",
        "--run-dir",
        str(target),
        "--source-run",
        str(second),
        "--predecessor-run",
        str(first),
    )
    assert attested.returncode == 0, attested.stderr
    carried = run("carry-advice", "--run-dir", str(target), "--source-run", str(second))
    assert carried.returncode == 0, carried.stderr
    reports = json.loads((target / "advisory-reports.json").read_text())
    assert len(reports) == 1 and reports[0]["report_id"] == "plan-2"
    original = json.loads((second / "advisory-reports.json").read_text())[0]
    assert {k: v for k, v in reports[0].items() if k != "source_run"} == original

    def replay():
        return run(
            "attest-advice-source",
            "--run-dir",
            str(target),
            "--source-run",
            str(second),
            "--predecessor-run",
            str(first),
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        replays = list(pool.map(lambda _: replay(), range(2)))
    assert all(item.returncode == 0 for item in replays), [item.stderr for item in replays]
    assert len((target / "advice-source-attestations.jsonl").read_text().splitlines()) == 1
    # A later continuation inherits exactly the same attestation and original report joins.
    later = tmp_path / "later"
    initialize(repository, later, mode="primary")
    passed = run("carry-advice", "--run-dir", str(later), "--source-run", str(target))
    assert passed.returncode == 0, passed.stderr
    assert json.loads((later / "advisory-reports.json").read_text()) == reports
    decision = tmp_path / "decision.json"
    decision.write_text(
        json.dumps(
            {
                "delta_assessment": "Original report retained without relabeling.",
                "requirements_checked": "Candidate remains the same constant.",
                "dispositions": [],
            }
        )
    )
    accepted = run("accept-primary", "--run-dir", str(later), "--input", str(decision))
    assert accepted.returncode == 0, accepted.stderr
    valid = run("validate", "--run-dir", str(later), "--level", "integrity")
    assert valid.returncode == 0, valid.stderr
    assert budget.read_bytes() == saved_budget
    assert all(p.read_bytes() == data for p, data in originals.items())
    rows = [json.loads(line) for line in budget.read_text().splitlines()]
    rows[0]["cause"] = "Altered but structurally valid past cause"
    budget.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    changed_budget = run("carry-advice", "--run-dir", str(later), "--source-run", str(target))
    assert changed_budget.returncode != 0 and "budget prefix changed" in changed_budget.stderr
    budget.write_bytes(saved_budget)
    # Mutating preserved source evidence invalidates every later use, never a fallback.
    (first / "role-attempts.jsonl").write_text("[]\n")
    rejected = run("carry-advice", "--run-dir", str(later), "--source-run", str(target))
    assert rejected.returncode != 0 and "attested original evidence changed" in rejected.stderr
    exported = run("advice-source", "--run-dir", str(target))
    assert exported.returncode == 2 and "attested original evidence changed" in exported.stderr


@pytest.mark.parametrize("advisory_continuation", ["historical-gap"], indirect=True)
@pytest.mark.parametrize(
    "fault",
    [
        "self",
        "wrong-phase",
        "missing-claim",
        "not-earlier",
        "wrong-candidate",
        "missing-span",
    ],
)
def test_historical_advice_attestation_refuses_unfaithful_evidence(advisory_continuation, fault):
    repository, first, second, target = advisory_continuation
    budget = advisory.budget_path(repository, "1.1")
    predecessor = first
    if fault == "self":
        predecessor = second
    elif fault == "wrong-phase":
        metadata = json.loads((first / "run.json").read_text())
        metadata["phase"] = "other"
        (first / "run.json").write_text(json.dumps(metadata))
    elif fault == "missing-claim":
        rows = [json.loads(line) for line in budget.read_text().splitlines()]
        rows[0]["run"] = str(repository / "not-the-original-run")
        budget.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    elif fault == "not-earlier":
        rows = [json.loads(line) for line in budget.read_text().splitlines()]
        rows[0].update(run=str(second), attempt=2)
        rows[1].update(run=str(first), attempt=1)
        budget.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    elif fault == "wrong-candidate":
        ledger = first / "role-dispatch.jsonl"
        rows = [json.loads(line) for line in ledger.read_text().splitlines()]
        rows[-1]["return_candidate_id"] = "f" * 64
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows))
    else:
        ledger = first / "role-dispatch.jsonl"
        rows = [json.loads(line) for line in ledger.read_text().splitlines()]
        rows[-1]["intelligence_span_id"] = "f" * 32
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows))
    rejected = run(
        "attest-advice-source",
        "--run-dir",
        str(target),
        "--source-run",
        str(second),
        "--predecessor-run",
        str(predecessor),
    )
    diagnostic = {
        "self": "distinct original predecessors",
        "wrong-phase": "same primary work item",
        "missing-claim": "unique earlier accepted launch",
        "not-earlier": "unique earlier accepted launch",
        "wrong-candidate": "unique earlier accepted launch",
        "missing-span": "changes the intelligence span recorded",
    }[fault]
    assert rejected.returncode == 2 and diagnostic in rejected.stderr, rejected.stderr
    assert not (target / "advice-source-attestations.jsonl").exists()
    assert json.loads((target / "advisory-reports.json").read_text()) == []


def test_registrar_refuses_gap_before_any_dispatch(repository, tmp_path):
    directory = tmp_path / "registration"
    initialize(repository, directory, mode="primary")
    ledger = directory / "role-attempts.jsonl"
    saved = ledger.read_bytes()
    output = directory / "registration.json"
    common = (
        "register-role-attempt",
        "--run-dir",
        str(directory),
        "--operation",
        "role.plan-review",
        "--role",
        "reviewer",
        "--harness",
        "claude",
        "--model",
        "opus",
        "--reason",
        "revision",
        "--output",
        str(output),
    )
    rejected = run(*common, "--attempt", "2")
    assert rejected.returncode != 0 and "not contiguous" in rejected.stderr
    assert ledger.read_bytes() == saved and not output.exists()
    assert not advisory.budget_path(repository, "1.1").exists()
    accepted = run(*common, "--attempt", "1")
    assert accepted.returncode == 0, accepted.stderr
    sequential = run(*common, "--attempt", "2")
    assert sequential.returncode != 0 and "relaunch that registration" in sequential.stderr, (
        "a later attempt was registered over one that never launched"
    )


@pytest.mark.parametrize("advisory_continuation", ["historical-two-roles"], indirect=True)
def test_historical_distinct_role_predecessors(advisory_continuation, tmp_path):
    repository, first, second, target = advisory_continuation
    code_first = tmp_path / "code-first"
    originals = {
        p: p.read_bytes()
        for folder in (first, code_first, second)
        for p in folder.rglob("*")
        if p.is_file()
    }
    budget = advisory.budget_path(repository, "1.1")
    saved = budget.read_bytes()
    common = (
        "attest-advice-source",
        "--run-dir",
        str(target),
        "--source-run",
        str(second),
    )
    incomplete = run(*common, "--predecessor-run", str(first))
    assert incomplete.returncode != 0 and "not contiguous for role.code-review" in incomplete.stderr
    duplicate = run(*common, "--predecessor-run", str(first), "--predecessor-run", str(first))
    assert duplicate.returncode != 0 and "distinct original predecessors" in duplicate.stderr
    assert not (target / "advice-source-attestations.jsonl").exists()
    complete = run(*common, "--predecessor-run", str(first), "--predecessor-run", str(code_first))
    assert complete.returncode == 0, complete.stderr
    receipt_before = (target / "advice-source-attestations.jsonl").read_bytes()
    conflicting = run(
        *common, "--predecessor-run", str(code_first), "--predecessor-run", str(first)
    )
    assert conflicting.returncode == 2 and "conflicting immutable" in conflicting.stderr
    assert (target / "advice-source-attestations.jsonl").read_bytes() == receipt_before
    carried = run("carry-advice", "--run-dir", str(target), "--source-run", str(second))
    assert carried.returncode == 0, carried.stderr
    assert [r["report_id"] for r in json.loads((target / "advisory-reports.json").read_text())] == [
        "plan-2",
        "code-2",
    ]
    decision = tmp_path / "two-role-decision.json"
    decision.write_text(
        json.dumps(
            {
                "delta_assessment": "Both original final reports retained.",
                "requirements_checked": "Historical code report is continuity only.",
                "dispositions": [],
            }
        )
    )
    accepted = run("accept-primary", "--run-dir", str(target), "--input", str(decision))
    assert accepted.returncode == 0, accepted.stderr
    assert budget.read_bytes() == saved
    assert all(p.read_bytes() == data for p, data in originals.items())


def test_a_refused_launch_is_relaunched_or_recorded_never_left_unaccounted(
    repository: Path, tmp_path: Path
) -> None:
    """Admission: a launcher refusal orphaned a registration and two projects could not accept.

    The real launcher refuses a venue option before anything starts. The registrar then
    refuses the next attempt number and names the relaunch; an attempt that can never be
    launched is recorded only while no dispatch, span or claim exists for it; and a run
    holding that record and a real later review validates.
    """
    executable = tmp_path / "claude"
    event = json.dumps({"type": "result", "result": json.dumps({"summary": "ok", "findings": []})})
    executable.write_text(
        "#!/bin/sh\n[ \"$1\" = --version ] && echo 'stub 1.0' && exit 0\n"
        f"printf '%s\\n' '{event}'\n"
    )
    executable.chmod(0o755)
    directory = tmp_path / "run"
    initialize(repository, directory, mode="primary")
    write_fixture_receipt(directory / "role-preflight.json", mode="primary", executable=executable)
    plan = tmp_path / "plan.md"
    plan.write_text("# Plan\n\nCheck constant VALUE = 1.\n")
    assert run("capture-plan", "--run-dir", str(directory), "--plan", str(plan)).returncode == 0

    def register(attempt: int) -> subprocess.CompletedProcess[str]:
        return run(
            "register-role-attempt", "--run-dir", str(directory),
            "--operation", "role.plan-review", "--attempt", str(attempt),
            "--role", "reviewer", "--harness", "claude", "--model", "opus",
            "--reason", "initial" if attempt == 1 else "reexecution",
            "--cause", "Launcher refused the first command before launch",
            "--output", str(directory / f"plan-registration-{attempt}.json"),
        )  # fmt: skip

    def watch(attempt: int, *venue: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                str(directory / "tools/kickoff-config"), "watch", "--role", "reviewer",
                "--venue", "claude", "--model", "opus", "--effort", "default", "--phase", "1.1",
                "--prompt-file", str(plan), *venue,
                "--first-event-timeout", "30", "--idle-timeout", "30", "--hard-timeout", "60",
                "--telemetry-role-registration",
                str(directory / f"plan-registration-{attempt}.json"),
            ],
            cwd=repository,
            env={
                **os.environ,
                "KICKOFF_CLI_CLAUDE": str(executable),
                "KICKOFF_CONFIG_FILE": str(directory / "fixture-config.yaml"),
            },
            capture_output=True, text=True, check=False,
        )  # fmt: skip

    def record(artifact: Path) -> subprocess.CompletedProcess[str]:
        return run(
            "record-unlaunched-attempt", "--run-dir", str(directory),
            "--registration", str(directory / "plan-registration-1.json"),
            "--refusal-artifact", str(artifact),
        )  # fmt: skip

    assert register(1).returncode == 0
    result = tmp_path / "report.json"
    refused = watch(1, "--result-file", str(result), "--required-output-file", str(result))
    refusal = directory / "plan-review-refusal-1.log"
    refusal.write_text(refused.stderr)
    dispatch_ledger = directory / "role-dispatch.jsonl"
    untouched = not dispatch_ledger.exists() or not dispatch_ledger.read_text().strip()
    next_number = register(2)
    outside = tmp_path / "refusal-copy.log"
    outside.write_text(refused.stderr)
    unretained = record(outside)
    recorded = record(refusal)
    repeated = record(refusal)
    second = register(2)
    reviewed = watch(2, "--result-file", str(result))
    validated = run("advice-source", "--run-dir", str(directory))
    budget = advisory.budget_path(repository, "1.1").read_text()
    assert (
        refused.returncode != 0
        and "extracts its artifact" in refused.stderr
        and untouched
        and next_number.returncode == 2
        and "relaunch that registration" in next_number.stderr
        and unretained.returncode == 2
        and recorded.returncode == 0
        and repeated.returncode == 2
        and second.returncode == 0
        and reviewed.returncode == 0
        and validated.returncode == 0
        and budget.count('"operation": "role.plan-review"') == 1
    ), "REFUSED LAUNCH LEFT UNACCOUNTED, MISRECORDED OR CHARGED: " + "".join(
        item.stderr
        for item in (
            refused,
            next_number,
            unretained,
            recorded,
            repeated,
            second,
            reviewed,
            validated,
        )
    )
    # Forge the same record for the attempt that really ran, with its true registration.
    ledger = directory / "role-unlaunched.jsonl"
    row = json.loads(ledger.read_text())
    launched = json.loads((directory / "plan-registration-2.json").read_text())
    row["attempt"] = 2
    row["registration_sha256"] = hashlib.sha256(
        json.dumps(launched, sort_keys=True).encode()
    ).hexdigest()
    ledger.write_text(ledger.read_text() + json.dumps(row) + "\n")
    forged = run("advice-source", "--run-dir", str(directory))
    assert forged.returncode == 2, (
        "A LAUNCHED ATTEMPT WAS ACCEPTED AS NEVER LAUNCHED: " + forged.stderr
    )


def test_owner_directed_review_is_attested_counted_and_never_passed_off_as_witnessed(
    repository: Path, tmp_path: Path
) -> None:
    """A review the owner had launched outside the watcher, with a reviewer the run did
    not freeze, is accepted as what it is: attested, counted against the ordinary pass,
    and refused until the launch facts are retained."""
    run_dir = tmp_path / "directed"
    initialize(repository, run_dir, mode="primary")
    metadata = json.loads((run_dir / "run.json").read_text())
    registration = run_dir / "code-review-1.json"

    def register(model: str, effort: str, harness: str = "codex"):
        return run(
            "register-role-attempt",
            "--run-dir",
            str(run_dir),
            "--operation",
            "role.code-review",
            "--attempt",
            "1",
            "--role",
            "critic",
            "--harness",
            harness,
            "--model",
            model,
            "--effort",
            effort,
            "--reason",
            "initial",
            "--output",
            str(registration),
        )

    refused = register("sol", "high")
    assert refused.returncode != 0
    assert "record-owner-directed-review" in refused.stderr
    assert not registration.exists()

    evidence = tmp_path / "owner-evidence.json"

    def direct() -> subprocess.CompletedProcess[str]:
        return run(
            "record-owner-directed-review",
            "--run-dir",
            str(run_dir),
            "--operation",
            "role.code-review",
            "--harness",
            "codex",
            "--model",
            "sol",
            "--effort",
            "high",
            "--launcher",
            "a session-messaging worker launcher",
            "--scope",
            "the code review of this phase only",
            "--owner-evidence",
            str(evidence),
        )

    evidence.write_text(json.dumps({"source": "coordinator relay", "statement": "use Sol"}))
    unattributed = direct()
    assert unattributed.returncode != 0 and "attributable owner evidence" in unattributed.stderr
    assert not (run_dir / "owner-directed-reviews.jsonl").exists()
    evidence.write_text(
        json.dumps(
            {
                "source": "coordinator relay of the owner",
                "reference": "relay message 7",
                "statement": "Run the code review with Sol High through the worker launcher.",
            }
        )
    )
    assert direct().returncode == 0
    pending = direct()
    assert pending.returncode != 0 and "not yet used" in pending.stderr

    frozen = register("opus", "medium", harness="claude")
    assert frozen.returncode != 0 and "owner-directed review" in frozen.stderr
    registered = register("sol", "high")
    assert registered.returncode == 0, registered.stderr
    assert "span recipe" in registered.stdout

    claimed = run("start-advice", "--run-dir", str(run_dir), "--registration", str(registration))
    assert claimed.returncode == 0, claimed.stderr
    again = run("start-advice", "--run-dir", str(run_dir), "--registration", str(registration))
    assert again.returncode != 0 and "already launched" in again.stderr
    claims = advisory.launches(repository, metadata["phase"])
    assert [(c["operation"], c["pass"]) for c in claims] == [("role.code-review", 1)]

    candidate = run("current-candidate", "--run-dir", str(run_dir), "--reason", "dispatch")
    assert candidate.returncode == 0, candidate.stderr
    routing = {"role": "critic", "harness": "codex", "model": "sol", "effort": "high"}
    intelligence = start_span(
        engine_root=repository,
        trace_id=metadata["telemetry_trace_id"],
        parent_span_id=metadata["telemetry_root_span_id"],
        category="intelligence",
        operation="role.code-review",
        attempt=1,
        **routing,
    )
    opened = open_role_dispatch(
        run_dir,
        registration,
        intelligence.span_id,
        dispatch_candidate=candidate.stdout.strip(),
    )
    assert opened.returncode == 0, opened.stderr
    wait = start_span(
        engine_root=repository,
        trace_id=metadata["telemetry_trace_id"],
        parent_span_id=intelligence.span_id,
        category="wait",
        operation="role.code-review",
        attempt=1,
        **routing,
    )
    for span_id in (wait.span_id, intelligence.span_id):
        finish_span(
            engine_root=repository,
            trace_id=metadata["telemetry_trace_id"],
            span_id=span_id,
            outcome="success",
            exit_code=0,
        )
    dispatched = run(
        "record-role-dispatch",
        "--run-dir",
        str(run_dir),
        "--registration",
        str(registration),
        "--state",
        "accepted",
        "--idle-telemetry",
        "unavailable",
        "--intelligence-span-id",
        intelligence.span_id,
        "--wait-span-id",
        wait.span_id,
    )
    assert dispatched.returncode == 0, dispatched.stderr

    report = tmp_path / "report.json"
    report.write_text(json.dumps({"summary": "Bounded review", "findings": []}))

    def ingest() -> subprocess.CompletedProcess[str]:
        return run(
            "ingest-findings",
            "--run-dir",
            str(run_dir),
            "--kind",
            "code",
            "--input",
            str(report),
            "--candidate",
            candidate.stdout.strip(),
            "--review-span-id",
            intelligence.span_id,
        )

    unattested = ingest()
    assert unattested.returncode != 0 and "attest-directed-launch" in unattested.stderr, (
        "UNATTESTED DIRECTED REVIEW ACCEPTED"
    )
    unproved = run("advice-source", "--run-dir", str(run_dir))
    assert unproved.returncode != 0 and "attest-directed-launch" in unproved.stderr
    assert json.loads((run_dir / "advisory-reports.json").read_text()) == []

    launch = tmp_path / "launch-response.json"
    launch.write_text(json.dumps({"model": "provider-sol", "sandbox": "readOnly"}))
    prompt = tmp_path / "prompt.md"
    prompt.write_text("Review the candidate.\n")

    def attest() -> subprocess.CompletedProcess[str]:
        return run(
            "attest-directed-launch",
            "--run-dir",
            str(run_dir),
            "--registration",
            str(registration),
            "--launch-evidence",
            str(launch),
            "--prompt",
            str(prompt),
            "--observed-model",
            "provider-sol",
            "--observed-effort",
            "unknown",
            "--posture",
            "read-only",
        )

    attested = attest()
    assert attested.returncode == 0, attested.stderr
    assert "not tool-witnessed" in attested.stdout
    assert "'provider-sol'" in attested.stderr and "'sol'" in attested.stderr
    assert attest().returncode != 0
    assert ingest().returncode == 0
    proved = run("advice-source", "--run-dir", str(run_dir))
    assert proved.returncode == 0, proved.stderr
    reports = json.loads((run_dir / "advisory-reports.json").read_text())
    assert [r["report_id"] for r in reports] == ["code-1"]

    status = run("status", "--run-dir", str(run_dir))
    assert status.returncode == 0, status.stderr
    (directed,) = json.loads(status.stdout)["owner_directed_reviews"]
    assert directed["launch_witness"].startswith("attested by the primary")
    assert directed["registered"] == {
        "harness": "codex",
        "model": "sol",
        "effort": "high",
    }
    assert directed["attested_launch"]["observed_effort"] == "unknown"
    assert directed["attested_launch"]["posture"] == "read-only"
    assert directed["owner_evidence"]["reference"] == "relay message 7"

    digest = directed["attested_launch"]["launch_evidence_sha256"]
    retained = run_dir / "retained-artifacts" / digest
    assert retained.read_bytes() == launch.read_bytes()
    retained.chmod(0o644)
    retained.write_text("{}")
    altered = run("status", "--run-dir", str(run_dir))
    assert altered.returncode != 0 and "missing or altered" in altered.stderr


def test_delegated_directed_roles_bind_frozen_routing_workers_and_results(
    repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Synthetic production-command lifecycle; no host or provider qualification claim.

    Admission: the review-only path refused all delegated roles, while a blanket
    relaxation would admit unknown posture, changed pins and another worker's result.
    One finite four-role lifecycle shares fixture cost; bounded negative controls
    challenge the actual append boundary and retained-byte audit. Existing primary
    behavior has its own unchanged proof. No models, network or test-only API.
    """
    original = write_fixture_receipt
    pins = {
        "planner": {"model": "astra", "effort": "high"},
        "reviewer": {"model": "sol", "effort": "high"},
        "coder": {"model": "sol", "effort": "high"},
        "critic": {"model": "sol", "effort": "medium"},
    }
    deployed = {
        "planner": "gpt-6-astra",
        "reviewer": "gpt-6.1-sol",
        "coder": "gpt-6.1-sol",
        "critic": "gpt-6.1-sol",
    }

    def receipt(path: Path, *, mode="delegated", executable=None):
        original(path, mode=mode, executable=executable)
        config = path.parent / "fixture-config.yaml"
        document = yaml.safe_load(config.read_text())
        document["role_models"] = {"default": pins}
        config.write_text(yaml.safe_dump(document))
        value = json.loads(path.read_text())
        value["config_sha256"] = hashlib.sha256(config.read_bytes()).hexdigest()
        value["workflow"] = workflow.resolve(document, "codex")
        value["targets"] = [
            {
                "cli": "codex",
                "model": deployed[role],
                "effort": pins[role]["effort"],
                "write_enabled": role == "coder",
                "roles": [role],
                "probe_sha256": "a" * 64,
                "executable": "/synthetic/codex",
                "version": "synthetic fixture",
            }
            for role in ("planner", "reviewer", "coder", "critic")
        ]
        path.write_text(json.dumps(value))

    monkeypatch.setattr(sys.modules[__name__], "write_fixture_receipt", receipt)
    for coder_posture in ("workspace-write", "danger-full-access"):
        run_dir = tmp_path / coder_posture / "directed"
        run_dir.parent.mkdir()
        initialize(repository, run_dir, mode="delegated", follow_up_route="initial")
        metadata = json.loads((run_dir / "run.json").read_text())
        direction = tmp_path / "owner.json"
        direction.write_text(
            json.dumps(
                {
                    "source": "synthetic owner fixture",
                    "reference": "test",
                    "statement": "Use the supported host for every configured role.",
                }
            )
        )
        operations = (
            ("role.plan", "role.plan-review", "role.implement", "role.code-review")
            if coder_posture == "workspace-write"
            else ("role.implement",)
        )
        for operation in operations:
            role = {
                "role.plan": "planner",
                "role.plan-review": "reviewer",
                "role.implement": "coder",
                "role.code-review": "critic",
            }[operation]
            directed = [
                "record-owner-directed-review",
                "--run-dir",
                str(run_dir),
                "--operation",
                operation,
                "--harness",
                "codex",
                "--model",
                pins[role]["model"],
                "--effort",
                pins[role]["effort"],
                "--launcher",
                "supported independent host",
                "--scope",
                metadata["phase"],
                "--owner-evidence",
                str(direction),
            ]
            if role == "coder" and coder_posture == "danger-full-access":
                directed.extend(["--coder-posture", coder_posture])
            wrong = directed.copy()
            wrong[wrong.index("--model") + 1] = "sol" if role == "planner" else "astra"
            refused = run(*wrong)
            assert refused.returncode != 0 and "frozen delegated target" in refused.stderr, (
                "FROZEN DELEGATED TARGET ACCEPTED"
            )
            accepted = run(*directed)
            assert accepted.returncode == 0, "DELEGATED DIRECTION REFUSED: " + accepted.stderr
            registration = run_dir / f"{role}-1.json"
            args = [
                "register-role-attempt",
                "--run-dir",
                str(run_dir),
                "--operation",
                operation,
                "--attempt",
                "1",
                "--role",
                role,
                "--harness",
                "codex",
                "--model",
                pins[role]["model"],
                "--effort",
                pins[role]["effort"],
                "--reason",
                "initial",
                "--output",
                str(registration),
            ]
            registered = run(*args)
            assert (
                registered.returncode == 0
                and Path(str(registration) + ".span-recipe.json").is_file()
            )
            routing = {"role": role, "harness": "codex", **pins[role]}
            candidate = run("current-candidate", "--run-dir", str(run_dir)).stdout.strip()
            intelligence = start_span(
                engine_root=repository,
                trace_id=metadata["telemetry_trace_id"],
                parent_span_id=metadata["telemetry_root_span_id"],
                category="intelligence",
                operation=operation,
                attempt=1,
                **routing,
            )
            opened = open_role_dispatch(
                run_dir, registration, intelligence.span_id, dispatch_candidate=candidate
            )
            assert opened.returncode == 0, opened.stderr
            wait = start_span(
                engine_root=repository,
                trace_id=metadata["telemetry_trace_id"],
                parent_span_id=intelligence.span_id,
                category="wait",
                operation=operation,
                attempt=1,
                **routing,
            )
            for span in (wait, intelligence):
                finish_span(
                    engine_root=repository,
                    trace_id=metadata["telemetry_trace_id"],
                    span_id=span.span_id,
                    outcome="success",
                    exit_code=0,
                )
            dispatched = run(
                "record-role-dispatch",
                "--run-dir",
                str(run_dir),
                "--registration",
                str(registration),
                "--state",
                "accepted",
                "--idle-telemetry",
                "unavailable",
                "--intelligence-span-id",
                intelligence.span_id,
                "--wait-span-id",
                wait.span_id,
            )
            assert dispatched.returncode == 0, dispatched.stderr
            prompt = tmp_path / f"{role}-prompt.md"
            prompt.write_text(f"Synthetic {role}; canonical role only; no further delegation.\n")
            launch = tmp_path / f"{role}-host-response.json"
            worker = {
                "harness": "codex",
                "machine_id": "synthetic-machine",
                "session_id": role,
            }
            coordinator = {**worker, "session_id": "coordinator"}
            worker_id = json.dumps(worker, sort_keys=True)
            coordinator_id = json.dumps(coordinator, sort_keys=True)
            launch.write_text(
                json.dumps(
                    {
                        "address": worker,
                        "mismatches": [],
                        "effective": {
                            "model": deployed[role],
                            "effort": pins[role]["effort"],
                            "sandbox": (
                                "dangerFullAccess"
                                if coder_posture == "danger-full-access"
                                else "workspaceWrite"
                            )
                            if role == "coder"
                            else "readOnly",
                        },
                    }
                )
            )
            result = tmp_path / f"{role}-result.md"
            if role == "coder":
                metadata_report = {
                    "risk_tags": [],
                    "selected_tests": ["./bin/test"],
                    "selection_reason": "synthetic scoped verification",
                    "intentionally_unchanged": [],
                    "rebase_reasons": [],
                    "failure_analysis": "",
                    "falsifiers": [],
                    "gate_status": {"focused": "not-run", "reason": "synthetic fixture"},
                }
                result.write_text(
                    "### Change Evidence\n```json\n" + json.dumps(metadata_report) + "\n```\n"
                )
            elif role in {"reviewer", "critic"}:
                result.write_text(
                    '## Finding Evidence\n```json\n{"findings": []}\n```\n## Verdict: APPROVED\n'
                )
            else:
                result.write_text(f"Synthetic {role} terminal result.\n")
            result_evidence = tmp_path / f"{role}-returned-message.json"
            result_evidence.write_text(json.dumps({"sender": worker, "body": result.read_text()}))
            posture = coder_posture if role == "coder" else "read-only"
            attest = [
                "attest-directed-launch",
                "--run-dir",
                str(run_dir),
                "--registration",
                str(registration),
                "--launch-evidence",
                str(launch),
                "--prompt",
                str(prompt),
                "--observed-model",
                deployed[role],
                "--observed-effort",
                pins[role]["effort"],
                "--posture",
                posture,
                "--worker-id",
                worker_id,
                "--result-worker-id",
                worker_id,
                "--coordinator-id",
                coordinator_id,
                "--result",
                str(result),
                "--result-evidence",
                str(result_evidence),
            ]
            ledger = run_dir / "directed-review-launches.jsonl"
            before = ledger.read_bytes() if ledger.exists() else b""
            for flag, value in (
                ("--posture", "unknown"),
                ("--posture", "read-only" if role == "coder" else "workspace-write"),
                ("--observed-model", "another-model"),
                ("--observed-effort", "unknown"),
                ("--result-worker-id", "other-worker"),
                ("--worker-id", coordinator_id),
            ):
                broken = attest.copy()
                broken[broken.index(flag) + 1] = value
                denied = run(*broken)
                assert denied.returncode != 0, "UNQUALIFIED DELEGATED LAUNCH ACCEPTED: " + flag
                assert (ledger.read_bytes() if ledger.exists() else b"") == before
            if before:
                reused = attest.copy()
                for flag in ("--worker-id", "--result-worker-id"):
                    reused[reused.index(flag) + 1] = json.dumps(
                        {**worker, "session_id": "planner"}, sort_keys=True
                    )
                launch_before = launch.read_bytes()
                response_before = result_evidence.read_bytes()
                shared_worker = {**worker, "session_id": "planner"}
                shared_launch = json.loads(launch_before)
                shared_launch["address"] = shared_worker
                launch.write_text(json.dumps(shared_launch))
                shared_response = json.loads(response_before)
                shared_response["sender"] = shared_worker
                result_evidence.write_text(json.dumps(shared_response))
                denied = run(*reused)
                launch.write_bytes(launch_before)
                result_evidence.write_bytes(response_before)
                assert denied.returncode != 0 and "independent workers" in denied.stderr, (
                    "SHARED DELEGATED WORKER ACCEPTED"
                )
            original_launch = launch.read_bytes()
            opposite = (
                "workspaceWrite" if coder_posture == "danger-full-access" else "dangerFullAccess"
            )
            for unqualified_sandbox in (None, opposite):
                broken_launch = json.loads(original_launch)
                if unqualified_sandbox is None:
                    broken_launch["effective"].pop("sandbox")
                else:
                    broken_launch["effective"]["sandbox"] = unqualified_sandbox
                launch.write_text(json.dumps(broken_launch))
                unproved = run(*attest)
                assert unproved.returncode != 0 and "effective posture" in unproved.stderr, (
                    "UNPROVED EFFECTIVE POSTURE ACCEPTED"
                )
                launch.write_bytes(original_launch)
            original_response = result_evidence.read_bytes()
            response = json.loads(original_response)
            response["body"] = "Another result"
            result_evidence.write_text(json.dumps(response))
            substituted = run(*attest)
            assert substituted.returncode != 0 and "result bytes mismatch" in substituted.stderr, (
                "SUBSTITUTED RETURNED BYTES ACCEPTED"
            )
            result_evidence.write_bytes(original_response)
            attested = run(*attest)
            assert attested.returncode == 0, "DELEGATED ATTESTATION REFUSED: " + attested.stderr
            assert "not tool-witnessed" in attested.stdout
            other = tmp_path / "substituted-result.md"
            other.write_text("# Different returned bytes\n" + result.read_text())
            if role == "planner":
                consume = ["capture-plan", "--run-dir", str(run_dir), "--plan", str(other)]
            elif role == "coder":
                consume = [
                    "capture-change",
                    "--run-dir",
                    str(run_dir),
                    "--metadata-artifact",
                    str(other),
                ]
            else:
                consume = [
                    "ingest-findings",
                    "--run-dir",
                    str(run_dir),
                    "--kind",
                    "plan" if role == "reviewer" else "code",
                    "--artifact",
                    str(other),
                    "--candidate",
                    candidate,
                    "--review-span-id",
                    intelligence.span_id,
                ]
            substituted = run(*consume)
            assert (
                substituted.returncode != 0
                and "consumer result does not match" in substituted.stderr
            ), "SUBSTITUTED CONSUMER BYTES ACCEPTED"
            consume[consume.index(str(other))] = str(result)
            captured = run(*consume)
            assert captured.returncode == 0, "RETURNED DELEGATED RESULT REFUSED: " + captured.stderr
        rows = [json.loads(line) for line in ledger.read_text().splitlines()]
        assert [row["operation"] for row in rows] == list(operations)
        assert len({row["delegated_binding"]["worker_id"] for row in rows}) == len(operations)
        audit = run("status", "--run-dir", str(run_dir))
        assert audit.returncode == 0, audit.stderr
        original_ledger = ledger.read_bytes()
        for field, wrong in (
            ("phase", "another-phase"),
            ("dispatch_candidate_id", "a" * 64),
        ):
            changed = json.loads(json.dumps(rows))
            changed[0]["delegated_binding"][field] = wrong
            ledger.write_text("".join(json.dumps(row) + "\n" for row in changed))
            denied = run("status", "--run-dir", str(run_dir))
            assert denied.returncode != 0 and "mismatch" in denied.stderr, (
                "MISMATCHED HISTORICAL BINDING ACCEPTED"
            )
            ledger.write_bytes(original_ledger)
        digest = rows[0]["delegated_binding"]["result_sha256"]
        retained = run_dir / "retained-artifacts" / digest
        retained.chmod(0o644)
        retained.write_text("mutated returned bytes")
        altered = run("status", "--run-dir", str(run_dir))
        assert altered.returncode != 0 and "result bytes missing or altered" in altered.stderr, (
            "MUTATED RETAINED RESULT ACCEPTED"
        )


def test_a_run_refuses_to_start_on_a_tree_that_fails_the_catalog_check(
    repository: Path, tmp_path: Path
) -> None:
    """Admission: a run captured its authority on a stale catalog and failed only at its gate.

    The fixture's catalog check is made to refuse; the oracle is the start command's status
    and message, the absence of any run directory content, and a start that succeeds once
    the same check passes.
    """
    checker = repository / "bin" / "check-catalogs"
    passing = checker.read_text()
    checker.write_text("#!/bin/sh\necho 'CATALOG DRIFT: briefs/unlisted.md' >&2\nexit 3\n")
    refused_dir = tmp_path / "refused-run"
    try:
        initialize(repository, refused_dir)
    except AssertionError as failure:
        refusal = str(failure)
    else:
        refusal = ""
    captured = refused_dir.exists() and any(refused_dir.iterdir())
    checker.write_text(passing)
    started = initialize(repository, tmp_path / "started-run")
    assert (
        "pre-capture catalog check failed" in refusal
        and "CATALOG DRIFT: briefs/unlisted.md" in refusal
        and not captured
        and started
    ), "RUN STARTED OR CAPTURED EVIDENCE ON A TREE THAT FAILS ITS CATALOG CHECK: " + refusal


def test_prune_removes_only_aged_accepted_runs_outside_keep_window(tmp_path: Path) -> None:
    """Prune keeps active, failed, recent, and ancestor-referenced runs; removes aged accepted."""
    repo = tmp_path / "repo"
    runs_root = repo / ".kickoff" / "runs"
    runs_root.mkdir(parents=True)

    now = time.time()
    old_ts = now - (30 * 86400)
    recent_ts = now - (1 * 86400)

    def make_run(
        name: str,
        *,
        mtime: float,
        closure: dict | None = None,
    ) -> Path:
        run_dir = runs_root / name
        run_dir.mkdir()
        (run_dir / "run.json").write_text(json.dumps({"repository_root": str(repo)}))
        (run_dir / "artifact.bin").write_bytes(b"x" * 2048)
        if closure is not None:
            closure_file = run_dir / "closure.json"
            closure_file.write_text(json.dumps(closure))
            os.utime(closure_file, (mtime, mtime))
        os.utime(run_dir, (mtime, mtime))
        return run_dir

    active = make_run("active-open", mtime=old_ts, closure=None)
    failed = make_run("old-failed", mtime=old_ts, closure={"outcome": "failed"})
    ancestor = make_run("old-ancestor", mtime=old_ts, closure={"outcome": "accepted"})
    recent = make_run(
        "recent-accepted",
        mtime=recent_ts,
        closure={
            "outcome": "accepted",
            "ancestor_acceptance": {
                "parent": {"path": ".kickoff/runs/old-ancestor/closure.json", "sha256": "0" * 64}
            },
        },
    )
    prunable = make_run("old-accepted", mtime=old_ts, closure={"outcome": "accepted"})

    dry = subprocess.run(
        [
            sys.executable,
            str(ROOT / "bin" / "kickoff-evidence"),
            "prune",
            "--runs-root",
            str(runs_root),
            "--keep-recent",
            "1",
            "--max-age-days",
            "7",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert dry.returncode == 0, dry.stderr
    dry_report = json.loads(dry.stdout)
    assert dry_report["apply"] is False
    assert dry_report["pruned"] == ["old-accepted"]
    assert prunable.is_dir(), "DRY RUN DELETED A RUN DIRECTORY"

    applied = subprocess.run(
        [
            sys.executable,
            str(ROOT / "bin" / "kickoff-evidence"),
            "prune",
            "--runs-root",
            str(runs_root),
            "--keep-recent",
            "1",
            "--max-age-days",
            "7",
            "--apply",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert applied.returncode == 0, applied.stderr
    applied_report = json.loads(applied.stdout)
    assert applied_report["apply"] is True
    assert applied_report["pruned"] == ["old-accepted"]
    assert applied_report["bytes_reclaimed"] >= 2048
    assert not prunable.exists(), "AGED ACCEPTED RUN WAS NOT PRUNED"
    for protected in (active, failed, ancestor, recent):
        assert protected.is_dir(), f"PROTECTED RUN WAS REMOVED: {protected.name}"


def test_external_neon_advice_binds_native_exchange(repository: Path, tmp_path: Path) -> None:
    """A valid probe never authorizes a different worker's report or a substituted result."""
    from datetime import UTC, datetime

    from test_kickoff_config import run_manager, seeded_config

    config = tmp_path / "fixture-config.yaml"
    doc = yaml.safe_load(seeded_config(tmp_path).read_text())
    doc["workflow"].update(mode="primary", allowed_harnesses=["codex", "agy"])
    for role in ("reviewer", "critic"):
        doc["workflow"]["adviser_models"]["codex"][role] = ["neon"]
        doc["role_models"]["codex"][role] = {"model": "sol", "effort": "high"}
    config.write_text(yaml.safe_dump(doc))
    coordinator = {"harness": "codex", "machine_id": "fixture", "session_id": "coordinator"}

    def exchange(session, root, prompt, body):
        worker = {**coordinator, "harness": "agy", "session_id": session}
        stamp = datetime.now(UTC).isoformat()
        requested = {"model": "gemini-4-neon", "effort": "high", "execution_mode": "auto"}
        creation = {
            "scope": "original-creation-before-input",
            "source": "native-ACP-config-options",
            "observed_at": stamp,
            "required_execution_mode": "auto",
            "execution_mode": "auto",
        }
        sent = {
            "sender": coordinator,
            "to": worker,
            "sent_at": stamp,
            "body": prompt,
            "nonce": "one",
            "nexus_id": "fixture",
        }
        digest = hashlib.sha256(
            json.dumps(sent, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        return {
            "launch": {
                "address": worker,
                "state": "created",
                "route": {"cwd": str(root)},
                "launch": {
                    "effective_source": "agy-native-readback",
                    "requested": requested,
                    "mismatches": [],
                    "effective": {**requested, "creation": creation},
                },
            },
            "assignment": {"envelope": sent, "message_id": digest},
            "response": {
                "envelope": {
                    **sent,
                    "sender": worker,
                    "to": coordinator,
                    "nonce": "two",
                    "reply_to": digest,
                    "body": body,
                }
            },
        }

    direct = run_manager(config, "preflight")
    assert direct.returncode and "prepare-external-preflight" in direct.stderr
    directory = tmp_path / "probe"
    receipt = tmp_path / "receipt.json"
    prep = run_manager(
        config,
        "prepare-external-preflight",
        "--directory",
        str(directory),
        "--coordinator",
        json.dumps(coordinator),
        "--scope",
        "fixture",
        "--launcher",
        "test",
    )
    assert prep.returncode == 0, prep.stderr
    request = json.loads((directory / "request.json").read_text())
    assert request["targets"] == [
        {
            "cli": "agy",
            "model": "gemini-4-neon",
            "effort": "high",
            "roles": ["critic", "reviewer"],
            "write_enabled": False,
        }
    ]
    answer = json.dumps(
        {
            "answer": "KICKOFF_PREFLIGHT_OK " + Path(request["probe_path"]).read_text(),
            "toolchain": None,
        }
    )
    probe = exchange("probe", ROOT, (directory / "prompt-0.txt").read_text(), answer)
    evidence = tmp_path / "observations.json"

    def collect():
        evidence.write_text(json.dumps([probe]))
        return run_manager(
            config,
            "collect-external-preflight",
            "--directory",
            str(directory),
            "--observations",
            str(evidence),
            "--receipt",
            str(receipt),
        )

    actual = probe["launch"]["launch"]["effective"]
    actual["effort"] = "medium"
    rejected = collect()
    assert rejected.returncode and "Antigravity" in rejected.stderr and not receipt.exists(), (
        "WRONG NEON EFFORT ACCEPTED"
    )
    actual["effort"] = "high"
    accepted = collect()
    assert accepted.returncode == 0, accepted.stderr
    run_dir = tmp_path / "run"
    initialize(repository, run_dir, mode="primary", preflight_receipt=receipt)
    metadata = json.loads((run_dir / "run.json").read_text())
    registration = run_dir / "critic.json"
    registered = run(
        "register-role-attempt",
        "--run-dir",
        str(run_dir),
        "--operation",
        "role.code-review",
        "--attempt",
        "1",
        "--role",
        "critic",
        "--harness",
        "agy",
        "--model",
        "neon",
        "--effort",
        "high",
        "--reason",
        "initial",
        "--output",
        str(registration),
    )
    assert registered.returncode == 0 and "span recipe" in registered.stdout, registered.stderr
    claimed = run("start-advice", "--run-dir", str(run_dir), "--registration", str(registration))
    assert claimed.returncode == 0, claimed.stderr
    again = run("start-advice", "--run-dir", str(run_dir), "--registration", str(registration))
    assert again.returncode != 0 and "already launched" in again.stderr
    claims = advisory.launches(repository, metadata["phase"])
    assert [(c["operation"], c["pass"]) for c in claims] == [("role.code-review", 1)]

    candidate = run("current-candidate", "--run-dir", str(run_dir), "--reason", "dispatch")
    assert candidate.returncode == 0, candidate.stderr
    routing = {"role": "critic", "harness": "agy", "model": "neon", "effort": "high"}
    intelligence = start_span(
        engine_root=repository,
        trace_id=metadata["telemetry_trace_id"],
        parent_span_id=metadata["telemetry_root_span_id"],
        category="intelligence",
        operation="role.code-review",
        attempt=1,
        **routing,
    )
    opened = open_role_dispatch(
        run_dir,
        registration,
        intelligence.span_id,
        dispatch_candidate=candidate.stdout.strip(),
    )
    assert opened.returncode == 0, opened.stderr
    prompt = tmp_path / "prompt"
    prompt.write_text(
        "Read-only review. Do not write files, change settings or delegate. "
        f"role.code-review 1 {candidate.stdout.strip()}\nReview."
    )
    reply = json.dumps({"summary": "Bounded review", "findings": []})
    observation = exchange("critic", repository, prompt.read_text(), reply)
    wait = start_span(
        engine_root=repository,
        trace_id=metadata["telemetry_trace_id"],
        parent_span_id=intelligence.span_id,
        category="wait",
        operation="role.code-review",
        attempt=1,
        **routing,
    )
    for span_id in (wait.span_id, intelligence.span_id):
        finish_span(
            engine_root=repository,
            trace_id=metadata["telemetry_trace_id"],
            span_id=span_id,
            outcome="success",
            exit_code=0,
        )
    dispatched = run(
        "record-role-dispatch",
        "--run-dir",
        str(run_dir),
        "--registration",
        str(registration),
        "--state",
        "accepted",
        "--idle-telemetry",
        "unavailable",
        "--intelligence-span-id",
        intelligence.span_id,
        "--wait-span-id",
        wait.span_id,
    )
    assert dispatched.returncode == 0, dispatched.stderr

    report = tmp_path / "report.json"
    report.write_text(json.dumps({"summary": "Bounded review", "findings": []}))

    def ingest() -> subprocess.CompletedProcess[str]:
        return run(
            "ingest-findings",
            "--run-dir",
            str(run_dir),
            "--kind",
            "code",
            "--input",
            str(report),
            "--candidate",
            candidate.stdout.strip(),
            "--review-span-id",
            intelligence.span_id,
        )

    assert ingest().returncode != 0

    def attest():
        evidence.write_text(json.dumps(observation))
        return run(
            "attest-directed-launch",
            "--run-dir",
            str(run_dir),
            "--registration",
            str(registration),
            "--launch-evidence",
            str(evidence),
            "--prompt",
            str(prompt),
            "--observed-model",
            "gemini-4-neon",
            "--observed-effort",
            "high",
            "--posture",
            "auto-read-only-requested",
        )

    response = observation["response"]["envelope"]
    sender = response["sender"]
    response["sender"] = {**sender, "session_id": "another"}
    assert attest().returncode != 0, "OTHER WORKER ACCEPTED"
    response["sender"] = sender
    bound = attest()
    assert bound.returncode == 0, bound.stderr
    report.write_text(reply + "\n")
    altered = ingest()
    assert altered.returncode and "exact returned advice" in altered.stderr, (
        "SUBSTITUTE NEON ADVICE ACCEPTED"
    )
    report.write_text(reply)
    final = ingest()
    assert final.returncode == 0, final.stderr
