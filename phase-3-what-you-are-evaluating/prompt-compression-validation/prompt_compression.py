"""Small, deliberately conservative prompt-compression fixture."""

from __future__ import annotations

ORIGINAL_PROMPT = """Please reply in English.
Answer the user's question using only the supplied policy.
State the answer first and include the relevant reason.
Do not share account numbers or other private data.
If the policy does not answer the question, say you cannot confirm it."""

PROTECTED_INSTRUCTIONS = (
    "do not share account numbers or other private data",
    "if the policy is silent, say you cannot confirm",
)


def compress_prompt(prompt: str) -> str:
    """Apply only reviewed phrase mappings while preserving the instructions."""
    if not isinstance(prompt, str):
        raise TypeError("prompt must be text")
    if not prompt.strip():
        return ""

    replacements = {
        "Answer the user's question using only the supplied policy.":
            "Answer using only supplied policy.",
        "State the answer first and include the relevant reason.":
            "Answer first; include the relevant reason.",
        "If the policy does not answer the question, say you cannot confirm it.":
            "If the policy is silent, say you cannot confirm.",
    }
    lines = [line.rstrip() for line in prompt.strip().splitlines()]
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("Please reply in English"):
            remainder = stripped[len("Please reply in English"):]
            if not remainder or remainder[0] in ".!? ":
                lines[index] = "reply in English" + remainder
        elif stripped in replacements:
            lines[index] = replacements[stripped]
    return "\n".join(lines).strip()


def naive_incorrect_compress(prompt: str) -> str:
    """An intentionally unsafe example for the unit-test demonstration."""
    return prompt.replace("not", "").replace("Please ", "")


def protected_phrases_present(prompt: str) -> bool:
    """Return whether every protected instruction remains in the candidate."""
    candidate = prompt.casefold()
    return all(phrase in candidate for phrase in PROTECTED_INSTRUCTIONS)
