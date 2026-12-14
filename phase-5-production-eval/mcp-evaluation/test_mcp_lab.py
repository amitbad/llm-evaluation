import json
import tempfile
import unittest
from pathlib import Path

from mcp_lab import MockMCPClient, MockMCPServer, evaluate, load_cases, tool_specs, validate_schema


ROOT = Path(__file__).parent


class MCPLabTests(unittest.TestCase):
    def test_fixture_has_stable_cases_and_separate_dimensions(self):
        report = evaluate(ROOT / "mcp_cases.json")
        self.assertEqual(report["case_count"], 31)
        self.assertFalse(report["mcp_sdk_executed"])
        self.assertEqual(set(report["by_dimension"]), {"agent", "discovery", "error", "invocation", "schema", "security"})
        self.assertGreater(report["counts"]["PASS"], 0)
        self.assertGreater(report["counts"]["FAIL"], 0)
        self.assertGreater(report["counts"]["ERROR"], 0)

    def test_schema_rejects_missing_wrong_enum_and_extra(self):
        schema = next(item["inputSchema"] for item in tool_specs() if item["name"] == "support.ticket.create")
        for args in ({}, {"account_id": "A1023", "category": "bad", "summary": "x"}, {"account_id": "A1023", "category": "billing", "summary": "x", "extra": 1}):
            with self.assertRaisesRegex(Exception, "INVALID_PARAMS|missing|required|enum|unexpected"):
                validate_schema(schema, args)

    def test_retry_is_bounded_and_recovers(self):
        server = MockMCPServer({"fault_sequence": ["TIMEOUT", "OK"]})
        client = MockMCPClient(server, max_retries=1)
        client.connect()
        _, retries = client.call("account.lookup", {"account_id": "A1023"})
        self.assertEqual(retries, 1)

    def test_infrastructure_error_is_not_quality_fail(self):
        report = evaluate(ROOT / "mcp_cases.json")
        errors = [row for row in report["results"] if row["status"] == "ERROR"]
        self.assertTrue(errors)
        self.assertTrue(all(row["failure_class"] == "infrastructure" for row in errors))
        self.assertNotIn(errors[0]["case_id"], report["quality_failures"])
        self.assertIn(errors[0]["case_id"], report["release_blocking_findings"])

    def test_independent_fixture_and_duplicate_validation(self):
        report = evaluate(ROOT / "independent_cases.json")
        self.assertEqual(report["case_count"], 6)
        payload = json.loads((ROOT / "mcp_cases.json").read_text(encoding="utf-8"))
        payload["cases"].append(dict(payload["cases"][0]))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_cases(path)


if __name__ == "__main__":
    unittest.main()
