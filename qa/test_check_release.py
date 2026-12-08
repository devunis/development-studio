import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/development-studio/scripts/check_release.py"
SPEC = importlib.util.spec_from_file_location("check_release", SCRIPT)
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


def record(tier="standard", independent=False):
    names = gate.STANDARD | (gate.RELEASE if tier == "release" else set())
    data = {n: {"status": "pass", "evidence": "example execution report"} for n in names}
    return {"tier": tier, "independent_review_required": independent, "checks": data}


class ReleaseLedger(unittest.TestCase):
    def test_standard_valid(self):
        self.assertEqual(gate.validate(record())["status"], "recorded-gates-pass")

    def test_red_even_if_optional(self):
        r = record()
        r["checks"]["rollback"] = {"status": "fail", "evidence": "old build does not start"}
        self.assertIn("rollback: fail", gate.validate(r)["blockers"])

    def test_requires_rollback_and_target_checks_before_release(self):
        r = record()
        r["tier"] = "release"
        self.assertEqual(set(gate.validate(r)["blockers"]), {n + ": missing" for n in gate.RELEASE})

    def test_required_review_not_run_blocks(self):
        r = record("release", independent=True)
        r["checks"]["independent_review"] = {"status": "not_run"}
        self.assertIn("independent_review: not_run", gate.validate(r)["blockers"])

    def test_performance_exception_has_reason(self):
        r = record()
        r["checks"]["performance"] = {"status": "not_applicable", "evidence": "only offline copy changed"}
        self.assertEqual(gate.validate(r)["status"], "recorded-gates-pass")
        del r["checks"]["performance"]["evidence"]
        with self.assertRaises(ValueError):
            gate.validate(r)

    def test_flow_cannot_be_waived(self):
        r = record()
        r["checks"]["user_flow"] = {"status": "not_applicable", "evidence": "no browser"}
        with self.assertRaises(ValueError):
            gate.validate(r)

    def test_no_tests_executed_and_cli_states_are_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ledger.json"
            def run(text):
                p.write_text(text)
                proc = subprocess.run([sys.executable, SCRIPT, p], check=False, capture_output=True, text=True)
                return proc.returncode, json.loads(proc.stdout)["status"]
            self.assertEqual(run(json.dumps(record())), (0, "recorded-gates-pass"))
            self.assertEqual(run(json.dumps(record("release", True))), (1, "blocked"))
            self.assertEqual(run('{"tier":"standard","tier":"release"}'), (2, "invalid"))


if __name__ == "__main__":
    unittest.main()
