"""Optional RAGAS 0.3.9 adapter for the frozen JSON records.

This file is intentionally separate from the offline lesson runner. It sends
the saved questions, answers and contexts to configured provider models.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


EXPECTED_RAGAS = "0.3.9"
ROOT = Path(__file__).parent


def load_cases(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def metric_class(*names):
    import ragas.metrics as metrics

    for name in names:
        candidate = getattr(metrics, name, None)
        if candidate is not None:
            return candidate
    raise RuntimeError("RAGAS 0.3.9 has none of: " + ", ".join(names))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=ROOT / "offline_cases.json")
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "live_ragas_results.json")
    parser.add_argument("--model", default="gpt-4o-mini-2024-07-18")
    parser.add_argument("--embedding-model", default="text-embedding-3-small")
    args = parser.parse_args()

    try:
        installed = version("ragas")
    except PackageNotFoundError:
        raise SystemExit(
            "ERROR: ragas==0.3.9 is not installed; use the isolated setup in README.md"
        )
    if installed != EXPECTED_RAGAS:
        raise SystemExit(f"ERROR: expected ragas {EXPECTED_RAGAS}, found {installed}")
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("ERROR: set OPENAI_API_KEY; no credential is read from source files")

    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from ragas import EvaluationDataset, RunConfig, SingleTurnSample, evaluate
    from ragas.metrics import AnswerRelevancy, Faithfulness

    cases = load_cases(args.cases)
    samples = [
        SingleTurnSample(
            user_input=case["question"],
            response=case["generated_answer"],
            reference=case.get("reference_answer"),
            retrieved_contexts=[item["text"] for item in case["retrieved_contexts"]],
        )
        for case in cases
    ]
    dataset = EvaluationDataset(samples=samples)
    judge = ChatOpenAI(model=args.model, temperature=0, timeout=60, max_retries=0)
    embeddings = OpenAIEmbeddings(model=args.embedding_model)
    context_precision_type = metric_class(
        "LLMContextPrecisionWithoutReference", "ContextPrecision"
    )
    context_recall_type = metric_class("LLMContextRecall", "ContextRecall")
    metric_specs = [
        ("context_precision_without_reference", context_precision_type, False),
        ("faithfulness", Faithfulness, False),
        ("answer_relevancy", AnswerRelevancy, False),
        ("context_recall_reference", context_recall_type, True),
    ]
    rows = []
    run_config = RunConfig(timeout=60, max_retries=1, max_workers=1)
    for name, metric_type, needs_reference in metric_specs:
        metric = metric_type()
        eligible = [
            (index, case) for index, case in enumerate(cases)
            if not needs_reference or case.get("reference_answer") is not None
        ]
        for index, case in enumerate(cases):
            if needs_reference and case.get("reference_answer") is None:
                rows.append({
                    "case_id": case["case_id"], "metric": name, "status": "SKIPPED",
                    "score": None, "reason": "reference_answer is missing",
                })
        if not eligible:
            continue
        selected = EvaluationDataset(samples=[samples[index] for index, _ in eligible])
        try:
            result = evaluate(
                dataset=selected,
                metrics=[metric],
                llm=judge,
                embeddings=embeddings,
                raise_exceptions=True,
                show_progress=False,
                run_config=run_config,
            )
            frame = result.to_pandas()
            for offset, (_, case) in enumerate(eligible):
                score = float(frame.iloc[offset][metric.name])
                if not math.isfinite(score) or not 0 <= score <= 1:
                    raise ValueError(f"invalid score for {case['case_id']}: {score}")
                rows.append({
                    "case_id": case["case_id"], "metric": name, "status": "OK",
                    "score": round(score, 3), "reason": "live RAGAS 0.3.9",
                })
        except Exception as error:
            for _, case in eligible:
                rows.append({
                    "case_id": case["case_id"], "metric": name, "status": "ERROR",
                    "score": None, "reason": f"{type(error).__name__}: {error}",
                })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "mode": "live_ragas",
        "ragas_version": installed,
        "judge_model": args.model,
        "embedding_model": args.embedding_model,
        "results": rows,
    }, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
