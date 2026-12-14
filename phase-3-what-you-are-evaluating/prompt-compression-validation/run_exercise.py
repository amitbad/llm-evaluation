"""Run the complete offline prompt-compression validation exercise."""

from __future__ import annotations

from measure_tokens import measure, report
from prompt_compression import ORIGINAL_PROMPT, compress_prompt
from quality_evaluator import paired_report
from test_prompt_compression import run_tests


def main() -> None:
    print("PROMPT COMPRESSION VALIDATION")
    print("Step 1: deterministic transformation checks")
    run_tests()
    print()
    print("Step 2: one-tokenizer measurement")
    print(report(measure(ORIGINAL_PROMPT, compress_prompt(ORIGINAL_PROMPT))))
    print()
    print("Step 3: paired quality evaluation")
    print(paired_report())
    print()
    print("FINAL DECISION: accept only when all required unit tests pass,")
    print("quality has no unacceptable regression, and token savings are real.")


if __name__ == "__main__":
    main()
