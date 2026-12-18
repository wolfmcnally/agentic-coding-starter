"""Generate and validate the manual example in a disposable Starter checkout."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import conftest  # noqa: E402, F401  # isolate synthetic runtime state
from test_verification import (  # noqa: E402
    BASE,
    MANIFEST,
    admission,
    adopt,
    invoke,
    make_recipient,
    write,
)

with tempfile.TemporaryDirectory(dir=".kickoff") as tmp:
    root = make_recipient(Path(tmp).resolve())
    adopt(root)

    def run(*args: str) -> str:
        result = invoke(root, *args)
        if result.returncode:
            raise SystemExit(result.stdout + result.stderr)
        return result.stdout

    print(run("./bin/setup"))
    write(root, ".kickoff/admit.json", {"proofs": [admission()]})
    print(run("./bin/test-governance", "admit", "--input-json", ".kickoff/admit.json"))
    observed = json.loads(run("./bin/test-governance", "validate"))["verification"]
    for name in (BASE, MANIFEST):
        print(name, json.dumps(json.loads((root / name).read_text()), indent=2))
    print(run("./bin/test", "native", "verify", "codec"))
    print(run("./bin/test"))

    # For this demonstration freeze the first known-good observation as the target.
    claim = observed["claims"]["word.inverse"]
    required = {"word.inverse": {"profile": claim["profile"], "promise": claim["promise"]}}
    member = {"owner": "maintainer", "required": required, "evidence": observed}
    plan = {
        "target": observed["baseline"],
        "as_of": observed["observed_on"],
        "since": observed["observed_on"],
        "members": {"first": member},
    }
    for evidence in (observed, None):
        member["evidence"] = evidence
        write(root, ".kickoff/compare.json", plan)
        print(json.dumps(plan, indent=2))
        print(run("./bin/test-governance", "compare", "--input-json", ".kickoff/compare.json"))
