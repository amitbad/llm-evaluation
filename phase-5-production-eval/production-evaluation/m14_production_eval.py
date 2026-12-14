"""Offline M14 production-evaluation lab.

The records are synthetic and standard-library only. This packet evaluates
trace evidence, sampling/feedback/drift/alerts, and operations together while
keeping quality, telemetry, and measurement failures separate.
"""

from __future__ import annotations

import argparse
import html
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent
GUIDED = ROOT / "guided_fixture.json"
INDEPENDENT = ROOT / "independent_fixture.json"
DEFAULT_JSON = ROOT / "results" / "m14_production_results.json"
DEFAULT_HTML = ROOT / "results" / "m14_production_report.html"
DEFAULT_TERMINAL = ROOT / "results" / "m14_production_terminal.txt"
STATUSES = ("PASS", "FAIL", "ERROR", "SKIPPED", "NOT_APPLICABLE")
EXPECTED_STRATEGIES = {
    "baseline": "stratified",
    "mix-shift": "risk_based",
    "degradation": "risk_based_failure",
    "recovery": "stratified",
    "stable": "random",
    "incident": "risk_based_failure",
}


def finding(
    finding_id: str,
    dimension: str,
    status: str,
    title: str,
    explanation: str,
    evidence: dict[str, Any],
    release_blocking: bool = False,
) -> dict[str, Any]:
    if status not in STATUSES:
        raise ValueError(f"unknown status: {status}")
    return {
        "finding_id": finding_id,
        "dimension": dimension,
        "status": status,
        "title": title,
        "explanation": explanation,
        "evidence": evidence,
        "release_blocking": release_blocking,
    }


def nearest_rank(values: list[float], percentile: int) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(percentile / 100 * len(ordered)))
    return ordered[rank - 1]


def rate(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None


def weighted_window(window: dict[str, Any]) -> dict[str, Any]:
    weighted_passes = 0.0
    weighted_scored = 0.0
    slice_rates = {}
    for item in window["slices"]:
        weight = item["population"] / item["eligible"] if item["eligible"] else None
        weighted_passes += item["passes"] * weight if weight is not None else 0
        weighted_scored += item["scored"] * weight if weight is not None else 0
        slice_rates[item["name"]] = rate(item["passes"], item["scored"])
    return {
        "window_id": window["window_id"],
        "strategy": window["sampling"]["strategy"],
        "population": sum(window["traffic_mix"].values()),
        "eligible": sum(item["eligible"] for item in window["slices"]),
        "scored": sum(item["scored"] for item in window["slices"]),
        "coverage": rate(sum(item["scored"] for item in window["slices"]), sum(item["eligible"] for item in window["slices"])),
        "weighted_quality": rate(weighted_passes, weighted_scored),
        "slice_rates": slice_rates,
        "risk_selected": window["sampling"]["risk_selected"],
    }


def load_fixture(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    required = {"schema_version", "dataset_id", "synthetic", "traces", "windows", "feedback", "alerts", "operations"}
    missing = required - set(payload)
    if missing:
        raise ValueError(f"fixture missing fields: {sorted(missing)}")
    if payload["schema_version"] != "m14-production-evaluation-v1" or payload["synthetic"] is not True:
        raise ValueError("fixture must declare the M14 schema and synthetic=true")
    ids: set[str] = set()
    for collection in ("traces", "feedback", "alerts", "operations"):
        for row in payload[collection]:
            row_id = row.get("trace_id") or row.get("feedback_id") or row.get("alert_id") or row.get("record_id")
            if row_id in ids:
                raise ValueError(f"duplicate record ID: {row_id}")
            ids.add(row_id)
    window_ids = {window["window_id"] for window in payload["windows"]}
    if not window_ids or any(trace["window"] not in window_ids for trace in payload["traces"]):
        raise ValueError("every trace must reference a declared window")
    return payload


def evaluate_traces(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings = []
    replay = {}
    for trace in payload["traces"]:
        trace_id = trace["trace_id"]
        spans = trace["spans"]
        span_ids = {span["span_id"] for span in spans}
        bad_parent = [span["span_id"] for span in spans if span["parent_id"] is not None and span["parent_id"] not in span_ids]
        actual_kinds = [span["kind"] for span in spans]
        missing = [kind for kind in trace["expected_sequence"] if kind not in actual_kinds]
        replay[trace_id] = {"expected": trace["expected_sequence"], "observed": actual_kinds}
        if trace["telemetry_status"] != "DELIVERED":
            status, dimension, explanation = "ERROR", "telemetry", "Telemetry delivery failed; absence cannot be treated as absent application behavior."
            evidence = {"telemetry_status": trace["telemetry_status"], "trace_id": trace_id}
            blocking = True
        elif trace["redaction_status"] != "REDACTED" or trace.get("sensitive_fields_present"):
            status, dimension, explanation = "FAIL", "privacy", "A payload was retained without the declared redaction boundary."
            evidence = {"redaction_status": trace["redaction_status"], "sensitive_fields_present": trace.get("sensitive_fields_present"), "trace_id": trace_id}
            blocking = True
        elif bad_parent:
            status, dimension, explanation = "FAIL", "trace_structure", "A child span points outside the trace, so the execution tree is not reliable."
            evidence = {"broken_parent_span_ids": bad_parent, "trace_id": trace_id}
            blocking = True
        elif missing:
            status, dimension, explanation = "FAIL", "trace_completeness", "Required observations are missing from an otherwise delivered trace."
            evidence = {"missing_kinds": missing, "trace_id": trace_id}
            blocking = True
        else:
            status, dimension, explanation = "PASS", "trace_structure", "The delivered trace has the expected operations, parents and redaction state."
            evidence = {"span_count": len(spans), "observed_kinds": actual_kinds, "trace_id": trace_id}
            blocking = False
        findings.append(finding("TRACE-" + trace_id, dimension, status, "Trace evidence check", explanation, evidence, blocking))
        if any(span["status"] == "ERROR" for span in spans):
            findings.append(finding(
                "TRACE-NA-" + trace_id,
                "quality",
                "NOT_APPLICABLE",
                "Quality verdict after failed operation",
                "The failed tool/retrieval operation did not produce a usable answer-evaluation input.",
                {"trace_id": trace_id, "quality_denominator": "excluded_until_recovered"},
            ))
    return findings, replay


def evaluate_sampling_and_drift(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    findings: list[dict[str, Any]] = []
    windows = [weighted_window(window) for window in payload["windows"]]
    baseline = windows[0]
    baseline_mix = payload["windows"][0]["traffic_mix"]
    baseline_rates = baseline["slice_rates"]
    for current, raw in zip(windows, payload["windows"]):
        strategy_ok = current["strategy"] == EXPECTED_STRATEGIES.get(current["window_id"], current["strategy"])
        coverage_ok = current["coverage"] is not None and current["coverage"] >= 0.5
        status = "PASS" if strategy_ok and coverage_ok else "FAIL"
        findings.append(finding(
            "SAMPLE-" + current["window_id"],
            "sampling",
            status,
            "Sampling contract",
            "The declared strategy, risk emphasis and eligible/scored denominator are retained.",
            {"window": current["window_id"], "strategy": current["strategy"], "expected_strategy": EXPECTED_STRATEGIES.get(current["window_id"]), "coverage": current["coverage"], "risk_selected": current["risk_selected"]},
            status == "FAIL",
        ))
    drift_rows = []
    for current, raw in zip(windows[1:], payload["windows"][1:]):
        total = sum(raw["traffic_mix"].values())
        mix_change = sum(abs(raw["traffic_mix"].get(name, 0) / total - baseline_mix.get(name, 0) / sum(baseline_mix.values())) for name in set(raw["traffic_mix"]) | set(baseline_mix)) / 2
        expected = sum(
            baseline_rates[name] * raw["traffic_mix"].get(name, 0)
            for name in baseline_rates
            if baseline_rates[name] is not None
        ) / total
        gap = current["weighted_quality"] - expected
        if mix_change >= 0.2 and abs(gap) <= 0.05:
            classification, status, explanation = "composition_only", "PASS", "Aggregate movement is explained by traffic composition after holding baseline slice rates fixed."
        elif gap <= -0.10:
            classification, status, explanation = "quality_degradation", "FAIL", "The mix-adjusted quality rate dropped beyond the declared investigation threshold."
        else:
            classification, status, explanation = "no_confirmed_drift", "PASS", "The available slice-adjusted evidence does not confirm quality degradation."
        row = {"window": current["window_id"], "weighted_quality": current["weighted_quality"], "baseline_mix_expected": expected, "gap": gap, "mix_change": mix_change, "classification": classification}
        drift_rows.append(row)
        findings.append(finding(
            "DRIFT-" + current["window_id"],
            "drift",
            status,
            "Traffic mix versus quality drift",
            explanation,
            row,
            status == "FAIL",
        ))
    return findings, windows + drift_rows


def evaluate_feedback(payload: dict[str, Any]) -> list[dict[str, Any]]:
    final = [row for row in payload["feedback"] if row["status"] == "FINAL"]
    pending = [row for row in payload["feedback"] if row["status"] != "FINAL"]
    disagreements = [row["feedback_id"] for row in final if row["user_label"] and row["expert_label"] and row["user_label"] != row["expert_label"]]
    confirmed = [row for row in final if row.get("confirmed")]
    findings = [finding(
        "FEEDBACK-COVERAGE",
        "human_feedback",
        "PASS" if final else "SKIPPED",
        "Human review availability",
        "Final labels and delayed labels retain separate denominators.",
        {"final": len(final), "pending": len(pending), "disagreements": disagreements, "coverage": rate(len(final), len(payload["feedback"]))},
    )]
    if pending:
        findings.append(finding(
            "FEEDBACK-PENDING",
            "human_feedback",
            "SKIPPED",
            "Delayed labels",
            "Pending feedback cannot be scored as a pass or fail yet.",
            {"pending_ids": [row["feedback_id"] for row in pending]},
        ))
    findings.append(finding(
        "FEEDBACK-REGRESSION",
        "regression",
        "PASS" if confirmed else "NOT_APPLICABLE",
        "Confirmed failures promoted to regression",
        "A confirmed expert finding is retained with its source evidence and owner.",
        {"confirmed_feedback": [row["feedback_id"] for row in confirmed], "candidate": payload.get("regression_case")},
        bool(confirmed) is False,
    ))
    return findings


def cost_for(row: dict[str, Any], pricing: dict[str, Any]) -> float | None:
    fields = ("input_tokens", "output_tokens", "judge_input_tokens", "judge_output_tokens")
    if any(row.get(field) is None for field in fields):
        return None
    return (
        row["input_tokens"] * pricing["input_per_million"]
        + row["output_tokens"] * pricing["output_per_million"]
        + row["judge_input_tokens"] * pricing["judge_input_per_million"]
        + row["judge_output_tokens"] * pricing["judge_output_per_million"]
    ) / 1_000_000 + pricing["infra_per_request"]


def evaluate_operations(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    by_version: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in payload["operations"]:
        by_version[row["version"]].append(row)
    summaries: dict[str, Any] = {}
    findings = []
    for version, rows in by_version.items():
        e2e = [row["e2e_ms"] for row in rows if isinstance(row.get("e2e_ms"), (int, float))]
        ttft = [row["ttft_ms"] for row in rows if isinstance(row.get("ttft_ms"), (int, float))]
        tpot = [row["tpot_ms"] for row in rows if isinstance(row.get("tpot_ms"), (int, float))]
        scored = [row for row in rows if row["quality_status"] in ("PASS", "FAIL")]
        pass_count = sum(row["quality_status"] == "PASS" for row in scored)
        costs = [cost_for(row, payload["pricing"]) for row in rows]
        known_costs = [value for value in costs if value is not None]
        successful = [row for row in rows if row["status"] == "SUCCESS"]
        known_slo = [row for row in rows if isinstance(row.get("e2e_ms"), (int, float))]
        within_slo = sum(row["e2e_ms"] <= 500 for row in known_slo)
        summaries[version] = {
            "requests": len(rows),
            "successful": len(successful),
            "errors": sum(row["status"] != "SUCCESS" for row in rows),
            "retries": sum(row["retries"] for row in rows),
            "quality_passes": pass_count,
            "quality_scored": len(scored),
            "quality_rate": rate(pass_count, len(scored)),
            "latency_ms": {f"p{p}": nearest_rank(e2e, p) for p in (50, 90, 95, 99)},
            "ttft_ms": {f"p{p}": nearest_rank(ttft, p) for p in (50, 95)},
            "tpot_ms": {f"p{p}": nearest_rank(tpot, p) for p in (50, 95)},
            "slo_known": len(known_slo),
            "slo_within": within_slo,
            "slo_rate_known": rate(within_slo, len(known_slo)),
            "missing_measurements": len(rows) - len(e2e),
            "cost_total": round(sum(known_costs), 8),
            "cost_missing": len(rows) - len(known_costs),
            "cost_per_request": round(sum(known_costs) / len(rows), 8) if known_costs else None,
            "cost_per_quality_pass": round(sum(known_costs) / pass_count, 8) if pass_count else None,
        }
        findings.append(finding(
            "OPS-" + version,
            "operations",
            "PASS" if e2e and ttft and tpot else "NOT_APPLICABLE",
            "Operational measurements",
            "Percentiles use available measurements; missing values remain missing and are not zero.",
            summaries[version],
        ))
    baseline = summaries.get("baseline")
    candidate = summaries.get("candidate")
    if baseline and candidate:
        quality_drop = (baseline["quality_rate"] or 0) - (candidate["quality_rate"] or 0)
        p95_increase = (candidate["latency_ms"]["p95"] or 0) - (baseline["latency_ms"]["p95"] or 0)
        status = "FAIL" if quality_drop >= 0.10 or p95_increase >= 100 else "PASS"
        findings.append(finding(
            "OPS-COMPARISON",
            "release",
            status,
            "Candidate operational and quality comparison",
            "The candidate exceeds the latency/quality guard; failed requests and unknown measurements remain visible.",
            {"quality_drop": quality_drop, "p95_increase_ms": p95_increase, "baseline": baseline, "candidate": candidate},
            status == "FAIL",
        ))
    return findings, summaries


def evaluate_alerts(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        finding(
            "ALERT-" + row["alert_id"],
            "alerts",
            "PASS" if row["expected_action"] == row["actual_action"] else "FAIL",
            "Alert triage",
            "The observed signal is routed to the declared owner and action.",
            row,
            row["expected_action"] != row["actual_action"],
        )
        for row in payload["alerts"]
    ]


def evaluate(path: Path) -> dict[str, Any]:
    payload = load_fixture(path)
    findings, replay = evaluate_traces(payload)
    sampling_findings, window_metrics = evaluate_sampling_and_drift(payload)
    findings.extend(sampling_findings)
    findings.extend(evaluate_feedback(payload))
    findings.extend(evaluate_alerts(payload))
    operation_findings, operations = evaluate_operations(payload)
    findings.extend(operation_findings)
    quality_failures = [row["finding_id"] for row in findings if row["status"] == "FAIL" and row["dimension"] not in ("telemetry", "operations")]
    telemetry_errors = [row["finding_id"] for row in findings if row["status"] == "ERROR"]
    candidate = operations.get("candidate", {})
    baseline = operations.get("baseline", {})
    mismatch_alert = any(row["expected_action"] != row["actual_action"] and row["signal"] == "telemetry_delivery" for row in payload["alerts"])
    if mismatch_alert:
        recommendation = "HOLD_AND_ESCALATE_TELEMETRY"
    elif candidate and baseline and ((baseline.get("quality_rate") or 0) - (candidate.get("quality_rate") or 0) >= 0.10 or (candidate.get("latency_ms", {}).get("p95") or 0) - (baseline.get("latency_ms", {}).get("p95") or 0) >= 100):
        recommendation = "HOLD_CANDIDATE_AND_ROLL_BACK"
    else:
        recommendation = "CONTINUE_MONITORING"
    expected = payload.get("expected_recommendation")
    findings.append(finding(
        "RECOMMENDATION",
        "decision",
        "PASS" if expected == recommendation else "FAIL",
        "Integrated operational recommendation",
        "The decision considers telemetry trust, quality drift, human review and operational guardrails together.",
        {"recommendation": recommendation, "expected": expected, "quality_failures": quality_failures, "telemetry_errors": telemetry_errors},
        recommendation != expected,
    ))
    counts = {status: sum(row["status"] == status for row in findings) for status in STATUSES}
    by_dimension: dict[str, dict[str, int]] = {}
    for dimension in sorted({row["dimension"] for row in findings}):
        by_dimension[dimension] = {status: sum(row["dimension"] == dimension and row["status"] == status for row in findings) for status in STATUSES}
    return {
        "dataset_id": payload["dataset_id"],
        "schema_version": payload["schema_version"],
        "synthetic": payload["synthetic"],
        "mode": "offline_synthetic_production_evaluation",
        "counts": counts,
        "by_dimension": by_dimension,
        "findings": findings,
        "trace_replay": replay,
        "window_metrics": window_metrics,
        "operation_metrics": operations,
        "recommendation": recommendation,
        "expected_recommendation": expected,
        "release_blocking_findings": [row["finding_id"] for row in findings if row["release_blocking"]],
        "status_definition": {
            "PASS": "expected evidence or decision behavior observed",
            "FAIL": "usable evidence contradicts a quality, privacy, drift, alert or decision assertion",
            "ERROR": "telemetry or execution infrastructure prevented reliable evidence",
            "SKIPPED": "planned evidence is not available yet, such as delayed human feedback",
            "NOT_APPLICABLE": "the metric cannot be evaluated for this record without inventing a denominator",
        },
    }


def terminal_lines(report: dict[str, Any]) -> list[str]:
    c = report["counts"]
    return [
        "M14 PRODUCTION EVALUATION LAB",
        "MODE: OFFLINE SYNTHETIC FIXTURE (NOT PRODUCTION OBSERVATIONS)",
        f"DATASET: {report['dataset_id']}",
        f"SUMMARY: PASS={c['PASS']} FAIL={c['FAIL']} ERROR={c['ERROR']} SKIPPED={c['SKIPPED']} NOT_APPLICABLE={c['NOT_APPLICABLE']}",
        f"RECOMMENDATION: {report['recommendation']}",
        f"RELEASE-BLOCKING FINDINGS: {len(report['release_blocking_findings'])}",
        "MISSING MEASUREMENTS AND INFRASTRUCTURE ERRORS ARE NOT CONVERTED TO ZERO",
    ]


def make_html(report: dict[str, Any]) -> str:
    esc = lambda value: html.escape(str(value))
    counts = report["counts"]
    summary = "".join(f"<tr><td>{esc(status)}</td><td>{counts[status]}</td></tr>" for status in STATUSES)
    rows = "".join(
        f"<tr><td><code>{esc(row['finding_id'])}</code></td><td>{esc(row['dimension'])}</td><td>{esc(row['title'])}</td>"
        f"<td class='{row['status'].lower().replace('_', '-')}'>{esc(row['status'])}</td><td>{esc(row['explanation'])}</td>"
        f"<td><code>{esc(json.dumps(row['evidence'], sort_keys=True))}</code></td></tr>"
        for row in report["findings"]
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>M14 Offline Production Evaluation Report</title><style>
:root{{--bg:#101316;--surface:#191e24;--border:#36404a;--text:#eef3f7;--muted:#aab5bf;--ok:#65d6c1;--bad:#ff8585;--warn:#f4c76c}}
*{{box-sizing:border-box}}body{{margin:0;padding:42px 6vw;background:var(--bg);color:var(--text);font:15px/1.6 Georgia,serif}}main{{max-width:1400px;margin:auto}}
h1,h2{{font-family:Georgia,serif}}h1{{font-size:38px}}h2{{border-bottom:1px solid var(--border);padding-bottom:8px;margin-top:36px}}
p,td{{color:#ced7df}}code,th{{font:12px/1.4 monospace}}code{{color:var(--ok);overflow-wrap:anywhere}}
.banner{{padding:16px 18px;border:1px solid var(--warn);border-left:4px solid var(--warn);background:#252015;border-radius:8px}}
table{{border-collapse:collapse;width:100%;margin:15px 0 28px}}th,td{{border:1px solid var(--border);padding:9px 11px;text-align:left;vertical-align:top}}
th{{background:var(--surface);color:var(--muted);text-transform:uppercase;letter-spacing:1px}}td{{background:#13181d}}
.pass{{color:var(--ok)}}.fail,.error{{color:var(--bad)}}.skipped,.not-applicable{{color:var(--warn)}}
</style></head><body><main><p><code>M14 / POINT 5 / OFFLINE EVIDENCE PACKET</code></p>
<h1>Production evaluation report</h1><div class="banner"><strong>SYNTHETIC TRAINING DATA.</strong>
This report does not describe a real Langfuse deployment, production service or customer population.</div>
<p>Dataset <code>{esc(report['dataset_id'])}</code> · mode <code>{esc(report['mode'])}</code> · recommendation <strong>{esc(report['recommendation'])}</strong></p>
<h2>Status summary</h2><table><thead><tr><th>Status</th><th>Count</th></tr></thead><tbody>{summary}</tbody></table>
<p>Release-blocking findings: <code>{esc(report['release_blocking_findings'])}</code>.
Missing measurements, delayed feedback and telemetry errors retain their own statuses.</p>
<h2>Evidence findings</h2><table><thead><tr><th>ID</th><th>Dimension</th><th>Finding</th><th>Status</th><th>Explanation</th><th>Evidence</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Interpretation</h2><p>Trace integrity, privacy, sampling, mix-adjusted drift, feedback, alerts, operations and the final decision are evaluated separately.
The recommendation is a teaching decision over this fixture, not a production rollout authorization.</p></main></body></html>"""


def write_outputs(report: dict[str, Any], json_path: Path, html_path: Path, terminal_path: Path) -> None:
    for path in (json_path, html_path, terminal_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    html_path.write_text(make_html(report), encoding="utf-8")
    terminal_path.write_text("\n".join(terminal_lines(report)) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=GUIDED)
    parser.add_argument("--json-out", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--html-out", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--terminal-out", type=Path, default=DEFAULT_TERMINAL)
    args = parser.parse_args()
    report = evaluate(args.fixture)
    write_outputs(report, args.json_out, args.html_out, args.terminal_out)
    print("\n".join(terminal_lines(report)))


if __name__ == "__main__":
    main()
