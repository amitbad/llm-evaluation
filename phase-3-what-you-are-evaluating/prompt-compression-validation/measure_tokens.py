"""Measure both prompt variants with one tokenizer."""

from __future__ import annotations

import re

from prompt_compression import ORIGINAL_PROMPT, compress_prompt


def approximate_token_count(text: str) -> int:
    """Offline estimate, not a model tokenizer or a billing measurement."""
    pieces = re.findall(r"\w+|[^\w\s]|\s+", text, flags=re.UNICODE)
    return len(pieces)


def select_tokenizer(model: str = "gpt-4o-mini"):
    """Return one counting function and a truthful description of its limits."""
    try:
        import tiktoken
    except ImportError:
        return approximate_token_count, (
            "standard-library approximation (install tiktoken for exact "
            f"{model}-compatible encoding)"
        )

    encoding = tiktoken.encoding_for_model(model)
    return encoding.encode, f"tiktoken encoding_for_model({model!r})"


def measure(original: str, compressed: str, model: str = "gpt-4o-mini") -> dict:
    count, tokenizer_name = select_tokenizer(model)
    original_tokens = len(count(original))
    compressed_tokens = len(count(compressed))
    savings = original_tokens - compressed_tokens
    percentage = 100 * savings / original_tokens if original_tokens else 0.0
    return {
        "tokenizer": tokenizer_name,
        "original": original_tokens,
        "compressed": compressed_tokens,
        "savings": savings,
        "percentage": percentage,
    }


def report(measurement: dict) -> str:
    return "\n".join(
        [
            f"TOKEN MEASUREMENT: {measurement['tokenizer']}",
            f"Original tokens: {measurement['original']}",
            f"Compressed tokens: {measurement['compressed']}",
            f"Absolute savings: {measurement['savings']}",
            f"Percentage savings: {measurement['percentage']:.1f}%",
        ]
    )


if __name__ == "__main__":
    print(report(measure(ORIGINAL_PROMPT, compress_prompt(ORIGINAL_PROMPT))))
    print("Use the same tokenizer for both strings; word and character counts are not token counts.")
