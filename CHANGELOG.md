# Changelog

## 2026-12-14

### Complete Course Module-Based Learning Interface

- Replaced the long expandable Complete Course document view with a module-based shell that keeps Quick Learning unchanged.
- Added a persistent module sidebar, compact course overview cards, dedicated module overview pages, and a main lesson-reading area with previous/next/module navigation.
- Preserved the existing lesson content, direct lesson hashes, shared progress storage, and import/export backup format by reusing hidden generated templates as the Complete Course source of truth.


### M01-T01 Tokenizer Interpretation

- Added beginner-facing coverage of tokenization, BPE, tokenizer-specific boundaries, fallback mechanisms, misspellings and context-based model interpretation.
- Added a paired typo-robustness exercise with a standard-library path and an optional verified `tiktoken` path.
- Updated M01-T01 curriculum scope and instructor guidance without changing course structure or duration.

### M16-T03 Long-Context and Memory Evaluation

- Added a standard-library offline packet for needle-in-a-haystack, position, context-length, application-memory and conflict evaluation.
- Added stable JSON fixtures, deterministic scoring, separate unsupported-fabrication denominators, JSON/CSV exports, tests and optional judge guidance.
- Expanded M16-T03 with runnable commands, sample metrics, memory/context distinctions, answer-key exercises and fixture limitations.

### Test 10 RAGAS Standalone Lesson

- Added a complete `docs/test10.html` lesson with guided and independent exercises, metric boundaries, result statuses, judge/embedding guidance and DeepEval comparison.
- Added a standard-library offline RAGAS teaching packet with seven guided cases, three independent cases, deterministic JSON/HTML/terminal outputs and five tests.
- Added a pinned RAGAS 0.3.9 live adapter and documented that it was not executed because RAGAS and provider credentials are absent in the current environment.

### M10-T04 MCP Evaluation and Testing

- Added a standalone MCP evaluation lesson covering host/client/server roles, tools/resources/prompts, discovery, schemas, invocation, errors, permissions, trust boundaries and agent integration.
- Added a standard-library mock MCP client/server with 31 guided cases, six independent cases, deterministic JSON/HTML/terminal reports and five unit tests.
- Documented an optional pinned MCP SDK target without claiming SDK execution or full protocol conformance.

### M14 Integrated Production Evaluation

- Strengthened M14-T01/T02/T03 with a shared standard-library production-evaluation packet.
- Added synthetic trace trees, sampling windows, delayed feedback, drift classifications, alert events, token/latency/cost records and independent incident evidence.
- Added reproducible JSON, HTML and terminal reports with separate PASS, FAIL, ERROR, SKIPPED and NOT_APPLICABLE statuses.
- Expanded the guided and independent lessons without claiming real production, hosted Langfuse or live-model execution.

### Added

- Added the offline Prompt Compression Validation packet with deterministic transformation tests, protected-instruction checks, paired quality scoring, token measurement and a final decision report.
- Added the connected learning sequence across M01-T01, M03-T01 and M07-T03.
- Added Prompt Compression Validation to the Concepts Reference and Instructor Run Sheet.

### Notes

- The core exercise uses fictional fixtures and standard-library Python. `tiktoken` is optional and its model compatibility is reported explicitly.
- No course duration, prerequisite, learning-path membership or deployment configuration changed.
