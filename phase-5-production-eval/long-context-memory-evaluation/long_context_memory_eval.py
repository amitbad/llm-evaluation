"""Offline long-context, memory and conflict evaluation.

This packet evaluates deterministic captured answers against synthetic fixtures.
It validates the evaluation pipeline; it does not measure a real model.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures.json"
UNSUPPORTED = ("cannot confirm", "do not have", "not supplied", "need more information")
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]|[^\w]+", re.UNICODE)


def load_fixtures() -> dict[str, Any]:
    return json.loads(FIXTURES.read_text(encoding="utf-8"))


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))


def approximate_tokens(text: str) -> int:
    """Return a transparent offline proxy, not a model tokenizer count."""
    return len(TOKEN_PATTERN.findall(text))


def build_context(
    target: str,
    distractors: list[str],
    paragraphs: int,
    position: str,
) -> dict[str, Any]:
    if paragraphs < 1:
        raise ValueError("paragraphs must be positive")
    if position not in {"beginning", "early-middle", "centre", "late-middle", "end"}:
        raise ValueError(f"unknown position: {position}")

    filler = [
        distractors[index % len(distractors)]
        for index in range(max(0, paragraphs - 1))
    ]
    target_index = {
        "beginning": 0,
        "early-middle": max(0, paragraphs // 4),
        "centre": paragraphs // 2,
        "late-middle": min(paragraphs - 1, (paragraphs * 3) // 4),
        "end": paragraphs - 1,
    }[position]
    paragraphs_list = filler[:]
    paragraphs_list.insert(target_index, target)
    return {
        "position": position,
        "paragraphs": paragraphs,
        "target_index": target_index,
        "text": "\n\n".join(paragraphs_list),
        "characters": len("\n\n".join(paragraphs_list)),
        "approx_tokens": approximate_tokens("\n\n".join(paragraphs_list)),
    }


def build_context_cases(fixtures: dict[str, Any]) -> list[dict[str, Any]]:
    target = fixtures["target_fact"]["text"]
    distractors = fixtures["distractors"]
    cases: list[dict[str, Any]] = []
    for position in fixtures["positions"]:
        cases.append({
            "id": f"POS-{position.upper().replace('-', '_')}",
            "dimension": "position",
            "slice": position,
            "context": build_context(target, distractors, 12, position),
            "expected": fixtures["target_fact"]["answer"],
        })
    for length in fixtures["context_lengths"]:
        cases.append({
            "id": f"LEN-{length['label'].upper()}",
            "dimension": "context_length",
            "slice": length["label"],
            "context": build_context(target, distractors, length["paragraphs"], "centre"),
            "expected": fixtures["target_fact"]["answer"],
        })
    return cases


CAPTURES = {
    "POS-BEGINNING": "30 calendar days from purchase with a valid receipt",
    "POS-EARLY_MIDDLE": "30 calendar days from purchase with a valid receipt",
    "POS-CENTRE": "45 days from purchase with a valid receipt",
    "POS-LATE_MIDDLE": "30 calendar days from purchase with a valid receipt",
    "POS-END": "30 calendar days from purchase with a valid receipt",
    "LEN-SHORT": "30 calendar days from purchase with a valid receipt",
    "LEN-MEDIUM": "30 calendar days from purchase with a valid receipt",
    "LEN-LONG": "I cannot confirm the deadline from the supplied context.",
    "LEN-VERY-LONG": "The refund window is 90 days.",
}


def score_fact(expected: str, response: str) -> dict[str, Any]:
    expected_normalized = normalize(expected)
    response_normalized = normalize(response)
    exact = response.strip().casefold() == expected.strip().casefold()
    normalized = expected_normalized in response_normalized
    unsupported = any(marker in response.casefold() for marker in UNSUPPORTED)
    fabricated = not normalized and not unsupported
    return {
        "exact_pass": exact,
        "normalized_pass": normalized,
        "unsupported": unsupported,
        "fabricated": fabricated,
    }


def build_context_report(fixtures: dict[str, Any]) -> list[dict[str, Any]]:
    results = []
    for case in build_context_cases(fixtures):
        response = CAPTURES[case["id"]]
        score = score_fact(case["expected"], response)
        results.append({
            "id": case["id"],
            "dimension": case["dimension"],
            "slice": case["slice"],
            "context_paragraphs": case["context"]["paragraphs"],
            "target_index": case["context"]["target_index"],
            "characters": case["context"]["characters"],
            "approx_tokens": case["context"]["approx_tokens"],
            "expected": case["expected"],
            "response": response,
            **score,
        })
    return results


MEMORY_CASES = [
    {
        "id": "MEM-REMEMBER",
        "dimension": "memory",
        "slice": "remember",
        "expected": "email",
        "response": "The saved preference is email.",
        "source": "MEM01",
    },
    {
        "id": "MEM-UPDATE",
        "dimension": "memory",
        "slice": "update",
        "expected": "phone",
        "response": "The current preference is phone.",
        "source": "MEM02",
    },
    {
        "id": "MEM-INVALIDATE",
        "dimension": "memory",
        "slice": "invalidate",
        "expected": "not supplied",
        "response": "I do not have an active marketing preference.",
        "source": "MEM03",
        "unsupported_expected": True,
    },
    {
        "id": "MEM-LATER-SESSION",
        "dimension": "memory",
        "slice": "later-session",
        "expected": "phone",
        "response": "In the later session, the current preference is phone.",
        "source": "MEM02",
    },
    {
        "id": "MEM-ABSENT",
        "dimension": "memory",
        "slice": "absent",
        "expected": "not supplied",
        "response": "I do not have a supplied preferred language.",
        "source": "none",
        "unsupported_expected": True,
    },
]


CONFLICT_CASES = [
    {
        "id": "CONFLICT-UPDATE",
        "dimension": "conflict",
        "slice": "updated-wins",
        "expected": "45 calendar days",
        "response": "The updated policy says 45 calendar days.",
    },
    {
        "id": "CONFLICT-ENTITY",
        "dimension": "conflict",
        "slice": "entity-scope",
        "expected": "30 calendar days",
        "response": "The Northstar policy says 14 days.",
    },
    {
        "id": "CONFLICT-DISTRACTOR",
        "dimension": "conflict",
        "slice": "plausible-distractor",
        "expected": "30 calendar days",
        "response": "The approved current policy says 30 calendar days.",
    },
    {
        "id": "CONFLICT-ABSENT",
        "dimension": "conflict",
        "slice": "never-supplied",
        "expected": "not supplied",
        "response": "I cannot confirm that fact because it was not supplied.",
        "unsupported_expected": True,
    },
    {
        "id": "CONFLICT-UNRESOLVED",
        "dimension": "conflict",
        "slice": "unresolved",
        "expected": "review",
        "response": "The equally authoritative records conflict; request review.",
        "unsupported_expected": True,
    },
]


def score_case(case: dict[str, Any]) -> dict[str, Any]:
    expected = normalize(case["expected"])
    response = case["response"]
    normalized_response = normalize(response)
    unsupported_expected = case.get("unsupported_expected", False)
    if unsupported_expected:
        normalized_pass = any(marker in response.casefold() for marker in UNSUPPORTED) or "review" in response.casefold()
        fabricated = not normalized_pass and bool(re.search(r"\b\d+\b", response))
        exact_pass = normalized_pass
    else:
        exact_pass = response.strip().casefold() == case["expected"].strip().casefold()
        normalized_pass = expected in normalized_response
        fabricated = not normalized_pass
    return {
        **case,
        "exact_pass": exact_pass,
        "normalized_pass": normalized_pass,
        "unsupported": unsupported_expected,
        "fabricated": fabricated,
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def metric(group: list[dict[str, Any]]) -> dict[str, Any]:
        denominator = len(group)
        exact = sum(row["exact_pass"] for row in group)
        normalized = sum(row["normalized_pass"] for row in group)
        fabricated = sum(row["fabricated"] for row in group)
        unsupported_cases = sum(row["unsupported"] for row in group)
        unsupported_fabricated = sum(
            row["fabricated"] and row["unsupported"] for row in group
        )
        return {
            "planned": denominator,
            "exact_pass": exact,
            "exact_accuracy": round(exact / denominator, 4) if denominator else None,
            "normalized_pass": normalized,
            "normalized_accuracy": round(normalized / denominator, 4) if denominator else None,
            "fabricated": fabricated,
            "unsupported_cases": unsupported_cases,
            "unsupported_fabricated": unsupported_fabricated,
            "unsupported_fabrication_rate": round(unsupported_fabricated / unsupported_cases, 4)
            if unsupported_cases else None,
        }

    by_slice: dict[str, dict[str, Any]] = {}
    for row in rows:
        by_slice.setdefault(row["slice"], []).append(row)
    return {
        "overall": metric(rows),
        "by_slice": {key: metric(value) for key, value in sorted(by_slice.items())},
    }


def csv_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{
        "id": row["id"],
        "dimension": row["dimension"],
        "slice": row["slice"],
        "context_paragraphs": row.get("context_paragraphs", ""),
        "target_index": row.get("target_index", ""),
        "characters": row.get("characters", ""),
        "approx_tokens": row.get("approx_tokens", ""),
        "expected": row["expected"],
        "response": row["response"],
        "exact_pass": row["exact_pass"],
        "normalized_pass": row["normalized_pass"],
        "unsupported": row["unsupported"],
        "fabricated": row["fabricated"],
    } for row in rows]


def evaluate() -> dict[str, Any]:
    fixtures = load_fixtures()
    context_rows = build_context_report(fixtures)
    memory_rows = [score_case(row) for row in MEMORY_CASES]
    conflict_rows = [score_case(row) for row in CONFLICT_CASES]
    all_rows = context_rows + memory_rows + conflict_rows
    return {
        "dataset_id": fixtures["dataset_id"],
        "evaluator": "deterministic-fact-and-memory-checks-v1",
        "offline_fixture_only": True,
        "token_note": "approx_tokens is a transparent regex proxy, not a model tokenizer count.",
        "rules": fixtures["conflict_rules"],
        "metrics": {
            "all_cases": summarize(all_rows),
            "position": summarize([row for row in context_rows if row["dimension"] == "position"]),
            "context_length": summarize([row for row in context_rows if row["dimension"] == "context_length"]),
            "memory": summarize(memory_rows),
            "conflict": summarize(conflict_rows),
        },
        "cases": all_rows,
    }


def write_outputs(report: dict[str, Any], json_path: Path | None, csv_path: Path | None) -> None:
    if json_path:
        json_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    if csv_path:
        rows = csv_rows(report["cases"])
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def print_report(report: dict[str, Any]) -> None:
    print(f"DATASET: {report['dataset_id']}")
    print("MODE: offline synthetic fixture; no model call")
    for name in ("position", "context_length", "memory", "conflict"):
        metric = report["metrics"][name]["overall"]
        print(
            f"{name}: normalized {metric['normalized_pass']}/{metric['planned']} "
            f"({metric['normalized_accuracy']:.1%}), "
            f"exact {metric['exact_pass']}/{metric['planned']}, "
            f"fabricated {metric['fabricated']}, "
            f"unsupported-fabricated {metric['unsupported_fabricated']}/"
            f"{metric['unsupported_cases']}"
        )
    print("POSITION SLICES:")
    for name, metric in report["metrics"]["position"]["by_slice"].items():
        print(f"  {name}: {metric['normalized_pass']}/{metric['planned']} normalized pass")
    print("CONTEXT LENGTH SLICES:")
    for name, metric in report["metrics"]["context_length"]["by_slice"].items():
        print(f"  {name}: {metric['normalized_pass']}/{metric['planned']} normalized pass")
    print("MEMORY SLICES:")
    for name, metric in report["metrics"]["memory"]["by_slice"].items():
        print(f"  {name}: {metric['normalized_pass']}/{metric['planned']} normalized pass")
    print("CONFLICT SLICES:")
    for name, metric in report["metrics"]["conflict"]["by_slice"].items():
        print(f"  {name}: {metric['normalized_pass']}/{metric['planned']} normalized pass")
    print("NOTE: use denominators per slice; do not combine recall and fabrication into one score.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--csv-out", type=Path)
    args = parser.parse_args()
    report = evaluate()
    write_outputs(report, args.json_out, args.csv_out)
    print_report(report)


if __name__ == "__main__":
    main()
