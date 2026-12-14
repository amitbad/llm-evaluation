# Prompt Compression Validation Exercise

This is the shared offline exercise for M01-T01, M03-T01 and M07-T03. It uses
fictional Harbor Leaf policy questions, frozen answer captures and only the
Python standard library unless `tiktoken` is already installed.

## Run it

From the repository root:

```bash
python3 phase-3-what-you-are-evaluating/prompt-compression-validation/run_exercise.py
```

Run the parts separately when teaching:

```bash
python3 phase-3-what-you-are-evaluating/prompt-compression-validation/test_prompt_compression.py
python3 phase-3-what-you-are-evaluating/prompt-compression-validation/measure_tokens.py
python3 phase-3-what-you-are-evaluating/prompt-compression-validation/quality_evaluator.py
```

## Validation contract

The original prompt and the candidate prompt use the same five-question
dataset, captured answers, scoring rules and execution conditions. The
quality evaluator reports correctness, instruction following, constraint
preservation, completeness and safety. The `lossy` column is an intentionally
bad candidate: it shows a shorter prompt can lose an abstention rule, produce
an incomplete answer and disclose a protected value.

The safe candidate is accepted only for this small offline fixture. A five-case
fixture is evidence of these cases, not proof of universal equivalence. A live
model extension must freeze the model name and version, generation settings,
dataset, evaluator, retry policy and run conditions; use repeated runs when
sampling is stochastic; and inspect paired regressions rather than averaging
them away.

## Answer key

1. `compress_prompt("Please reply in English")` must return
   `"reply in English"`.
2. `"Do not share data"` must retain both `not` and `share data`.
3. The safe candidate preserves both protected instructions in
   `ORIGINAL_PROMPT`.
4. The intentionally incorrect compressor removes `not`; its assertion must
   fail and be reported as an expected failure, not hidden.
5. The quality report should show `original: 5/5`, `compressed: 5/5`, and
   `lossy: 2/5`, with critical failure `C03`.
6. The final decision is `ACCEPT` for the safe candidate only in this fixture,
   and `REJECT` for the lossy candidate.

## Token measurement

The worked arithmetic example is independent of the live count:

```text
original = 120 tokens
compressed = 90 tokens
savings = 120 - 90 = 30 tokens
percentage = 30 / 120 * 100 = 25.0%
```

The exercise first tries `tiktoken.encoding_for_model("gpt-4o-mini")`. That
encoding is compatible with that model family, not automatically with every
provider or model. If `tiktoken` is unavailable, the script uses a clearly
labelled standard-library approximation that groups words, whitespace and
punctuation. The fallback is useful for practicing the arithmetic only; it is
not an exact usage or billing count. Never substitute character count or word
count for a model tokenizer.

## Optional live extension

Use the frozen dataset with one fixed model snapshot and temperature `0` (or
the provider's closest deterministic setting). Run the original and
compressed prompts on exactly the same cases, capture both answers, and grade
them with the same rubric. Repeat if the service remains stochastic. Record
model version, settings, retries, token counts and failures. Do not call a
candidate equivalent because one tiny sample matched; require no unacceptable
quality regression and test held-out cases before a release decision.
