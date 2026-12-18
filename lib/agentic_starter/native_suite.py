"""A deliverable's own test suite, in its own language, as a supervised lane.

A project whose product is not Python declares that suite by supplying one executable,
``bin/test-native``, which runs the suite and forwards any arguments as a selection. The
test entry point then runs it here, after the parallel pytest run and never inside one
of its workers: such a runner usually schedules its own worker pool, and nesting two
pools multiplies workers. It gets what pytest gets from ``test_runner``: no elapsed
limit, process-group cleanup and the incomplete status with its reason.

Fixture repositories the suite creates never sign, exactly as the pytest fixtures do
(``tests/conftest.py``): the operator's signing setup is not under test.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import sys
import tempfile
from collections.abc import MutableMapping, Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

from agentic_starter import test_governance, test_runner, verification  # noqa: E402
from agentic_starter.execution_telemetry import TelemetryError, retain_evidence  # noqa: E402
from agentic_starter.input_io import destination  # noqa: E402
from agentic_starter.verification import RUNNER  # noqa: E402


def isolate_fixture_git_signing(environment: MutableMapping[str, str]) -> None:
    """Append commit and tag signing overrides after any the caller already supplied."""
    count = int(environment.get("GIT_CONFIG_COUNT", "0") or "0")
    supplied = {environment.get(f"GIT_CONFIG_KEY_{index}") for index in range(count)}
    for key in ("commit.gpgsign", "tag.gpgsign"):
        if key in supplied:
            continue
        environment[f"GIT_CONFIG_KEY_{count}"] = key
        environment[f"GIT_CONFIG_VALUE_{count}"] = "false"
        count += 1
    environment["GIT_CONFIG_COUNT"] = str(count)


def _candidate(root: Path) -> str:
    result = test_runner.run_command(
        [str(root / "bin/kickoff-tree-id"), "--root", str(root)], cwd=root, capture=True
    )
    if result.returncode or not re.fullmatch("[0-9a-f]{64}", result.stdout.strip()):
        raise verification.Incomplete("cannot identify verification candidate: " + result.stderr)
    return result.stdout.strip()


def _checked(
    root: Path, arguments: Sequence[str], claims: verification.Claims, candidate: str
) -> int:
    records = destination(root, ".kickoff/verification")
    ignored = test_runner.run_command(
        ["git", "check-ignore", "-q", "--", ".kickoff/verification/retained-artifacts"],
        cwd=root,
        capture=True,
    )
    if ignored.returncode:
        raise verification.Incomplete("verification evidence requires ignored storage")
    records.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=records) as scratch:
        report = Path(scratch) / secrets.token_hex(16)
        result = test_runner.run_command(
            [str(root / RUNNER), *arguments],
            cwd=root,
            capture=True,
            environment={**os.environ, "STARTER_VERIFICATION_REPORT": str(report)},
        )
        for output, stream in ((result.stdout, sys.stdout), (result.stderr, sys.stderr)):
            for line in output.splitlines():
                print("native |", line, file=stream)
        if result.returncode >= test_runner.INCOMPLETE:
            print(
                f"TEST INCOMPLETE: verification runner exited {result.returncode}", file=sys.stderr
            )
            return result.returncode
        rows = verification.check_results(root, claims, report, result.returncode)
    if candidate != _candidate(root):
        raise verification.Incomplete("verification candidate changed during the run")
    receipt = {
        "candidate": candidate,
        "claims": claims,
        "results": rows,
        "exit": result.returncode,
    }
    digest = retain_evidence(records, json.dumps(receipt, sort_keys=True).encode())
    print(f"VERIFICATION RECEIPT {digest}")
    for row in rows:
        print(f"VERIFICATION {row['outcome']} {row['id']}: {row['detail']!r}")
    return result.returncode


def main(arguments: Sequence[str], root: Path = ROOT) -> int:
    runner = root / RUNNER
    try:
        path = root / "tests/proof-estate.yaml"
        manifest = test_governance.load_yaml(path) if path.exists() else {}
        claims = verification.resolve(root, manifest)
        if not runner.is_file() or not os.access(runner, os.X_OK):
            if not arguments and not test_governance.native_required(manifest):
                return 0
            print(f"TEST ERROR {RUNNER} is absent or not executable", file=sys.stderr)
            return 2
        isolate_fixture_git_signing(os.environ)
        if claims:
            candidate = _candidate(root)
            verification.probe(root, claims)
            selector = " ".join(["native", *arguments])
            selected = {
                name: item
                for name, item in claims.items()
                if not arguments or item["statement"]["selector"] == selector
            }
            if selected:
                return _checked(root, arguments, selected, candidate)
            if not any(
                family["kind"] == "command" and selector in family["selectors"]
                for family in manifest["families"]
            ):
                raise ValueError(f"undeclared native selection: {selector}")
        result = test_runner.run_command([str(runner), *arguments], cwd=root)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        TelemetryError,
        test_governance.GovernanceError,
    ) as exc:
        print(f"TEST INCOMPLETE: native suite supervisor could not run: {exc}", file=sys.stderr)
        return test_runner.INCOMPLETE
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
