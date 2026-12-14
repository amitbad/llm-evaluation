import json
import tempfile
import unittest
from pathlib import Path

from m14_production_eval import evaluate, load_fixture, nearest_rank


ROOT = Path(__file__).parent


class M14ProductionEvalTests(unittest.TestCase):
    def test_guided_fixture_has_separate_evidence_statuses_and_decision(self):
        report = evaluate(ROOT / "guided_fixture.json")
        self.assertEqual(report["dataset_id"], "northstar-production-incident-v1")
        self.assertEqual(report["recommendation"], "HOLD_CANDIDATE_AND_ROLL_BACK")
        self.assertGreater(report["counts"]["FAIL"], 0)
        self.assertGreater(report["counts"]["ERROR"], 0)
        self.assertGreater(report["counts"]["SKIPPED"], 0)
        self.assertGreater(report["counts"]["NOT_APPLICABLE"], 0)
        self.assertIn("TRACE-tr-ns-005", report["release_blocking_findings"])
        self.assertNotEqual(report["counts"]["ERROR"], report["counts"]["FAIL"])

    def test_mix_shift_is_not_mislabeled_quality_degradation(self):
        report = evaluate(ROOT / "guided_fixture.json")
        rows = {row["finding_id"]: row for row in report["findings"]}
        self.assertEqual(rows["DRIFT-mix-shift"]["status"], "PASS")
        self.assertEqual(rows["DRIFT-mix-shift"]["evidence"]["classification"], "composition_only")
        self.assertEqual(rows["DRIFT-degradation"]["status"], "FAIL")
        self.assertEqual(rows["DRIFT-degradation"]["evidence"]["classification"], "quality_degradation")

    def test_independent_fixture_detects_alert_mismatch_and_hold(self):
        report = evaluate(ROOT / "independent_fixture.json")
        self.assertEqual(report["recommendation"], "HOLD_AND_ESCALATE_TELEMETRY")
        rows = {row["finding_id"]: row for row in report["findings"]}
        self.assertEqual(rows["ALERT-ialert-002"]["status"], "FAIL")
        self.assertIn("ALERT-ialert-002", report["release_blocking_findings"])
        self.assertEqual(rows["FEEDBACK-PENDING"]["status"], "SKIPPED")

    def test_missing_measurements_are_not_zero_and_percentiles_are_reproducible(self):
        report = evaluate(ROOT / "guided_fixture.json")
        operations = report["operation_metrics"]
        self.assertEqual(operations["baseline"]["missing_measurements"], 0)
        self.assertEqual(operations["candidate"]["missing_measurements"], 1)
        self.assertEqual(operations["baseline"]["latency_ms"]["p95"], 820)
        self.assertGreater(operations["candidate"]["cost_total"], 0)
        self.assertEqual(operations["candidate"]["cost_missing"], 0)
        self.assertEqual(nearest_rank([10, 20, 30, 40, 50], 95), 50)

    def test_fixture_schema_rejects_duplicate_ids(self):
        payload = json.loads((ROOT / "guided_fixture.json").read_text(encoding="utf-8"))
        payload["traces"].append(dict(payload["traces"][0]))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_fixture(path)


if __name__ == "__main__":
    unittest.main()
