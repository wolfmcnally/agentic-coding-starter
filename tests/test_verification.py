"""Public command and evidence boundaries in disposable recipients."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from test_test_governance import EVIDENCE, REPO_ROOT, SAMPLE, _write_estate, governance

verification = governance.verification


def invoke(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=root,
        text=True,
        capture_output=True,
        env={**os.environ, "PYTEST_XDIST_WORKER": "fixture"},
    )


@pytest.fixture
def recipient(tmp_path: Path) -> Path:
    return make_recipient(tmp_path)


def make_recipient(tmp_path: Path) -> Path:
    """Build the same disposable checkout for the manual and the executable examples."""
    root = _write_estate(tmp_path / "recipient", pruned=True)
    for name in (
        "setup",
        "test",
        "test-governance",
        "kickoff-tree-id",
        "check-receipt",
        "_python-toolchain",
    ):
        shutil.copy2(REPO_ROOT / "bin" / name, root / "bin" / name)
    shutil.copytree(
        REPO_ROOT / "lib/agentic_starter",
        root / "lib/agentic_starter",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    for name in (".python-version", "pyproject.toml", "uv.lock", "README.md"):
        shutil.copy2(REPO_ROOT / "project" / name, root / "project" / name)
    shutil.copytree(REPO_ROOT / "project/example", root / "project/example")
    (root / ".gitignore").write_text(".kickoff/\n__pycache__/\n.pytest_cache/\n.venv/\n")
    (root / "candidate-partition.yaml").write_text(
        "schema: agentic.candidate-partition.v1\nactive:\n"
        + "".join(f'  - "/{name}/**"\n' for name in ("tests", "project", "reports", "bin", "lib"))
        + '  - "/candidate-partition.yaml"\n  - "/.gitignore"\n  - "/.githooks/**"\nbookkeeping:\n'
    )
    subprocess.run(["git", "init", "-q", "-b", "master"], cwd=root, check=True)
    return root


def test_full_run_requires_declared_native_runner(recipient: Path) -> None:
    """A missing executable used to turn a mandatory native lane into a pytest-only pass."""
    path = recipient / "tests/proof-estate.yaml"
    manifest = json.loads(path.read_text())
    manifest["families"].append(
        {
            **manifest["families"][0],
            "kind": "command",
            "id": "orders",
            "selectors": ["native orders"],
        }
    )
    path.write_text(json.dumps(manifest))
    result = invoke(recipient, "./bin/test")
    assert result.returncode != 0 and "bin/test-native" in result.stderr, (
        "MISSING NATIVE LANE WENT UNDETECTED\n" + result.stdout + result.stderr
    )


PROOF = "command:native verify codec"
PROFILE = "python.finite"
MANIFEST = "tests/proof-estate.yaml"
LEDGER = "reports/reset.jsonl"
BASE = "tests/qualification.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(root: Path, name: str, value: object) -> None:
    (root / name).write_text(json.dumps(value))


def adopt(root: Path) -> dict:
    example = REPO_ROOT / "tests/fixtures/verification"
    for source in ("codec.py", "check_codec.py"):
        shutil.copy2(example / source, root / "project" / source)
    runner = root / "bin/test-native"
    runner.write_text('#!/bin/sh\nexec ./bin/python project/check_codec.py "$@"\n')
    runner.chmod(0o755)
    write(root, "project/options.lock", [])
    write(root, "project/domain.json", {"first": 0, "last": 15})
    pin = {
        "platform": f"{sys.platform}-{platform.machine()}",
        "method": "exhaustive",
        "tools": {
            "runtime": {"version": platform.python_version(), "sha256": sha(Path(sys.executable))},
            "checker": {"version": "1", "sha256": sha(root / "project/check_codec.py")},
            "adapter": {"version": "1", "sha256": sha(runner)},
        },
        "options": [],
    }
    decision = {"authority": "example-family", "revision": "1"}
    snapshot = {
        **decision,
        "schema": "agentic.verification.v1",
        "profiles": {PROFILE: {"codec-1": pin}},
        "exceptions": {},
    }
    write(root, BASE, snapshot)
    manifest = governance.load_yaml(root / MANIFEST)
    manifest["verification"] = {
        "member": "first",
        "baseline": {**decision, "snapshot": BASE, "sha256": sha(root / BASE)},
    }
    claim = {
        "id": "word.inverse",
        "selector": "native verify codec",
        "method": "exhaustive",
        "subject": "implementation",
        "obligation": "decode_encode",
        "specification": ["project/domain.json"],
        "domain": "Unsigned four-bit words",
        "guarantee": "Decoding the encoding returns the original integer.",
        "correspondence": "The checker imports the actual source file.",
        "bounds": ["All integers from 0 through 15 inclusive"],
        "assumptions": ["Pinned Python semantics"],
        "exclusions": ["Exact spelling", "Malformed text", "Installed artifact"],
        "escapes": [],
    }
    manifest["families"].append(
        {
            "id": "word",
            "kind": "command",
            "selectors": [claim["selector"]],
            "source_paths": ["project/codec.py"],
            "covers": [],
            "contract": claim["guarantee"],
            "risk_class": "core-success",
            "oracle": "Compare the decoded value to each input.",
            "admission": "One execution exhausts all sixteen words.",
            "nearest_overlap": "The exact spelling vector also detects paired permutations.",
            "tier": "vital",
            "flake_rate": 0.0,
            "replacement_lineage": [],
            "verification": {
                "profile": PROFILE,
                "combination": "codec-1",
                "lock": {
                    "path": "project/options.lock",
                    "sha256": sha(root / "project/options.lock"),
                },
                "claims": [claim],
            },
        }
    )
    write(root, MANIFEST, manifest)
    sample = root / "tests/test_sample.py"
    sample.write_text(
        sample.read_text()
        .replace(
            "def test_kept():\n    pass",
            'def test_kept():\n    from project import codec\n    assert codec.encode(1) == "01"',
        )
        .replace(
            "def test_cases(case):\n    pass",
            "def test_cases(case):\n    from project import codec\n"
            "    assert codec.decode(codec.encode(case)) == case",
        )
        .replace(
            "def test_admitted():\n    pass",
            "def test_admitted():\n    from project import codec\n"
            "    assert all(codec.decode(codec.encode(word)) == word for word in range(3))",
        )
    )
    return manifest


def admission(action: str = "admit") -> dict:
    return {
        **EVIDENCE,
        "action": action,
        "proof_id": PROOF,
        "contract": "The inverse holds for every value in the declared finite word domain.",
        "oracle": "Decode the actual encoding and compare against the input.",
        "red_witness": "A lost low digit rejects the first word with that digit.",
        "nearest_overlap": "An exact vector guards spelling independently.",
        "replacement_evidence": "The checker imports both operations and exhausts the domain.",
        "rationale": "A single bounded run covers every valid word.",
        "defect": "Drop the low digit during decoding.",
        "expect": "inverse failed at 1",
        "plant": {
            "path": "project/codec.py",
            "replace": " + ALPHABET.index(text[1])",
            "with": "",
        },
    }


def recorded(root: Path, request: dict) -> None:
    supplied = root / ".kickoff/admit.json"
    supplied.parent.mkdir(exist_ok=True)
    write(root, ".kickoff/admit.json", request)
    governance.admit(root, supplied)


def test_native_verification_through_ordinary_lanes(recipient: Path) -> None:
    """A real finite check is witnessed, selected and run beside an independent vector."""
    root = recipient
    adopt(root)
    recorded(root, {"proofs": [admission()]})
    focused = invoke(root, "./bin/test", "--vital")
    full = invoke(root, "./bin/test")
    reused = invoke(root, "./bin/test", "--reuse")
    source = root / "project/codec.py"
    source.write_text(source.read_text().replace('"0123"', '"0321"'))
    permuted = invoke(root, "./bin/test")
    assert (
        focused.returncode == full.returncode == reused.returncode == 0
        and "VERIFICATION exhausted word.inverse" in focused.stdout
        and "VERIFICATION exhausted word.inverse" in full.stdout
        and "5 passed" in full.stdout
        and "TEST GOVERNED NONE" in reused.stdout
        and permuted.returncode == 1
        and "VERIFICATION exhausted word.inverse" in permuted.stdout
        and "assert '03' == '01'" in permuted.stdout
    ), "VERIFICATION LANE LOST OBSERVATIONS: " + repr([focused, full, reused, permuted])


def decide(root: Path, *records: dict) -> None:
    request = ".kickoff/decide.json"
    write(root, request, {"families": [], "records": list(records)})
    governance.author_inputs(root, root / request, sha(root / MANIFEST), sha(root / LEDGER))


def consolidate(original: str, keeper: str, action: str = "retire", *supports: str) -> dict:
    return {
        **EVIDENCE,
        "action": action,
        "proof_id": original,
        "contract": "The named input survives encode followed by decode at the source boundary.",
        "oracle": "Compare the actual decoded integer to the original, including zero.",
        "nearest_overlap": "The separate spelling oracle protects another contract.",
        "replacement_evidence": "The keeper enumerates this case and identifies any failing value.",
        "rationale": "Same source, preconditions and order in both full and selected runs.",
        "disposition": "consolidate",
        "replacement": keeper,
        "supports": list(supports),
    }


def test_replay_finds_the_original_scenario_when_a_green_claim_shrinks(recipient: Path) -> None:
    """A small domain change can invalidate two retirements even when the command passes."""
    root = recipient
    adopt(root)
    recorded(root, {"proofs": [admission()]})
    sample = root / "tests/test_sample.py"
    original, middle = SAMPLE + "test_cases[1]", SAMPLE + "test_admitted"
    sample.write_text(sample.read_text().replace("[1, 2]", "[2]"))
    decide(root, consolidate(original, middle))
    sample.write_text(sample.read_text().split("def test_admitted")[0])
    reassess = consolidate(original, middle, "reassess")
    decide(root, consolidate(middle, PROOF), reassess)
    preserved = (root / LEDGER).read_bytes()
    write(root, "project/domain.json", {"first": 2, "last": 15})
    green = invoke(root, "./bin/test", "native", "verify", "codec")
    refusal = invoke(root, "./bin/test-governance", "validate")
    cycle = consolidate(middle, original, "reassess")
    broken = consolidate(middle, PROOF, "reassess", "pytest:missing")
    reasons = []
    for decision in (cycle, broken):
        try:
            decide(root, decision)
        except governance.GovernanceError as error:
            reasons.append(str(error))
    write(root, "project/domain.json", {"first": 0, "last": 15, "unit": "word"})
    recorded(
        root,
        {
            "proofs": [admission("modify")],
            "retirements": [consolidate(middle, PROOF, "reassess"), reassess],
        },
    )
    summary = governance.validate(root)
    assert (
        green.returncode == 0
        and refusal.returncode == 1
        and f"{original} -> {middle} -> {PROOF}" in refusal.stderr
        and f"{middle}: reassess" in refusal.stderr
        and len(reasons) == 2
        and "coverage cycle" in reasons[0]
        and "missing replacement or support" in reasons[1]
        and summary["coverage"][original] == [[original, middle, PROOF]]
        and (root / LEDGER).read_bytes().startswith(preserved)
    ), f"LOST EARLIER RETIREMENT: {green} {refusal} {reasons} {summary}"


def save_snapshot(root: Path, manifest: dict, snapshot: dict) -> None:
    write(root, BASE, snapshot)
    manifest["verification"]["baseline"]["sha256"] = sha(root / BASE)
    write(root, MANIFEST, manifest)


def test_native_success_needs_fresh_complete_evidence(recipient: Path) -> None:
    """A runner's zero exit or echoed diagnostic cannot vouch for an omitted obligation."""
    root = recipient
    manifest = adopt(root)
    snapshot = json.loads((root / BASE).read_text())
    checker = root / "project/check_codec.py"
    clean = checker.read_text()
    cases = {
        'payload["results"].clear()': "missing verification obligations: ['word.inverse']",
        'payload["run"] = "previous"': "stale verification report",
        'payload["results"].append(result)': "duplicate result: word.inverse",
        'result["outcome"] = "unknown"': "expected exhausted, observed unknown",
        'result["outcome"] = "skipped"': "expected exhausted, observed skipped",
        'result["escapes"] = ["admit"]': "trusted escapes differ",
        'payload["profiles"]["python.finite"]["options"] = ["new"]': "effective options mismatch",
    }
    missed = []
    for change, reason in cases.items():
        checker.write_text(
            clean.replace("report.write_text", f"{change}\n        report.write_text")
        )
        snapshot["profiles"][PROFILE]["codec-1"]["tools"]["checker"]["sha256"] = sha(checker)
        save_snapshot(root, manifest, snapshot)
        result = invoke(root, "./bin/test", "native", "verify", "codec")
        if (
            result.returncode == 0
            or reason not in result.stderr
            or "VERIFICATION RECEIPT" in result.stdout
        ):
            missed.append((reason, result))
    (root / "bin/test-native").chmod(0o644)
    full = invoke(root, "./bin/test")
    assert not missed and full.returncode != 0 and "bin/test-native" in full.stderr, (
        f"INCOMPLETE EVIDENCE ACCEPTED: {missed} {full}"
    )


def test_red_witness_uses_only_the_named_checker_failure(recipient: Path) -> None:
    """Challenge an unrelated failure with the expected text in ordinary output."""
    root = recipient
    manifest = adopt(root)
    snapshot = json.loads((root / BASE).read_text())
    checker = root / "project/check_codec.py"
    checker.write_text(
        checker.read_text().replace(
            "result = check()",
            'result = check()\n        if result["outcome"] == "counterexample":\n'
            '            print(result["detail"])\n            result["detail"] = "unrelated"',
        )
    )
    snapshot["profiles"][PROFILE]["codec-1"]["tools"]["checker"]["sha256"] = sha(checker)
    save_snapshot(root, manifest, snapshot)
    witness = root / manifest["witness_ledger"]
    source = root / "project/codec.py"
    before = (sha(source), sha(witness))
    refusal = ""
    try:
        recorded(root, {"proofs": [admission()]})
    except governance.GovernanceError as error:
        refusal = str(error)
    assert "unrelated obligation" in refusal and before == (sha(source), sha(witness)), (
        f"ECHOED TEXT WITNESSED OR RESTORATION FAILED: {refusal}"
    )


def test_pinned_artifacts_and_specification_control_reuse(recipient: Path) -> None:
    """Ignored runtime changes must invalidate the receipt even with identical candidate bytes."""
    root = recipient
    manifest = adopt(root)
    snapshot = json.loads((root / BASE).read_text())
    pin = snapshot["profiles"][PROFILE]["codec-1"]
    checker = root / "project/check_codec.py"
    tool = root / ".kickoff/solver"
    tool.parent.mkdir(exist_ok=True)
    tool.write_text("qualified solver fixture")
    pin["tools"]["solver"] = {"version": "1", "sha256": sha(tool)}
    checker.write_text(
        checker.read_text().replace(
            '"runtime": {',
            '"solver": {"version": "1", "path": str(Path(".kickoff/solver").resolve())},\n'
            '                "runtime": {',
        )
    )
    pin["tools"]["checker"]["sha256"] = sha(checker)
    save_snapshot(root, manifest, snapshot)
    full = invoke(root, "./bin/test")
    unchanged = governance.selected_families(root, "reuse")
    write(root, "project/domain.json", {"first": 1, "last": 15})
    selected, reason = governance.selected_families(root, "reuse")
    before = invoke(root, "./bin/check-receipt", "candidate")
    tool.write_text("different solver fixture, same version")
    after = invoke(root, "./bin/check-receipt", "candidate")
    changed, widened = governance.reuse_changes(root)
    drift = invoke(root, "./bin/test", "--reuse")
    write(root, "project/options.lock", ["--relax"])
    mismatch = invoke(root, "./bin/test-governance", "validate")
    assert (
        full.returncode == 0
        and unchanged == ([], None)
        and reason is None
        and [family["id"] for family in selected] == ["word"]
        and before.returncode == after.returncode == 0
        and before.stdout == after.stdout
        and changed is None
        and widened.startswith("no-proven-tree")
        and drift.returncode != 0
        and "solver version or artifact digest mismatch" in drift.stderr
        and mismatch.returncode != 0
        and "lock digest mismatch" in mismatch.stderr
    ), f"STALE CHECKER REUSED: {full} {unchanged} {selected} {reason} {widened} {drift} {mismatch}"


def test_family_comparison_keeps_qualification_local_and_exceptions_narrow(recipient: Path) -> None:
    """Two independent adoptions share one combination. Only the translator adds a profile."""
    root = recipient
    first = adopt(root)
    snapshot = json.loads((root / BASE).read_text())
    pin = snapshot["profiles"][PROFILE]["codec-1"]
    extra = "javascript.translation"
    snapshot["profiles"][extra] = {"translated": {**pin, "method": "deductive"}}
    snapshot["exceptions"] = {
        "alternate": {
            "profile": PROFILE,
            "combination": "codec-1",
            "member": "second",
            "claims": ["word.inverse"],
            "decision": "family review 7",
            "reason": "The second runtime needs an explicit arithmetic mode.",
            "cost": "Maintain one extra qualification exercise.",
            "impact": "No implicit numeric conversions.",
            "compensation": "Keep signed-boundary cases.",
            "owner": "tooling",
            "return": "Retest the default on the next runtime.",
            "review_by": "2030-05-01",
            "deviation": {**pin, "options": ["strict"]},
        }
    }
    save_snapshot(root, first, snapshot)
    primary = verification.resolve(root, first)
    verification.probe(root, primary)
    second = copy.deepcopy(first)
    second["verification"]["member"] = "second"
    other = copy.deepcopy(second["families"][-1])
    other["id"] = "translation"
    other["selectors"] = ["native verify translated"]
    other["verification"].update(profile=extra, combination="translated")
    other["verification"]["claims"][0].update(
        id="translated.inverse",
        obligation="translated_inverse",
        selector="native verify translated",
        method="deductive",
        subject="translated-source",
    )
    second["families"].append(other)
    shared = verification.resolve(root, second)
    second["families"][-2]["verification"]["exception"] = "alternate"
    deviation = verification.resolve(root, second)
    denials = []
    for key in ("member", "claim"):
        wrong = copy.deepcopy(second)
        if key == "member":
            wrong["verification"]["member"] = "first"
        else:
            wrong["families"][-2]["verification"]["claims"][0]["id"] = "another"
        try:
            verification.resolve(root, wrong)
        except ValueError as error:
            denials.append(str(error))
    issued = "2030-04-30"
    target = first["verification"]["baseline"]

    def plan(claims: dict) -> dict:
        observed = verification.profile_report(claims)
        observed["observed_on"] = issued
        return {
            "required": {
                name: {"profile": row["profile"], "promise": row["promise"]}
                for name, row in observed["claims"].items()
            },
            "owner": "maintainer",
            "evidence": observed,
        }

    request = {
        "target": target,
        "as_of": issued,
        "since": issued,
        "members": {"first": plan(primary), "second": plan(deviation)},
    }

    def states() -> list[str]:
        return [row["state"] for row in verification.compare(root, request)]

    initial = states()
    request["as_of"] = "2030-05-01"
    due = states()
    evidence = request["members"]["first"]["evidence"]
    outcomes = []
    for difference in (
        {"revision": "0"},
        {"sha256": "f" * 64},
        {"authority": "second-family"},
    ):
        evidence["baseline"] = {**target, **difference}
        outcomes.append(states()[0])
    evidence["baseline"] = target
    evidence["claims"]["word.inverse"]["promise"] = "0" * 64
    outcomes.append(states()[0])
    evidence["observed_on"] = "2030-04-29"
    outcomes.append(states()[0])
    request["members"]["first"]["evidence"] = None
    outcomes.append(states()[0])
    assert (
        primary.keys() == {"word.inverse"}
        and primary["word.inverse"]["pin"] == shared["word.inverse"]["pin"]
        and shared["translated.inverse"]["profile"] == extra
        and len(denials) == 2
        and all("outside approved scope" in error for error in denials)
        and initial == ["aligned", "aligned", "approved-exception"]
        and due == ["aligned", "aligned", "unauthorized-drift"]
        and outcomes == ["pending-migration", *["unauthorized-drift"] * 3, "unknown", "unknown"]
    ), f"FAMILY DRIFT MISCLASSIFIED: {denials} {initial} {due} {outcomes}"


@pytest.mark.parametrize("limitation", ["model", "search"])
def test_diagnostic_alone_cannot_displace_source_evidence(limitation: str) -> None:
    """A green model or fruitless search may coexist with an incorrect implementation."""
    claim = {
        "pin": {"method": "search" if limitation == "search" else "deductive"},
        "statement": {
            "selector": "native verify codec",
            "subject": "model" if limitation == "model" else "implementation",
        },
    }
    keeper = dict(contract="inverse", oracle="word", tier="vital", covers=[], source_paths=[])
    errors = []
    decision = {**consolidate("example", PROOF), "record_type": "proof_retirement"}
    verification.coverage([decision], {PROOF: keeper}, {"inverse": claim}, errors, 0)
    assert errors == ["example: model or search alone cannot replace implementation evidence"], (
        f"WEAK EVIDENCE RETIRED A SOURCE TEST: {limitation} {errors}"
    )
