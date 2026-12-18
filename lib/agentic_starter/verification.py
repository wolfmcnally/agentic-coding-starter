"""Resolve recipient-owned verification claims and compare their actual toolchains."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

from agentic_starter.candidate_boundaries import load_partition
from agentic_starter.input_io import destination, parse_object, read_object
from agentic_starter.test_runner import run_command

RUNNER = "bin/test-native"
SCHEMA = "agentic.verification.v1"
OUTCOMES = {
    "deductive": "proved",
    "exhaustive": "exhausted",
    "model-check": "model-checked",
    "search": "no-counterexample",
}
Claims = dict[str, dict[str, Any]]


class Incomplete(ValueError):
    """The selected toolchain or verification run did not complete."""


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _fields(value: Any, names: str, label: str) -> None:
    if not isinstance(value, dict) or set(value) != set(names.split()):
        raise ValueError(f"{label}: expected exactly {names}")


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty text")
    return value


def _strings(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{label}: expected an explicit list")
    return [_text(item, label) for item in value]


def _mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not value:
        raise ValueError(f"{label}: expected a nonempty object")
    for key in value:
        _text(key, label)
    return value


def _pin(pin: dict[str, Any], label: str) -> None:
    _fields(pin, "method platform tools options", label)
    if _text(pin["method"], label) not in OUTCOMES:
        raise ValueError(f"{label}: unsupported verification method")
    _text(pin["platform"], label)
    _strings(pin["options"], f"{label} options")
    tools = _mapping(pin["tools"], label)
    if not {"adapter", "checker", "runtime"} <= tools.keys():
        raise ValueError(f"{label}: pin the adapter, checker and runtime")
    for role, identity in tools.items():
        _fields(identity, "version sha256", role)
        _text(identity["version"], role)
        if not re.fullmatch("[0-9a-f]{64}", _text(identity["sha256"], role)):
            raise ValueError(f"{label}: invalid {role} digest")


def snapshot(root: Path, baseline: dict[str, Any]) -> dict[str, Any]:
    _fields(baseline, "authority revision snapshot sha256", "verification baseline")
    path = destination(root, _text(baseline["snapshot"], "snapshot"))
    if file_digest(path) != baseline["sha256"]:
        raise ValueError("verification baseline snapshot digest mismatch")
    data = read_object(path)
    _fields(data, "schema authority revision profiles exceptions", "verification snapshot")
    if data["schema"] != SCHEMA or any(
        _text(data[key], key) != baseline[key] for key in ("authority", "revision")
    ):
        raise ValueError("verification baseline schema, authority or revision mismatch")
    for profile, combinations in _mapping(data["profiles"], "profiles").items():
        if not re.fullmatch(r"[\w+-]+\.[\w.-]+", profile):
            raise ValueError(f"{profile}: expected a language.purpose profile")
        for name, pin in _mapping(combinations, profile).items():
            _pin(pin, f"{profile}/{name}")
    if not isinstance(data["exceptions"], dict):
        raise ValueError("exceptions must be an object")
    for name, rule in data["exceptions"].items():
        _text(name, "exception name")
        fields = "member profile combination decision reason cost impact compensation owner return"
        _fields(rule, fields + " claims review_by deviation", f"exception {name}")
        for key in fields.split():
            _text(rule[key], f"exception {name} {key}")
        date.fromisoformat(_text(rule["review_by"], "review_by"))
        if not _strings(rule["claims"], "exception claims"):
            raise ValueError(f"exception {name} requires named claims")
        _pin(rule["deviation"], name)
        if rule["combination"] not in data["profiles"].get(rule["profile"], {}):
            raise ValueError(f"exception {name}: unknown base combination")
        base = data["profiles"][rule["profile"]][rule["combination"]]
        if rule["deviation"]["method"] != base["method"]:
            raise ValueError(f"exception {name}: cannot substitute a different assurance method")
    return data


def _resolve_pin(
    data: dict[str, Any], member: str, claim: str, binding: dict[str, Any]
) -> dict[str, Any]:
    profile, name = binding["profile"], binding["combination"]
    pin = data["profiles"].get(profile, {}).get(name)
    if not pin:
        raise ValueError(f"{claim}: unknown combination {profile}/{name}")
    if "exception" in binding:
        exception = _text(binding["exception"], "exception")
        rule = data["exceptions"].get(exception)
        if (
            not rule
            or rule["member"] != member
            or rule["profile"] != profile
            or rule["combination"] != name
            or claim not in rule["claims"]
        ):
            raise ValueError(f"{claim}: exception {exception} is outside approved scope")
        pin = rule["deviation"]
    return pin


def _statement(claim: dict[str, Any], pin: dict[str, Any]) -> None:
    required = "id selector method subject obligation domain guarantee correspondence"
    _fields(claim, required + " specification assumptions exclusions escapes bounds", "claim")
    for name in required.split():
        _text(claim[name], name)
    label = claim["id"]
    if not re.fullmatch(r"[\w.-]+", label) or claim["method"] != pin["method"]:
        raise ValueError(f"{label}: invalid claim id or method differs from profile")
    if claim["subject"] not in {"model", "translated-source", "implementation", "artifact"}:
        raise ValueError(f"{label}: unknown verification subject")
    for field in ("assumptions", "exclusions", "escapes", "bounds", "specification"):
        _strings(claim[field], f"{label} {field}")
    if not claim["specification"] or (pin["method"] != "deductive" and not claim["bounds"]):
        raise ValueError(f"{label}: missing specification or exploration bounds")


def resolve(root: Path, manifest: dict[str, Any]) -> Claims:
    """Bind meaning to specification bytes. Implementation bytes belong to the candidate."""
    families = [family for family in manifest.get("families", []) if "verification" in family]
    if not families and "verification" not in manifest:
        return {}
    adoption = manifest.get("verification")
    _fields(adoption, "baseline member", "verification adoption")
    member = _text(adoption["member"], "member")
    baseline = adoption["baseline"]
    data = snapshot(root, baseline)
    partition = load_partition(root)
    inputs = {baseline["snapshot"], "tests/proof-estate.yaml", RUNNER}
    claims: Claims = {}
    obligations: set[tuple[str, str]] = set()
    selected: dict[str, dict[str, Any]] = {}
    for family in families:
        label = family["id"]
        binding = _mapping(family["verification"], f"{label} verification")
        keys = "profile combination lock claims"
        _fields(binding, keys + (" exception" if "exception" in binding else ""), label)
        profile = _text(binding["profile"], "profile")
        _text(binding["combination"], "combination")
        lock = binding["lock"]
        _fields(lock, "path sha256", "verification lock")
        _text(lock["path"], "lock path")
        if file_digest(destination(root, lock["path"])) != lock["sha256"]:
            raise ValueError(f"{label}: lock digest mismatch for {lock['path']}")
        sources = _strings(family["source_paths"], f"{label} source_paths")
        inputs.update([lock["path"], *sources])
        if family["kind"] != "command" or not sources or not isinstance(binding["claims"], list):
            raise ValueError(f"{label}: verification requires a command, sources and claims")
        selectors: set[str] = set()
        for statement in binding["claims"]:
            name = _text(_mapping(statement, f"{label} claim").get("id"), "claim id")
            pin = _resolve_pin(data, member, name, binding)
            _statement(statement, pin)
            selector = statement["selector"]
            if (
                not re.fullmatch(r"native(?: [\w.:/+@=-]+)+", selector)
                or selector == "native --verification-probe"
            ):
                raise ValueError(f"{name}: expected a canonical native selector")
            key = (selector, statement["obligation"])
            if name in claims or key in obligations:
                raise ValueError(f"{name}: duplicate claim or obligation {key}")
            if selected.setdefault(profile, pin) != pin:
                raise ValueError(f"{profile}: conflicting combinations in this repository")
            selectors.add(selector)
            obligations.add(key)
            specs = {
                path: file_digest(destination(root, path)) for path in statement["specification"]
            }
            inputs.update(specs)
            claims[name] = {
                **adoption,
                "family": label,
                "tier": family["tier"],
                "profile": profile,
                "combination": binding["combination"],
                "exception": binding.get("exception"),
                "decision": data["exceptions"].get(binding.get("exception")),
                "lock": lock,
                "pin": pin,
                "statement": statement,
                "specifications": specs,
                "sources": sources,
            }
        if not selectors or selectors != set(family["selectors"]):
            raise ValueError(f"{label}: every verification selector must bind its own claims")
    if not claims:
        raise ValueError("verification baseline without claims")
    for relative in sorted(inputs):
        if partition.classify(relative) != "active" or not destination(root, relative).is_file():
            raise ValueError(f"verification requires a concrete active input: {relative}")
    listing = run_command(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        capture=True,
    )
    if listing.returncode:
        raise Incomplete(f"cannot identify verification inputs: {listing.stderr}")
    missing = inputs - set(listing.stdout.split("\0"))
    if missing:
        raise ValueError(f"verification inputs outside the candidate: {sorted(missing)}")
    return claims


def observed_pins(root: Path, claims: Claims, reported: dict[str, Any]) -> dict[str, Any]:
    """The adapter identifies what ran. Check the reported files, not just version strings."""
    expected = {item["profile"]: item["pin"] for item in claims.values()}
    if not isinstance(reported, dict) or reported.keys() != expected.keys():
        raise ValueError(f"expected exactly these verification profiles: {sorted(expected)}")
    for profile, pin in expected.items():
        row = reported[profile]
        _fields(row, "options tools", profile)
        if pin["platform"] != f"{sys.platform}-{platform.machine()}":
            raise ValueError(f"{profile}: unsupported platform")
        if row["options"] != pin["options"]:
            raise ValueError(f"{profile}: effective options mismatch")
        if _mapping(row["tools"], "observed tools").keys() != pin["tools"].keys():
            raise ValueError(f"{profile}: expected tools {sorted(pin['tools'])}")
        for role, tool in row["tools"].items():
            _fields(tool, "version path", f"{profile} {role}")
            actual = Path(_text(tool["path"], role))
            if not actual.is_absolute() or not actual.is_file():
                raise ValueError(f"{profile}: {role} must report an absolute installed file")
            if role == "adapter" and actual.resolve() != (root / RUNNER).resolve():
                raise ValueError(f"{profile}: adapter differs from {RUNNER}")
            if {"version": tool["version"], "sha256": file_digest(actual)} != pin["tools"][role]:
                raise ValueError(f"{profile}: {role} version or artifact digest mismatch")
    return expected


def probe(root: Path, claims: Claims) -> dict[str, Any]:
    if not claims:
        return {}
    runner = root / RUNNER
    if not os.access(runner, os.X_OK):
        raise ValueError(f"required {RUNNER} is not executable")
    if any(
        item["pin"]["tools"]["adapter"]["sha256"] != file_digest(runner) for item in claims.values()
    ):
        raise ValueError(f"{RUNNER}: adapter digest mismatch before probe")
    result = run_command([str(runner), "--verification-probe"], cwd=root, capture=True)
    if result.returncode:
        raise Incomplete(f"verification probe failed ({result.returncode}): {result.stderr}")
    return observed_pins(root, claims, parse_object(result.stdout))


def input_paths(item: dict[str, Any]) -> set[str]:
    return {
        item["baseline"]["snapshot"],
        item["lock"]["path"],
        *item["specifications"],
        *item["sources"],
        RUNNER,
    }


def check_results(root: Path, claims: Claims, report: Path, status: int) -> list[dict[str, Any]]:
    if not report.is_file():
        raise Incomplete(f"missing verification report for {sorted(claims)}")
    data = read_object(report)
    _fields(data, "run profiles results", "verification report")
    if data["run"] != report.name:
        raise ValueError("stale verification report")
    observed_pins(root, claims, data["profiles"])
    records = {}
    if not isinstance(data["results"], list):
        raise ValueError("verification results must be an array")
    for row in data["results"]:
        _fields(row, "id obligation outcome escapes detail", "verification result")
        name = _text(row["id"], "result id")
        if name not in claims or name in records:
            raise ValueError(f"unexpected or duplicate result: {name}")
        claim = claims[name]["statement"]
        if row["obligation"] != claim["obligation"] or row["escapes"] != claim["escapes"]:
            raise ValueError(f"{name}: obligation or trusted escapes differ")
        expected = OUTCOMES[claim["method"]]
        if _text(row["outcome"], f"{name} outcome") not in {expected, "counterexample", "rejected"}:
            raise Incomplete(f"{name}: expected {expected}, observed {row['outcome']}")
        _text(row["detail"], f"{name} diagnostic")
        records[name] = row
    missing = claims.keys() - records.keys()
    if missing:
        raise Incomplete(f"missing verification obligations: {sorted(missing)}")
    failed = [row for row in records.values() if row["outcome"] in {"counterexample", "rejected"}]
    if failed and not status:
        raise ValueError(f"successful exit contradicts verification failures: {failed}")
    return list(records.values())


def by_proof(claims: Claims) -> dict[str, Claims]:
    grouped: dict[str, Claims] = {}
    for name, claim in claims.items():
        proof = "command:" + claim["statement"]["selector"]
        grouped.setdefault(proof, {})[name] = claim
    return grouped


def promise(item: dict[str, Any]) -> dict[str, Any]:
    """A new family snapshot may change unrelated stacks. Bind only the adopted decision."""
    return {
        **{key: value for key, value in item.items() if key != "baseline"},
        "authority": item.get("baseline", {}).get("authority"),
    }


def revisions(claims: Claims) -> dict[str, str]:
    return {name: digest(promise(item)) for name, item in claims.items()}


def _differences(old: Any, new: Any, key: str = "") -> list[str]:
    """Name the changed input without dumping an entire pinned combination."""
    if isinstance(old, dict) and isinstance(new, dict):
        return [
            change
            for field in sorted(old.keys() | new.keys())
            for change in _differences(old.get(field), new.get(field), f"{key}.{field}")
        ]
    return [key.lstrip(".")] if old != new else []


def coverage(
    ledger: list[dict[str, Any]],
    live: dict[str, dict[str, Any]],
    claims: Claims,
    errors: list[str],
    author_from: int | None = None,
) -> dict[str, Any]:
    """Follow historical consolidation and support edges to today's executable leaves."""
    edges: dict[str, list[str]] = {}
    decisions = {}
    versions = {}
    grouped = by_proof(claims)
    for index, row in enumerate(ledger):
        proof = row["proof_id"]
        kind = row["record_type"]
        if kind in {"proof_modification", "proof_repair"}:
            versions[proof] = index
        if kind == "proof_reassessment":
            if not edges.get(proof):
                errors.append(f"{proof}: reassessment requires a consolidated scenario")
        elif kind not in {"proof_retirement", "proof_disposition"}:
            continue
        if row["disposition"] == "delete":
            edges[proof] = []
            decisions.pop(proof, None)
        elif row["disposition"] == "consolidate":
            supports = _strings(row.get("supports", []), "supports")
            links = [row["replacement"], *supports]
            if len(links) != len(set(links)):
                errors.append(f"{proof}: repeated replacement or support")
            edges[proof] = links
            decisions[proof] = (index, row)

    result = {}
    for proof, (index, row) in decisions.items():
        pending = [[proof, target] for target in edges[proof]]
        paths = []
        keepers = {}
        while pending:
            chain = pending.pop()
            target = chain[-1]
            if target in chain[:-1]:
                errors.append(f"coverage cycle: {' -> '.join(chain)}")
            elif edges.get(target):
                pending.extend([*chain, child] for child in edges[target])
            elif target not in live:
                errors.append(f"missing replacement or support: {' -> '.join(chain)}; reassess")
            else:
                paths.append(chain)
                family = live[target]
                keepers[target] = {
                    "contract": family["contract"],
                    "oracle": family["oracle"],
                    "tier": family["tier"],
                    "covers": family["covers"],
                    "sources": family["source_paths"],
                    "version": versions.get(target),
                    "claims": {
                        name: promise(item) for name, item in grouped.get(target, {}).items()
                    },
                }
        observed = {"paths": paths, "keepers": keepers}
        if author_from is not None and index >= author_from:
            row["coverage"] = observed
        formal = any(target in grouped for target in keepers)
        if not formal and "coverage" not in row and row["record_type"] != "proof_reassessment":
            continue
        if formal and all(
            keeper["claims"]
            and all(
                item["statement"]["subject"] == "model" or item["pin"]["method"] == "search"
                for item in keeper["claims"].values()
            )
            for keeper in keepers.values()
        ):
            errors.append(f"{proof}: model or search alone cannot replace implementation evidence")
        result[proof] = paths
        if row.get("coverage") != observed:
            prior = row.get("coverage", {}).get("keepers", {})
            reasons = ", ".join(_differences(prior, keepers)) or "replacement chain"
            routes = "; ".join(" -> ".join(chain) for chain in paths)
            errors.append(f"{proof}: reassess {routes} ({reasons} changed); record reassessment")
    return result


def profile_report(claims: Claims, coverage: dict[str, Any] | None = None) -> dict[str, Any]:
    """Report conformance of the local probe, distinct from a successful proof run."""
    first = next(iter(claims.values()))
    dependent: dict[str, set[str]] = {}
    for original, chains in (coverage or {}).items():
        for chain in chains:
            dependent.setdefault(chain[-1], set()).add(original)
    return {
        "member": first["member"],
        "baseline": first["baseline"],
        "observed_on": date.today().isoformat(),
        "claims": {
            name: {
                "method": item["statement"]["method"],
                "subject": item["statement"]["subject"],
                "obligation": item["statement"]["obligation"],
                "profile": item["profile"],
                "combination": item["combination"],
                "exception": item["exception"],
                "effective": digest(item["pin"]),
                "promise": digest([item["statement"], item["specifications"]]),
                "retirements": sorted(
                    dependent.get("command:" + item["statement"]["selector"], set())
                ),
            }
            for name, item in claims.items()
        },
    }


def compare(root: Path, request: dict[str, Any]) -> list[dict[str, Any]]:
    """Offline comparison at an explicit family decision date; never change a local gate."""
    _fields(request, "target as_of since members", "family comparison")
    target = request["target"]
    data = snapshot(root, target)
    since = date.fromisoformat(request["since"])
    as_of = date.fromisoformat(request["as_of"])
    if since > as_of:
        raise ValueError("freshness window starts after evaluation date")
    rows = []
    for member, plan in _mapping(request["members"], "members").items():
        _fields(plan, "owner required evidence", member)
        owner = _text(plan["owner"], member)
        expected = _mapping(plan["required"], f"{member} required claims")
        for name, wanted in expected.items():
            _fields(wanted, "profile promise", f"{member} target {name}")
            if _text(wanted["profile"], name) not in data["profiles"] or not re.fullmatch(
                "[0-9a-f]{64}", _text(wanted["promise"], name)
            ):
                raise ValueError(f"{member}: invalid target profile or promise for {name}")
        evidence = plan["evidence"]
        current = {}
        baseline = None
        if evidence is not None:
            _fields(evidence, "member baseline observed_on claims", member)
            if evidence["member"] != member:
                raise ValueError(f"{member}: evidence from another member")
            if since <= date.fromisoformat(evidence["observed_on"]) <= as_of:
                current = evidence["claims"]
                baseline = evidence["baseline"]
                _fields(baseline, "authority revision snapshot sha256", f"{member} baseline")
                if not isinstance(current, dict):
                    raise ValueError(f"{member}: expected claim evidence")
                for name, observed in current.items():
                    _fields(
                        observed,
                        "profile combination exception method subject obligation "
                        "effective promise retirements",
                        f"{member} observed {name}",
                    )
                    _strings(observed["retirements"], f"{member} retirements")
        for name in sorted(expected.keys() | current.keys()):
            wanted = expected.get(name)
            actual = current.get(name)
            state, action = "unauthorized-drift", "resolve conflicting authority or binding"
            if not baseline:
                state, action = "unknown", "obtain current member evidence"
            elif baseline["authority"] != target["authority"]:
                action = "resolve authority conflict before adopting a second stack"
            elif (
                baseline["revision"] == target["revision"]
                and baseline["sha256"] != target["sha256"]
            ):
                action = "investigate conflicting snapshot at the same revision"
            elif not actual or not wanted:
                action = "resolve missing or unexpected obligation"
            elif baseline["revision"] != target["revision"]:
                state, action = "pending-migration", "qualify target and preserve rollback"
                if actual["promise"] != wanted["promise"]:
                    action += ", reassess changed specification and dependent retirements"
            elif actual["profile"] == wanted["profile"] and actual["promise"] == wanted["promise"]:
                binding = {key: actual[key] for key in ("profile", "combination")}
                if actual["exception"] is not None:
                    binding["exception"] = actual["exception"]
                try:
                    pin = _resolve_pin(data, member, name, binding)
                except ValueError as error:
                    action = str(error)
                else:
                    if actual["effective"] != digest(pin) or actual["method"] != pin["method"]:
                        action = "reconcile effective toolchain with the approved combination"
                    elif "exception" not in binding:
                        state, action = "aligned", "none"
                    else:
                        rule = data["exceptions"][binding["exception"]]
                        if as_of >= date.fromisoformat(rule["review_by"]):
                            action = "renew, replace or retire the due exception"
                        else:
                            state, action = "approved-exception", f"review by {rule['review_by']}"
            else:
                action = "reassess changed specification or assumptions and dependent retirements"
            rows.append(
                {
                    "member": member,
                    "owner": owner,
                    "claim": name,
                    "state": state,
                    "target": target,
                    "expected": wanted,
                    "approved": {
                        key: digest(pin) for key, pin in data["profiles"][wanted["profile"]].items()
                    }
                    if wanted
                    else {},
                    "baseline": baseline,
                    "observed_on": evidence["observed_on"] if evidence else None,
                    "observed": actual,
                    "next": action,
                }
            )
    return rows
