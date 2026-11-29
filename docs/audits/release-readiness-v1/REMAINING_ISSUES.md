# Remaining V1.0 issues

Severity uses the original curriculum audit's P0–P3 scale. Items marked pending acceptance lack completion evidence. V1.0 sign-off still requires browser acceptance, teaching review and the beginner pilot.

| ID | Severity and state | Evidence and impact | Owner and closure criteria |
| --- | --- | --- | --- |
| F-001 | **P0 · Public lesson verified, browser sign-off pending** | The housekeeping recheck found the full public M18-T01 body with four Python blocks. Its curriculum and lesson address matched the local bytes. | Verify navigation in Quick Learning and Complete Course during manual acceptance. |
| Deployment parity | **P1 · Full verification pending** | The original sweep reported older bytes. The housekeeping recheck verified the current public curriculum, and the workbook now matches its tracked source. | Verify the complete public manifest, including shared assets, against the approved serving snapshot. |
| RAG workbook | **P1 · Resolved, publicly verified** | The workbook was missing under the NGINX document root. The VPS owner copied the tracked source into the existing public path. An independent HTTPS GET returned 200 and the response matched the approved bytes. | Make the [workbook publish step](../../DEPLOYMENT.md#publish-the-rag-workbook) part of every deployment and rollback. |
| Browser and accessibility acceptance | **P1 · Pending** | Mock and source checks cover the learning modes, Read Aloud, roadmap, progress and Copy Code. Real speech quality, visual highlighting, responsive layout, exports, clipboard, storage and browser console remain unobserved. | Browser reviewer executes the checklist and records macOS Chrome and Safari plus mobile results. Retest any blocking failures. |
| Teaching review and beginner pilot | **P1 · Pending** | The repository's teaching standard requires explicit human approval. The preparation packet and offline labs work in automated replay. There is no learner observation or review sign-off in the assessed evidence. | Teaching reviewer records approvals, and a first-time learner independently completes the sampled editor and terminal exercises. Record all assistance and decisions. |
| Hosted CI acceptance | **P2 · Pending for optional integration** | Batch 3 validates the M13-T02 workflow shell and offline exit codes. No hosted Actions run or branch-protection enforcement was observed. | In a training repository, run green, red and stale captures. Check the required status source and retained evidence artifact. Keep the walkthrough labeled as locally verified until then. |

## Reconciliation against the original register

| Batch | Findings | Current assessment |
| --- | --- | --- |
| 1 · `35a35d4` | F-001, F-002, F-003, F-005 | F-001's full public lesson is verified. Browser navigation sign-off is pending. Missing retests stay unverified, critical wrong-order writes retain criticality, and lost dispatches retain the planned denominator. The M12 regression suite passed. |
| 2 · `3f53f94` | F-004, F-006, F-007, F-008 | Resolved locally within the documented scope. Retained-history controls, independent judge predictions, historical-evidence caveats and terminal preparation remain in the candidate. Public publication and novice acceptance are separate evidence. |
| 3 · `8586a07` | F-009, F-010, F-011, F-012 | Resolved locally. The runner guide, candidate-bound gate, release terminology crosswalk and instructor run sheet are present. Seven focused tests passed. The optional hosted check and instructor pilot still need acceptance. |

Sources are the [original findings](../final-curriculum-audit/FINDINGS.md) and the [Batch 1](../final-curriculum-audit/REMEDIATION_BATCH_1.md), [Batch 2](../final-curriculum-audit/REMEDIATION_BATCH_2.md) and [Batch 3](../final-curriculum-audit/REMEDIATION_BATCH_3.md) reports. The original findings and audit evidence remain intact.

## RAG workbook resolution

The canonical source is `phase-3-what-you-are-evaluating/rag-evaluation/rag_test_cases.xlsx` in Git. It was already in the allowlisted 85-file staging package. NGINX serves `/var/www/llm-evaluation/docs`, and the workbook was absent at the corresponding path under that root. The VPS owner copied the file to `/var/www/llm-evaluation/docs/phase-3-what-you-are-evaluating/rag-evaluation/rag_test_cases.xlsx`. The fix required no NGINX changes.

On 2026-11-29, a fresh [public HTTPS download](https://llmacademy.testneural.in/phase-3-what-you-are-evaluating/rag-evaluation/rag_test_cases.xlsx) returned HTTP 200 with valid TLS. It matched the tracked source byte for byte. The source, VPS copy and downloaded file have SHA-256 `24e5b7d4ead7536c7d8cfd79834355b6ddca4af67b17cbd120899372ac4a320c`.

The serving copy is generated during deployment and ignored by Git. The [deployment guide](../../DEPLOYMENT.md#publish-the-rag-workbook) and [release checklist](RELEASE_EXECUTION_CHECKLIST.md#workbook-publication) now require publishing the tracked workbook into the document root after each deployment or rollback and verifying the public bytes. The owner should carry the same step into the private VPS deploy procedure. V1.0 release sign-off remains pending.

Four regression tests passed for the public link, staged workbook integrity, creating and refreshing the serving copy, and Git ignore scope. Generator synchronization, static validation of the 85-file package and `git diff --check` passed.
