import csv
import json
import tempfile
import unittest
from pathlib import Path

from long_context_memory_eval import (
    build_context,
    evaluate,
    normalize,
    write_outputs,
)


class LongContextMemoryEvaluationTests(unittest.TestCase):
    def test_context_positions_are_controlled(self):
        context = build_context("TARGET", ["d1", "d2"], 12, "centre")
        self.assertEqual(context["paragraphs"], 12)
        self.assertEqual(context["target_index"], 6)
        self.assertEqual(context["text"].split("\n\n")[6], "TARGET")

    def test_normalization_is_deterministic(self):
        self.assertEqual(normalize("  Thirty DAYS, from purchase! "), "thirty days from purchase")

    def test_report_keeps_dimensions_and_denominators_separate(self):
        report = evaluate()
        self.assertTrue(report["offline_fixture_only"])
        self.assertEqual(report["metrics"]["position"]["overall"]["planned"], 5)
        self.assertEqual(report["metrics"]["context_length"]["overall"]["planned"], 4)
        self.assertEqual(report["metrics"]["memory"]["overall"]["planned"], 5)
        self.assertEqual(report["metrics"]["conflict"]["overall"]["planned"], 5)
        self.assertEqual(report["metrics"]["position"]["by_slice"]["centre"]["normalized_pass"], 0)
        self.assertEqual(report["metrics"]["context_length"]["by_slice"]["short"]["normalized_pass"], 1)

    def test_failure_categories_are_visible(self):
        report = evaluate()
        context_cases = {row["id"]: row for row in report["cases"]}
        self.assertTrue(context_cases["POS-CENTRE"]["fabricated"])
        self.assertTrue(context_cases["LEN-LONG"]["unsupported"])
        self.assertTrue(context_cases["LEN-VERY-LONG"]["fabricated"])
        self.assertEqual(
            report["metrics"]["conflict"]["overall"]["unsupported_fabrication_rate"],
            0.0,
        )

    def test_json_and_csv_exports_are_replayable(self):
        report = evaluate()
        with tempfile.TemporaryDirectory() as directory:
            json_path = Path(directory) / "report.json"
            csv_path = Path(directory) / "cases.csv"
            write_outputs(report, json_path, csv_path)
            loaded = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["dataset_id"], report["dataset_id"])
            with csv_path.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), len(report["cases"]))
            self.assertIn("normalized_pass", rows[0])


if __name__ == "__main__":
    unittest.main()
