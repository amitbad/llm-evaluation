# Current State

Last updated **2026-12-14**.

## Academy

- The static Academy has 54 authored topics, 18 modules and seven learning paths.
- Complete Course now uses a module-based interface with a persistent sidebar, compact module overview cards, dedicated module views and a shared lesson-reading area backed by hidden generated templates.
- Markdown lesson sources and `MASTER_CURRICULUM.md` remain authoritative; generated HTML must be regenerated rather than edited directly.
- Deployment is out of scope for this change. The owner performs browser acceptance and production operations.

## Prompt compression validation

- The connected route is M01-T01 token measurement → M03-T01 transformation unit tests → M07-T03 paired quality evaluation and decision.
- The reusable offline packet is under `phase-3-what-you-are-evaluating/prompt-compression-validation/`.
- The safe fixture preserves quality at 5/5 and measures 50 → 39 tokens with the installed `tiktoken` encoding for `gpt-4o-mini`.
- The lossy fixture remains intentionally visible as a negative control: 2/5 and critical protection failure C03.
- No external model, API key, browser automation or paid dependency is required for the core exercise.

## Verification state

- Targeted packet scripts pass: 11/11 required assertions, safe 5/5 quality, lossy 2/5 with critical C03, and 50 → 39 measured tokens with the installed compatible encoding.
- Curriculum generation, generated-page synchronization, static-site validation and the checked-in regression suites pass. The checked-in suite is 38 Python tests and 90 Node tests, including the new Complete Course interface checks.
- Manual browser checks, first-time learner teaching review and live-model extension remain pending.
- Course hours are unchanged until learner timing demonstrates that the new material changes estimates.

## M01-T01 tokenizer interpretation

- Added a beginner section on tokenization versus language understanding, BPE, tokenizer-specific boundaries, byte fallback caveats, misspellings and context-based interpretation.
- Added the paired `requirement` / `requirmnt` illustration, clearly labelled as illustrative rather than verified tokenizer output.
- Added a standard-library typo-robustness exercise and an optional `tiktoken` demonstration that prints actual IDs only when the dependency is already available.
- Course ID, prerequisites, learning paths and duration remain unchanged.

## M16-T03 long-context and memory evaluation

- Added the reusable offline packet at `phase-5-production-eval/long-context-memory-evaluation/`.
- The packet covers needle-in-a-haystack recall, five controlled positions, four context lengths, application-managed memory lifecycle, conflict precedence, unsupported/fabricated answers and separate exact/normalized/slice metrics.
- JSON and CSV exports are deterministic. `approx_tokens` is a transparent regex proxy, not a model tokenizer or provider context-window measurement.
- The core has no model/API dependency. Live-model adapters and LLM-as-a-judge are optional extensions and require independent calibration and recorded settings.

## Test 10 RAGAS lesson

- Added standalone page `docs/test10.html` with metric explanations, data mapping, guided lab, independent assignment, answer key, troubleshooting and DeepEval comparison.
- Added the standard-library packet under `phase-4-frameworks-and-tools/ragas-evaluation/`: seven guided cases, three independent cases, deterministic offline scorer, JSON/HTML/terminal artifacts, tests and a pinned live adapter.
- Offline report is verified and explicitly marked simulated: 7 cases, 28 metric rows, one ERROR, one SKIPPED reference row and two NOT_APPLICABLE faithfulness rows. No overall score is calculated.
- Live status is blocked/unverified in this checkout: `ragas` is not installed and no API credential was supplied. No live score or live RAGAS report is claimed.

## M10-T04 MCP evaluation

- Added `docs/lessons/m10-t04.md` and the `phase-5-production-eval/mcp-evaluation/` offline packet.
- The packet covers capability discovery, schema validation, invocation/result checks, protocol and infrastructure errors, permissions, sensitive data, untrusted tool output, confirmation and agent interpretation.
- The mock fixture declares protocol contract `2025-06-18`; it is standard-library only and does not claim full MCP SDK interoperability.
- Base output is verified with 31 cases: 24 PASS, 4 FAIL and 3 ERROR. The independent dataset has 6 cases: 5 PASS and 1 ERROR. Quality failures and release-blocking infrastructure findings are reported separately.
- Optional `mcp==1.9.4` setup is documented. The environment reports `mcp==1.28.0`, but no SDK client/server exchange was executed.

## M14 integrated production evaluation

- Added `docs/lessons/m14-t01.md`, `m14-t02.md` and `m14-t03.md` integrated-lab sections backed by `phase-5-production-eval/production-evaluation/`.
- The standard-library packet connects trace completeness/privacy/telemetry, sampling weights, human feedback, mix-adjusted drift, alert ownership, TTFT/TPOT, tail latency, retries, SLOs, cost and release decisions.
- Guided synthetic result: 17 PASS, 7 FAIL, 1 ERROR, 1 SKIPPED and 2 NOT_APPLICABLE; recommendation `HOLD_CANDIDATE_AND_ROLL_BACK`. JSON, HTML and terminal artifacts are checked in.
- Independent synthetic result: 9 PASS, 4 FAIL, 1 ERROR, 1 SKIPPED and 1 NOT_APPLICABLE; recommendation `HOLD_AND_ESCALATE_TELEMETRY`. Independent JSON, HTML and terminal artifacts are checked in.
- No real production service, hosted Langfuse deployment or live model was used for the integrated packet.
