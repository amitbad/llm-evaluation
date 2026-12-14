# Current State

Last updated **2026-12-14**.

## Academy

- The static Academy has 53 authored topics, 18 modules and seven learning paths.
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
- Curriculum generation, generated-page synchronization, static-site validation and the full repository suite pass. The checked-in suite is 38 Python tests and 87 Node tests.
- Manual browser checks, first-time learner teaching review and live-model extension remain pending.
- Course hours are unchanged until learner timing demonstrates that the new material changes estimates.
