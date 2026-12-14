# Test 10 - Standalone RAGAS Evaluation Lesson

This directory now has two clearly separated execution modes.

## Offline lesson mode

The standard-library runner is a teaching simulation. It does not import or
execute RAGAS, an LLM judge or an embedding model.

```bash
cd phase-4-frameworks-and-tools/ragas-evaluation
python3 offline_ragas_lab.py
python3 -m unittest test_offline_ragas_lab.py
```

It reads `offline_cases.json` and writes:

- `results/offline_ragas_results.json` - machine-readable per-case results.
- `results/offline_ragas_report.html` - human-readable report.
- `results/offline_terminal_output.txt` - captured terminal summary.

The checked-in results are intentionally labeled `offline_simulation`,
`simulated: true` and `ragas_executed: false`. Their scores are precomputed
teaching values, not RAGAS scores.

The seven guided cases cover relevant/correct retrieval, irrelevant passages,
unsupported claims, an answer that does not answer, insufficient evidence,
conflicting evidence and a valid record with no reference. The independent
assignment uses the separate `independent_cases.json` file.

## Status and aggregation rules

Each metric row has one of four statuses:

- `OK`: a finite score exists.
- `ERROR`: execution failed; score remains null.
- `SKIPPED`: a required input was absent, such as a reference answer.
- `NOT_APPLICABLE`: the metric has no meaningful unit, such as faithfulness
  for an answer with no factual claims.

Means use only finite `OK` rows. There is no overall score because context
precision, faithfulness, answer relevancy and reference context recall answer
different questions.

## Optional live RAGAS mode

The live adapter is `run_live_ragas.py`. It targets the documented RAGAS
`0.3.9` API and uses OpenAI-compatible judge and embedding adapters. The
tested dependency set is pinned in `requirements-live-ragas.txt`.

Create and validate an isolated environment:

```bash
python3.11 -m venv .venv-ragas
.venv-ragas/bin/python -m pip install -r requirements-live-ragas.txt
.venv-ragas/bin/python -m pip check
.venv-ragas/bin/python -c 'from importlib.metadata import version; print(version("ragas"))'
```

Set credentials outside source files and run only after confirming the model,
embedding and budget approval:

```bash
export OPENAI_API_KEY="..."
.venv-ragas/bin/python run_live_ragas.py \
  --output results/live_ragas_results.json
```

The live path requires network access, an OpenAI API key, paid model and
embedding calls, compatible Python/provider packages and a stable RAGAS API.
The current repository environment was checked without installing packages:
RAGAS is not installed, so no live score or live report is claimed.

## Metric mapping

The live adapter maps the saved fields as follows:

- `question` -> `user_input`
- `generated_answer` -> `response`
- `retrieved_contexts[].text` -> `retrieved_contexts`
- `reference_answer` -> `reference`

`Faithfulness` checks claims against supplied context. The context-precision
variant is selected without a reference where the installed 0.3.9 metric class
supports it. `AnswerRelevancy` uses a judge and embeddings. The optional
reference context recall variant is skipped when `reference_answer` is absent.
Metric names and requirements are version- and variant-specific; do not assume
the fields or score meaning are interchangeable with DeepEval.
