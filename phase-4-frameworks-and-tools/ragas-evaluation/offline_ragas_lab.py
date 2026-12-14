"""Fixture-first RAGAS lesson runner.

The offline mode is a transparent teaching simulation. It is not RAGAS
execution and must never be presented as a live model result.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).parent
DEFAULT_CASES = ROOT / "offline_cases.json"
DEFAULT_JSON = ROOT / "results" / "offline_ragas_results.json"
DEFAULT_HTML = ROOT / "results" / "offline_ragas_report.html"
DEFAULT_TERMINAL = ROOT / "results" / "offline_terminal_output.txt"

METRICS = (
    "context_precision_without_reference",
    "faithfulness",
    "answer_relevancy",
    "context_recall_reference",
)


def load_cases(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a non-empty list")
    seen: set[str] = set()
    for case in cases:
        required = {"case_id", "question", "generated_answer", "retrieved_contexts", "claims"}
        missing = required - case.keys()
        if missing:
            raise ValueError(f"{case.get('case_id', '<unknown>')} missing {sorted(missing)}")
        if case["case_id"] in seen:
            raise ValueError(f"duplicate case_id: {case['case_id']}")
        seen.add(case["case_id"])
        if not isinstance(case["retrieved_contexts"], list):
            raise ValueError(f"{case['case_id']} retrieved_contexts must be a list")
        context_ids = [row.get("context_id") for row in case["retrieved_contexts"]]
        if any(not isinstance(value, str) for value in context_ids):
            raise ValueError(f"{case['case_id']} has an invalid context_id")
        if len(context_ids) != len(set(context_ids)):
            raise ValueError(f"{case['case_id']} has duplicate retrieved context IDs")
        if not isinstance(case["claims"], list):
            raise ValueError(f"{case['case_id']} claims must be a list")
    return payload


def result(case_id: str, metric: str, status: str, score: float | None, reason: str, source: str) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "metric": metric,
        "status": status,
        "score": score,
        "reason": reason,
        "source": source,
    }


def score_case(case: dict[str, Any]) -> list[dict[str, Any]]:
    case_id = case["case_id"]
    source = "offline-simulated-precomputed"
    retrieved = case["retrieved_contexts"]
    retrieved_ids = [item["context_id"] for item in retrieved]
    relevant_ids = set(case.get("relevant_context_ids", []))
    rows: list[dict[str, Any]] = []

    if retrieved:
        hits = len(set(retrieved_ids) & relevant_ids)
        rows.append(result(
            case_id, "context_precision_without_reference", "OK",
            round(hits / len(retrieved), 3),
            f"{hits} of {len(retrieved)} retrieved contexts are labeled relevant",
            source,
        ))
    else:
        rows.append(result(
            case_id, "context_precision_without_reference", "NOT_APPLICABLE", None,
            "no retrieved contexts to rank", source,
        ))

    claims = case["claims"]
    if claims:
        supported = sum(bool(claim.get("supported")) for claim in claims)
        rows.append(result(
            case_id, "faithfulness", "OK",
            round(supported / len(claims), 3),
            f"{supported} of {len(claims)} fixture claims are supported",
            source,
        ))
    else:
        rows.append(result(
            case_id, "faithfulness", "NOT_APPLICABLE", None,
            "answer contains no factual claims to check", source,
        ))

    errors = case.get("offline_metric_errors", {})
    if "answer_relevancy" in errors:
        rows.append(result(
            case_id, "answer_relevancy", "ERROR", None,
            errors["answer_relevancy"], source,
        ))
    else:
        rows.append(result(
            case_id, "answer_relevancy", "OK",
            float(case["offline_answer_relevancy"]),
            "reviewed fixture score; not a live embedding or judge score",
            source,
        ))

    reference = case.get("reference_answer")
    if reference is None:
        rows.append(result(
            case_id, "context_recall_reference", "SKIPPED", None,
            "reference_answer is missing", source,
        ))
    else:
        hits = len(set(retrieved_ids) & relevant_ids)
        denominator = len(relevant_ids)
        rows.append(result(
            case_id, "context_recall_reference", "OK",
            round(hits / denominator, 3) if denominator else None,
            f"{hits} of {denominator} reviewed relevant context IDs were retrieved",
            source,
        ))
    return rows


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for metric in METRICS:
        metric_rows = [row for row in rows if row["metric"] == metric]
        valid = [row["score"] for row in metric_rows if row["status"] == "OK" and row["score"] is not None]
        output[metric] = {
            "planned": len(metric_rows),
            "ok": sum(row["status"] == "OK" for row in metric_rows),
            "error": sum(row["status"] == "ERROR" for row in metric_rows),
            "skipped": sum(row["status"] == "SKIPPED" for row in metric_rows),
            "not_applicable": sum(row["status"] == "NOT_APPLICABLE" for row in metric_rows),
            "valid_denominator": len(valid),
            "mean_valid_score": round(mean(valid), 3) if valid else None,
        }
    return output


def evaluate(cases_path: Path) -> dict[str, Any]:
    payload = load_cases(cases_path)
    rows = [row for case in payload["cases"] for row in score_case(case)]
    return {
        "dataset_id": payload["dataset_id"],
        "mode": "offline_simulation",
        "simulated": True,
        "ragas_executed": False,
        "ragas_version": None,
        "judge_model": None,
        "embedding_model": None,
        "case_count": len(payload["cases"]),
        "metric_variants": payload.get("metric_variants", {}),
        "status_definition": {
            "OK": "finite score was available in the fixture",
            "ERROR": "the fixture records an execution failure; no score is substituted",
            "SKIPPED": "metric prerequisites were absent",
            "NOT_APPLICABLE": "the metric has no meaningful unit for this case",
        },
        "metrics": aggregate(rows),
        "results": rows,
    }


def pct(value: float | None) -> str:
    return "-" if value is None else f"{value:.1%}"


def terminal_lines(report: dict[str, Any]) -> list[str]:
    lines = [
        "RAGAS LESSON LAB",
        f"MODE: OFFLINE SIMULATION (RAGAS EXECUTED: {report['ragas_executed']})",
        f"DATASET: {report['dataset_id']} ({report['case_count']} cases)",
    ]
    for metric, values in report["metrics"].items():
        lines.append(
            f"{metric}: OK {values['ok']}/{values['planned']} "
            f"mean={pct(values['mean_valid_score'])} "
            f"ERROR={values['error']} SKIPPED={values['skipped']} "
            f"N/A={values['not_applicable']}"
        )
    errors = [row for row in report["results"] if row["status"] == "ERROR"]
    lines.append(f"ERROR ROWS: {len(errors)} (not converted to zero)")
    lines.append("OVERALL SCORE: not calculated; metrics answer different questions")
    return lines


def make_html(report: dict[str, Any]) -> str:
    def esc(value: Any) -> str:
        return html.escape(str(value))

    summary_rows = "".join(
        f"<tr><td><code>{esc(metric)}</code></td><td>{v['planned']}</td>"
        f"<td class='ok'>{v['ok']}</td><td>{pct(v['mean_valid_score'])}</td>"
        f"<td class='error'>{v['error']}</td><td>{v['skipped']}</td>"
        f"<td>{v['not_applicable']}</td></tr>"
        for metric, v in report["metrics"].items()
    )
    case_rows = "".join(
        f"<tr><td><code>{esc(row['case_id'])}</code></td><td>{esc(row['metric'])}</td>"
        f"<td class='{row['status'].lower()}'>{esc(row['status'])}</td>"
        f"<td>{esc(pct(row['score']))}</td><td>{esc(row['reason'])}</td></tr>"
        for row in report["results"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Offline RAGAS Lesson Report</title>
<style>
:root {{ --bg:#0d0d0f; --surface:#141417; --surface2:#1c1c21; --border:#2a2a32;
--accent:#7c6af7; --accent2:#f7a06a; --text:#e8e8f0; --muted:#9a9ab0;
--success:#6af7a0; --danger:#f76a6a; }}
* {{ box-sizing:border-box; }} body {{ margin:0; padding:42px 6vw; background:var(--bg);
color:var(--text); font:15px/1.65 Georgia,serif; }} main {{ max-width:1200px; margin:auto; }}
h1,h2 {{ font-family:Georgia,serif; }} h1 {{ font-size:38px; color:var(--text); }}
h2 {{ border-bottom:1px solid var(--border); padding-bottom:8px; margin-top:38px; }}
p,td {{ color:#c7c7d8; }} code,th {{ font:12px/1.4 monospace; }} code {{ color:var(--accent2); }}
.banner {{ border:1px solid var(--accent2); border-left:4px solid var(--accent2);
background:#1a1a10; padding:15px 18px; border-radius:8px; }}
table {{ width:100%; border-collapse:collapse; margin:16px 0 25px; }}
th,td {{ border:1px solid var(--border); padding:10px 12px; text-align:left; vertical-align:top; }}
th {{ background:var(--surface2); color:var(--muted); text-transform:uppercase; letter-spacing:1px; }}
td {{ background:var(--surface); }} .ok {{ color:var(--success); }} .error {{ color:var(--danger); }}
.skipped,.not_applicable {{ color:var(--accent2); }} footer {{ color:var(--muted); margin-top:50px; }}
</style></head>
<body><main>
<p><code>TEST 10 / FRAMEWORKS &amp; TOOLS</code></p>
<h1>Offline RAGAS lesson report</h1>
<div class="banner"><strong>SIMULATED FIXTURE OUTPUT.</strong> This report did not execute RAGAS,
an LLM judge or an embedding model. It validates the dataset mapping, result schema,
status handling and interpretation workflow.</div>
<p>Dataset: <code>{esc(report['dataset_id'])}</code> |
Cases: {report['case_count']} | RAGAS executed: {report['ragas_executed']}</p>
<h2>Metric summary</h2>
<table><thead><tr><th>Metric</th><th>Planned</th><th>OK</th><th>Mean valid score</th>
<th>Errors</th><th>Skipped</th><th>N/A</th></tr></thead><tbody>{summary_rows}</tbody></table>
<p>There is intentionally no overall score (not calculated). Context precision, faithfulness,
answer relevancy and reference recall measure different failure modes.</p>
<h2>Per-case results</h2>
<table><thead><tr><th>Case</th><th>Metric</th><th>Status</th><th>Score</th><th>Reason</th>
</tr></thead><tbody>{case_rows}</tbody></table>
<h2>Status rules</h2>
<p><strong>OK</strong> means a finite fixture score exists. <strong>ERROR</strong> means
the evaluation failed and has no numeric score. <strong>SKIPPED</strong> means a
metric prerequisite, such as a reference answer, is absent. <strong>N/A</strong>
means the metric has no meaningful unit, such as faithfulness for an answer with
no factual claims.</p>
<footer>northstar-ragas-offline-v1 · standard-library teaching artifact · not a live RAGAS result</footer>
</main></body></html>"""


def write_report(report: dict[str, Any], json_path: Path, html_path: Path, terminal_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    html_path.write_text(make_html(report), encoding="utf-8")
    terminal_path.write_text("\n".join(terminal_lines(report)) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--html-output", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--terminal-output", type=Path, default=DEFAULT_TERMINAL)
    args = parser.parse_args()
    report = evaluate(args.cases)
    write_report(report, args.json_output, args.html_output, args.terminal_output)
    print("\n".join(terminal_lines(report)))


if __name__ == "__main__":
    main()
