"""Exhaust every value of a four-bit word using the recipient's actual codec."""

import json
import platform
import sys
from pathlib import Path

import codec


def tools() -> dict:
    return {
        "python.finite": {
            "tools": {
                "runtime": {
                    "version": platform.python_version(),
                    "path": str(Path(sys.executable)),
                },
                "checker": {"version": "1", "path": str(Path(__file__).resolve())},
                "adapter": {"version": "1", "path": str(Path("bin/test-native").resolve())},
            },
            "options": json.loads(Path("project/options.lock").read_text()),
        }
    }


def check() -> dict:
    domain = json.loads(Path("project/domain.json").read_text())
    row = {"id": "word.inverse", "obligation": "decode_encode", "escapes": []}
    first, last = domain["first"], domain["last"]
    if first > last:
        return dict(row, outcome="unknown", detail="empty domain")
    for value in range(first, last + 1):
        if codec.decode(codec.encode(value)) != value:
            return dict(row, outcome="counterexample", detail=f"inverse failed at {value}")
    return dict(row, outcome="exhausted", detail=f"all values from {first} through {last}")


if __name__ == "__main__":
    import os

    if sys.argv[1:] == ["--verification-probe"]:
        print(json.dumps(tools()))
    else:
        report = Path(os.environ["STARTER_VERIFICATION_REPORT"])
        result = check()
        payload = {"run": report.name, "profiles": tools(), "results": [result]}
        report.write_text(json.dumps(payload))
        sys.exit(0 if result["outcome"] == "exhausted" else 1)
