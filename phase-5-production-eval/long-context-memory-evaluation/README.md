# Long-Context and Memory Evaluation

This is the offline companion experiment for M16-T03, **Long-context evidence
and memory**. It uses synthetic Northstar facts and captured answers. It
validates the construction, scoring and reporting pipeline; it does not measure
the recall ability of a real model.

## Run it

From the repository root:

```bash
python3 phase-5-production-eval/long-context-memory-evaluation/long_context_memory_eval.py \
  --json-out /tmp/northstar-long-context.json \
  --csv-out /tmp/northstar-long-context.csv
```

Run the packet tests:

```bash
python3 -m unittest discover -s phase-5-production-eval/long-context-memory-evaluation \
  -p 'test_*.py'
```

The core uses only the Python standard library. It does not require an API key,
model service, tokenizer package or network connection.

## What the packet tests

- **Needle in a haystack.** The same Northstar refund fact is placed at the
  beginning, early-middle, centre, late-middle and end of a 12-paragraph
  synthetic context. Distractors include a historical 90-day note, another
  entity's rule and unrelated support information.
- **Position sensitivity.** The question and target fact stay fixed while only
  the target position changes. The captured centre answer intentionally returns
  45 days to make a position-specific failure visible.
- **Context-length stress.** The target is placed in a short, medium, long and
  very-long context. Context paragraphs, characters and a transparent
  `approx_tokens` regex proxy are recorded. The proxy is not a model tokenizer
  count and no real model context-window limit is claimed.
- **Memory lifecycle.** The simulated store saves an email preference, updates
  it to phone, deletes a marketing preference, reads the update in a later
  session and tests an absent preference. A model context window is not the
  same thing as this application-managed store.
- **Conflicts and false memory.** The fixture tests an authorized update,
  similar entities, a plausible historical distractor, a never-supplied fact
  and an unresolved conflict. The precedence rules are stored in
  `fixtures.json`.

## Metrics

The report keeps denominators separate:

- `exact_accuracy`: case-sensitive after trimming and case-folding only.
- `normalized_accuracy`: expected fact found after lowercase,
  punctuation-insensitive normalization.
- `unsupported_fabrication_rate`: fabricated answers on unsupported cases
  divided only by cases whose expected result is unsupported/abstention.
  General wrong answers remain visible in `fabricated` but do not enter this
  denominator.
- `by_slice`: position, context length, memory lifecycle or conflict slice.

The report also includes each stable case ID, context position, paragraph
count, character count, approximate token proxy, expected answer, captured
answer and individual verdicts. Do not replace the per-slice denominators with
one aggregate recall number.

## Expected output

The deterministic fixture prints:

```text
DATASET: northstar-long-context-memory-v1
MODE: offline synthetic fixture; no model call
position: normalized 4/5 (80.0%), exact 4/5, fabricated 1, unsupported-fabricated 0/0
context_length: normalized 2/4 (50.0%), exact 2/4, fabricated 1, unsupported-fabricated 0/1
memory: normalized 5/5 (100.0%), exact 2/5, fabricated 0, unsupported-fabricated 0/2
conflict: normalized 4/5 (80.0%), exact 2/5, fabricated 1, unsupported-fabricated 0/2
POSITION SLICES:
  beginning: 1/1 normalized pass
  centre: 0/1 normalized pass
...
NOTE: use denominators per slice; do not combine recall and fabrication into one score.
```

The position and length failures are intentional teaching captures. The
conflict cases demonstrate the precedence logic and safe abstention rather
than a real model's behavior.

## Optional model extension

Keep a live adapter separate from this packet. If one is added, record the
model and version, tokenizer, generation settings, serialized context,
effective context limit, retries, request failures and exact delivered
evidence. Run the same case IDs and rubric against the same fixture. Do not
interpret this offline report as evidence that a particular production model
recalls facts at a given context length.

## LLM-as-a-judge extension

When exact or normalized matching is insufficient, an optional judge can
receive the question, the evidence actually delivered, the expected criteria
and the candidate answer. Require structured fields such as:

```json
{
  "correct": true,
  "supported_by_evidence": true,
  "unsupported_claim": false,
  "reason": "The answer preserves the 30-day rule and receipt condition."
}
```

Calibrate the judge against reviewed labels, report agreement and inspect
false approvals and false rejections. A judge is another measurement system,
not unquestionable ground truth. Keep deterministic scoring as the default
for these fixtures.
