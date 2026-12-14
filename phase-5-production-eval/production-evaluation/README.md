# M14 - Offline Production Evaluation Packet

This packet is a deterministic, standard-library lab for Point 5 of the
TestNeural LLM Academy curriculum. It connects trace integrity, sampling,
human feedback, drift, alerts, cost, latency and operational reliability over
the same fictional support-assistant incident.

The fixtures are synthetic. They are not Langfuse exports, production
observations, customer records or provider measurements.

## Run the guided packet

From the repository root:

```bash
python3 phase-5-production-eval/production-evaluation/m14_production_eval.py
python3 -m unittest discover \
  -s phase-5-production-eval/production-evaluation \
  -p 'test_*.py'
```

The runner reads `guided_fixture.json` and writes:

- `results/m14_production_results.json`
- `results/m14_production_report.html`
- `results/m14_production_terminal.txt`

The guided fixture contains complete and incomplete traces, broken parents,
failed tool calls, an unredacted payload, telemetry delivery failure, four
sampling windows, delayed and disagreeing feedback, alert events, model and
prompt versions, token records and missing latency measurements.

## Run the independent packet

```bash
python3 phase-5-production-eval/production-evaluation/m14_production_eval.py \
  --fixture phase-5-production-eval/production-evaluation/independent_fixture.json \
  --json-out /tmp/m14-independent.json \
  --html-out /tmp/m14-independent.html \
  --terminal-out /tmp/m14-independent.txt
```

Learners classify each finding, defend the sampling denominator, route alert
ownership, distinguish model quality from telemetry/operations and propose a
versioned regression case.

The verified independent artifacts are also checked in:

- `results/m14_independent_results.json`
- `results/m14_independent_report.html`
- `results/m14_independent_terminal.txt`

## Status semantics

- `PASS`: expected evidence or decision behavior was observed.
- `FAIL`: usable evidence contradicted a quality, privacy, drift, alert or
  decision assertion.
- `ERROR`: telemetry or execution infrastructure prevented reliable evidence.
- `SKIPPED`: planned evidence is not available yet, such as delayed feedback.
- `NOT_APPLICABLE`: the metric cannot be evaluated without inventing a
  denominator, such as quality after an unrecovered tool failure.

Missing timing and token values are retained as missing. Failed requests,
poor-quality answers and evaluator infrastructure errors are separate
dimensions. The packet intentionally does not calculate one aggregate quality
score.

## Optional real integration

The lesson documents Langfuse Lite and hosted/self-hosted boundaries using the
existing M14-T01/T02/T03 walkthroughs. The standard-library packet does not
require Langfuse, Docker, credentials, a model or network access. No new
real-service integration is claimed by this packet. Any optional Langfuse
replay must use loopback, fictional records, local placeholder keys and a
fresh scratch database.
