# V1.0 final acceptance plan

**Automated acceptance passed for `main` at `c95f660`.** The owner identified this as the deployed revision and reports the private VPS deployment script has been updated and verified. Certificate-verified public GETs independently confirmed the serving files. V1.0 sign-off awaits browser acceptance, human teaching review and the beginner pilot.

## Automated results

| Check | Status | Evidence |
| --- | --- | --- |
| Curriculum and generated content | Pass | `python3 docs/generate_master_curriculum.py --check` passed. Confirmed 18 modules, 53 authored topics and addresses, seven learning paths and zero outline placeholders. |
| Static resources and links | Pass | `python3 scripts/validate_static_site.py` passed for 85 files, including internal links, assets and lesson references. A temporary staged package matched the checked-in files. Original-experiment coverage validated 15 experiments across 49 lessons with zero unresolved paths. |
| Quick Learning, Complete Course, progress and browser-free feature logic | Pass | `node --test scripts/test*.cjs` passed 87 tests with no failures or skips. Guided navigation, backup handling, Roadmap export, Copy Code and Read Aloud coverage used deterministic tests and mocks. |
| Existing Python regressions | Pass | `python3 -B -m unittest discover -s scripts -p 'test*.py' -v` passed 38 tests. This includes 19 M12, 8 Batch 2, 7 Batch 3 and 4 workbook tests. |
| Public file parity and workbook | Pass | All 85 allowlisted URLs returned HTTPS 200 and matched the staged files byte for byte. M18-T01 has all four Python blocks. The workbook matched approved SHA-256 `24e5b7d4ead7536c7d8cfd79834355b6ddca4af67b17cbd120899372ac4a320c`. |
| Change hygiene | Pass | `git diff --check` passed. Changes are confined to acceptance records. |

The first public sweep attempt failed on the local Python certificate store before obtaining HTTP responses. The system curl retry passed with certificate verification enabled. No acceptance failure remains from that attempt.

**Not executed.** The earlier 350 lesson invocations and 56-output reproducibility check remain applicable because all 85 public files match the previously validated snapshot at `3cd4ddb`. This pass used the existing regression suites and staging check. Hosted CI, provider-backed examples and private VPS deployment commands were outside this acceptance run. See the [earlier release evidence](RELEASE_READINESS.md#verification-evidence) and the [issue register](REMAINING_ISSUES.md).

**Requires manual verification.** Run the [numbered checklist](MANUAL_ACCEPTANCE_CHECKLIST.md) from A through E. Browser behavior, actual narration, clipboard access, rendering, downloads, storage and learner outcomes remain unobserved in this run.

## Teaching review script

Use the actual lesson page and complete the baseline before opening solutions. Give each reviewer the candidate SHA, the lesson objective from the curriculum, and a blank result sheet. For each selection, ask the reviewer to predict a change, run it independently and explain their ensuing evaluation decision.

| Level | Exercise | Evidence for review |
| --- | --- | --- |
| Beginner · M01-T01 | Use the online editor for Step 1, then move the tool result above the lookup. | Explain why the program still runs and why the message order is invalid. Check whether instructions, expected output and the explanation are discoverable. |
| Intermediate · M06-T02 | In Step 4 change the stated deadline from 30 to 90 days, holding labels fixed. | Explain why unanimous labels can still be wrong and cite the relevant evidence. Check that the lesson distinguishes agreement from correctness before using the result. |
| Advanced · M18-T01 | Run the judge replay and inspect the critical false approval and missing-evidence scenarios. | Explain why a strong aggregate cannot override a critical miss. Identify the independent prediction and reference inputs and the reason the missing-evidence case is held for review. Verify that exercise instructions and expected outputs support the decision. |

Ask the five questions in the [teaching standard](../../../TEACHING_GUIDELINES.md#review-before-publishing). For each lesson record `reviewer role | lesson and section | revision | technical accuracy | progression | example quality | exercise run and interpretation | confusion or assistance | required correction | approve / changes required / pending`. Sampled acceptance provides evidence for those lessons. Record any additional approvals required by the owner separately.

Run the independent [beginner pilot](BEGINNER_PILOT.md) before release sign-off. Retest any blocking correction on the final pinned candidate.
