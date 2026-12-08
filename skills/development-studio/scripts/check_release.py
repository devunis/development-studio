#!/usr/bin/env python3
"""Check a release ledger's recorded gates. Never executes tests or deploys."""
import argparse
import json
from pathlib import Path

STANDARD = {"brief", "user_flow", "regression", "performance"}
RELEASE = {"target_environment", "data_compatibility", "rollback"}
KNOWN = STANDARD | RELEASE | {"independent_review"}
NOT_REQUIRED_IF_EXPLAINED = {"performance", "data_compatibility"}
STATUSES = {"pass", "fail", "not_run", "not_applicable"}


def validate(record):
    if not isinstance(record, dict):
        raise ValueError("Record must be a JSON object.")
    tier = record.get("tier")
    if tier not in ("standard", "release"):
        raise ValueError("tier must be standard or release.")
    if type(record.get("independent_review_required")) is not bool:
        raise ValueError("independent_review_required must be a boolean.")
    checks = record.get("checks")
    if not isinstance(checks, dict) or set(checks) - KNOWN:
        raise ValueError("checks must be an object with known gate names.")
    required = STANDARD | (RELEASE if tier == "release" else set())
    if record["independent_review_required"]:
        required.add("independent_review")
    blockers = [f"{name}: missing" for name in sorted(required - set(checks))]
    for name, gate in sorted(checks.items()):
        if not isinstance(gate, dict):
            raise ValueError(f"{name}: expected an object.")
        status, evidence = gate.get("status"), gate.get("evidence", "")
        if not isinstance(status, str) or status not in STATUSES or not isinstance(evidence, str):
            raise ValueError(f"{name}: use a known status and plain-text evidence.")
        if status in ("pass", "fail", "not_applicable") and not evidence.strip():
            raise ValueError(f"{name}: {status} requires non-empty evidence.")
        if status == "not_applicable" and name not in NOT_REQUIRED_IF_EXPLAINED:
            raise ValueError(f"{name}: cannot be marked not_applicable.")
        if status == "fail" or (name in required and status == "not_run"):
            blockers.append(f"{name}: {status}")
    return {
        "status": "blocked" if blockers else "recorded-gates-pass",
        "blockers": blockers,
        "note": "Checks the record only, not the truth of evidence or authorization to deploy.",
    }


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="Path to a release ledger JSON file.")
    args = parser.parse_args()
    try:
        with args.record.open(encoding="utf-8") as handle:
            text = handle.read(262145)
        if len(text) > 262144:
            raise ValueError("Release ledger is larger than 256 Ki characters.")
        result = validate(json.loads(text, object_pairs_hook=unique_keys))
    except (OSError, ValueError) as error:
        result = {"status": "invalid", "error": str(error)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return {"recorded-gates-pass": 0, "blocked": 1, "invalid": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
