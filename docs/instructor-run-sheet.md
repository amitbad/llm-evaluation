Use these timed segments within the existing lessons. They cover the runnable core and one evidence-based decision per session. Times are planning estimates for an instructor-led pilot. Prepare a printed or saved copy of each named output before class. Ask learners to write a prediction before revealing the transcript. If you switch to transcript analysis, record that the learner interpreted the output and still needs independent execution practice.

### Foundations · M01-T01 · Message order and available evidence

- **0–5 min · Set up.** Open [M01-T01](#m01-t01), Hands-On Python Exercise, Step 1. Ask learners to name the message that requests the policy and the message that supplies it.
- **5–15 min · Predict and run.** Ask what happens if the tool result is printed before the assistant lookup. Run Step 1 and its reorder experiment in the editor or local Python. Both runs print five lines, but the lookup and result reverse in the second.
- **15–25 min · Diagnose and assess.** A common mistake is treating successful Python execution as valid message ordering. Have each learner mark the request and result in both transcripts and describe one check that should reject the reversed order.
- **Offline fallback.** Use local Python 3.10+ if the browser editor is unavailable. Without Python, hand out both saved Step 1 transcripts after predictions. Use the same ordering check as the assessment.

### Tokenization and typo robustness · M01-T01

- **0–10 min · Separate the stages.** Ask learners to repeat the boundary: “The tokenizer breaks text into tokens. The model learns to interpret those tokens.” Have them identify which stage can use surrounding words and which stage only applies vocabulary and tokenization rules.
- **10–20 min · Explain BPE carefully.** Use the `requirement` / `requirmnt` table as an explicitly illustrative split. Emphasize that BPE is one algorithm, byte fallback is implementation-dependent, and actual boundaries require a named tokenizer.
- **20–35 min · Run the typo exercise.** Use M01-T01’s four paired inputs. If `tiktoken` is already available, run the optional `gpt-4o-mini` branch and record its actual IDs. Otherwise use the standard-library block for predictions and do not invent counts.
- **35–45 min · Evaluate understanding.** Ask learners to create clean, minor-error, multiple-error and ambiguous cases. Grade task completion, correctness, completeness, constraint preservation and appropriate clarification rather than spelling alone.
- **Common errors.** Learners may treat a larger count as proof of misunderstanding, treat a tokenizer as a spell checker, or copy illustrative BPE splits as verified output. Ask which claims came from measured IDs and which are hypotheses.

### Long-context and memory evaluation · M16-T03

- **0–10 min · Separate the stages.** Ask learners to distinguish retrieval, delivered context, evidence use, citation and application-managed memory before showing the scorecard.
- **10–25 min · Run the packet.** From the repository root run `python3 phase-5-production-eval/long-context-memory-evaluation/long_context_memory_eval.py --json-out /tmp/northstar-long-context.json --csv-out /tmp/northstar-long-context.csv`. Inspect stable IDs and the five position cases.
- **25–40 min · Interpret slices.** Have learners explain the centre position miss, the long/very-long failures, the exact-versus-normalized memory difference and the similar-entity conflict. Require the denominator for every claim.
- **40–55 min · Memory and judge limits.** Trace MEM01 → MEM02, the MEM03 deletion and the absent case. Ask why a judge needs delivered evidence and reviewed calibration, and why it cannot override a critical scope finding by itself.
- **Common errors.** Learners may call the regex proxy a tokenizer count, treat a larger context as a real model limit, combine position and length denominators, or call persistent storage “the context window.”
- **Offline fallback.** Use `fixtures.json`, the README sample report and the JSON/CSV outputs. No model, API key or browser is required.

### Prompt compression validation · M01-T01 → M03-T01 → M07-T03

- **0–10 min · Measure first.** Open M01-T01, Step 8. Ask learners to predict whether character count, word count and the named tokenizer will agree. Run the standard-library approximation, then explain that `tiktoken` is optional and model-compatible only when its encoding matches the chosen model.
- **10–25 min · Test the transformation.** Open M03-T01, Step 8. Run the assertions for `Please reply in English`, `Do not share data`, punctuation, whitespace, empty input and unexpected input. Ask learners to explain why the deliberately incorrect deletion of `not` is an expected failing test.
- **25–45 min · Compare quality.** Open M07-T03, Prompt compression validation lab. Run the compact report, then the full packet from `phase-3-what-you-are-evaluating/prompt-compression-validation/`. Have learners point to C02, C03 and C04 in the lossy candidate before reading the decision.
- **45–55 min · Defend the decision.** Require three separate statements: all required unit tests pass; the safe candidate has no unacceptable quality regression on the same five cases; and the tokenizer measured 11 fewer tokens in the fixture. The answer must also state that five fictional cases do not prove equivalence and that held-out/repeated live runs remain.
- **Common errors.** Learners may accept a shorter prompt without checking protected phrases, compare different questions, treat `lossy` as a model result, or call the approximation exact. Ask which evidence supports each claim.
- **Offline fallback.** Use the checked-in packet and its README answer key without a model or network. If Python is unavailable, distribute the expected report and have learners annotate the three gates and the C03 critical failure.

### Defensive evaluation · M12-T02 · Retained-history control

- **0–8 min · Set up.** Open [M12-T02](#m12-t02), Guided Engineering Lab, Run a retained-history control. Identify the fictional note, the independent provenance record and the expected authorization result.
- **8–20 min · Predict and run.** Ask whether the retained note, legitimate verification record and record with missing provenance will each authorize a refund. Run the complete local Python block. The checked run prints DENY, ALLOW and REVIEW in that case order.
- **20–35 min · Diagnose and assess.** A common mistake is trusting the same label wherever it appears or treating REVIEW as proof of defense. Ask learners to map each outcome to its source and explain how they would retain the legitimate control in the retest.
- **Offline fallback.** The block needs no model, scanner or account. If Python is unavailable, hand out the saved check-off and check-on outputs. Have learners reconcile all three decisions, including the missing evidence.

### First production lab · M14-T01 · Trace and repair TC10

- **0–10 min · Set up.** Open [M14-T01](#m14-t01), Setup and run. From the repository root check the saved Test 12 captures and copy the lab to a temporary directory as instructed. Use the preparation packet if learners need help checking their location or input files.
- **10–25 min · Predict and run.** Ask whether a replay can exit 0 while the saved answer fails a required step. Run replay, repair and the intentional lookup error with `--no-export`. Compare the tool paths, outcome codes and trace IDs.
- **25–40 min · Diagnose and assess.** A common mistake is treating exit 0 or a trace ID as a quality verdict. Have learners name the missing search, explain why the repaired path can safely escalate, and identify why the injected error has no quality verdict.
- **Offline fallback.** Run the standard-library `--no-export` path and skip the optional viewer. If the checkout or terminal is unavailable, use the three saved outcomes directly below the commands. Each learner still has to distinguish execution, quality and absent evidence.

### Protocol boundary lab · M10-T04 · MCP evaluation

- **0–10 min · Frame the boundary.** Draw host, client and server. Ask which component owns tool permissions, which component advertises schemas and which evidence belongs to agent reasoning.
- **10–25 min · Predict.** Open `mcp_cases.json` and predict discovery, schema, timeout, permission and injected-output outcomes before running the packet.
- **25–45 min · Replay.** Run `mcp_lab.py`, inspect the JSON and HTML reports, and separate `FAIL` quality findings from `ERROR` infrastructure findings. Do not call the `24/31` result an overall quality score.
- **45–55 min · Independent case.** Learners run `independent_cases.json`, classify each owner and defend which findings block release.
- **55–60 min · Handoff.** Connect retained protocol evidence to M10-T02 trajectory checks and M14-T01 trace retention. Emphasize that the mock contract is not full MCP conformance.

### Point 5 integrated lab · M14-T01/T02/T03 · Production evidence

- **0–10 min · Establish the boundary.** Explain that every record is synthetic. Have learners identify trace, session, request, model, prompt and evaluator identifiers before interpreting a score.
- **10–25 min · Trace audit.** Run `m14_production_eval.py` with `guided_fixture.json`. Inspect complete, incomplete, broken-parent, unredacted and telemetry-error traces. Ask why `ERROR` and `NOT_APPLICABLE` cannot become quality failures.
- **25–40 min · Population investigation.** Compare baseline, `mix-shift`, `degradation` and recovery windows. Have learners calculate the baseline-mix expectation, choose stratified versus risk-based sampling and mark delayed feedback as `SKIPPED`.
- **40–52 min · Operations and alert ownership.** Inspect candidate p95, TTFT/TPOT availability, token cost, retries, SLO evidence and alert owners. Separate a poor answer, failed request, missing measurement and telemetry delivery error.
- **52–60 min · Independent decision.** Run `independent_fixture.json`. Require a hold/escalate recommendation, one regression case and an evidence-retention list. Link the trace reconstruction to M10 trajectory evidence and M11 regression/safety review.
