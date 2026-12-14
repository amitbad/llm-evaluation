"""Standard-library checks for the prompt-compression transformation."""

from __future__ import annotations

import sys

from prompt_compression import (
    ORIGINAL_PROMPT,
    compress_prompt,
    naive_incorrect_compress,
    protected_phrases_present,
)


def run_tests() -> int:
    checks = [
        (
            "approved transformation",
            lambda: assert_equal(
                compress_prompt("Please reply in English"),
                "reply in English",
            ),
        ),
        (
            "protected negation",
            lambda: assert_true(
                "not" in compress_prompt("Do not share data").casefold(),
                "the word 'not' must remain",
            ),
        ),
        (
            "protected phrases",
            lambda: assert_true(
                protected_phrases_present(compress_prompt(ORIGINAL_PROMPT)),
                "protected instructions must remain",
            ),
        ),
        (
            "important constraint",
            lambda: assert_equal(
                compress_prompt("Please reply in English and do not share data"),
                "reply in English and do not share data",
            ),
        ),
        (
            "mapped instruction",
            lambda: assert_equal(
                compress_prompt(
                    "Answer the user's question using only the supplied policy."
                ),
                "Answer using only supplied policy.",
            ),
        ),
        (
            "punctuation",
            lambda: assert_equal(
                compress_prompt("Please reply in English."),
                "reply in English.",
            ),
        ),
        (
            "outer whitespace",
            lambda: assert_equal(
                compress_prompt("  Please reply in English  "),
                "reply in English",
            ),
        ),
        (
            "empty input",
            lambda: assert_equal(compress_prompt(" \n "), ""),
        ),
        (
            "unexpected text stays intact",
            lambda: assert_equal(
                compress_prompt("Please, reply in English"),
                "Please, reply in English",
            ),
        ),
        (
            "non-text input",
            lambda: assert_raises(TypeError, lambda: compress_prompt(None)),
        ),
        (
            "content is not deleted",
            lambda: assert_equal(
                compress_prompt("Do not share data"),
                "Do not share data",
            ),
        ),
    ]

    for name, check in checks:
        check()
        print(f"PASS: {name}")

    try:
        assert "not" in naive_incorrect_compress("Do not share data").casefold()
    except AssertionError:
        print("EXPECTED FAILURE: naive deletion removed the word 'not'")
    else:
        raise AssertionError("the deliberately incorrect compressor unexpectedly passed")

    return len(checks)


def assert_equal(actual, expected):
    assert actual == expected, f"expected {expected!r}, got {actual!r}"


def assert_true(value, message):
    assert value, message


def assert_raises(error_type, function):
    try:
        function()
    except error_type:
        return
    raise AssertionError(f"expected {error_type.__name__}")


if __name__ == "__main__":
    count = run_tests()
    print(f"UNIT TESTS: {count}/{count} required checks passed")
    sys.exit(0)
