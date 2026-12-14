import json
import tempfile
import unittest
from pathlib import Path

from offline_ragas_lab import evaluate, load_cases, make_html


ROOT = Path(__file__).parent


class OfflineRagasLabTests(unittest.TestCase):
    def test_base_fixture_has_stable_cases_and_four_metrics(self):
        report = evaluate(ROOT / "offline_cases.json")
        self.assertEqual(report["case_count"], 7)
        self.assertFalse(report["ragas_executed"])
        self.assertEqual(len(report["results"]), 28)
        self.assertEqual(report["metrics"]["faithfulness"]["not_applicable"], 2)
        self.assertEqual(report["metrics"]["answer_relevancy"]["error"], 1)
        self.assertEqual(report["metrics"]["context_recall_reference"]["skipped"], 1)

    def test_error_and_missing_scores_are_not_zero(self):
        report = evaluate(ROOT / "offline_cases.json")
        error_rows = [
            row for row in report["results"]
            if row["status"] == "ERROR"
        ]
        skipped_rows = [
            row for row in report["results"]
            if row["status"] == "SKIPPED"
        ]
        self.assertEqual(len(error_rows), 1)
        self.assertIsNone(error_rows[0]["score"])
        self.assertEqual(len(skipped_rows), 1)
        self.assertIsNone(skipped_rows[0]["score"])

    def test_independent_dataset_is_separate_and_reproducible(self):
        report = evaluate(ROOT / "independent_cases.json")
        self.assertEqual(report["dataset_id"], "northstar-ragas-independent-v1")
        self.assertEqual(report["case_count"], 3)
        self.assertEqual(
            report["metrics"]["context_precision_without_reference"]["mean_valid_score"],
            0.5,
        )

    def test_schema_rejects_duplicate_case_ids(self):
        payload = json.loads((ROOT / "offline_cases.json").read_text(encoding="utf-8"))
        payload["cases"].append(dict(payload["cases"][0]))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate case_id"):
                load_cases(path)

    def test_html_declares_simulation_and_statuses(self):
        report = evaluate(ROOT / "offline_cases.json")
        output = make_html(report)
        self.assertIn("SIMULATED FIXTURE OUTPUT", output)
        self.assertIn("ERROR", output)
        self.assertIn("SKIPPED", output)
        self.assertIn("not calculated", output)


if __name__ == "__main__":
    unittest.main()
