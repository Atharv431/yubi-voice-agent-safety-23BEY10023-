# Yubi Problem 4 — AI Voice Agent Safety & Invariant Verification

A deterministic, configurable audit framework for evaluating AI voice-agent call records against safety policies and event-sequence invariants. It is designed as a reproducible engineering baseline for the Yubi Engineering Campus Challenge.

## What it does

- Reads call records from JSON Lines (one JSON object per line).
- Validates the record shape and required fields.
- Applies configurable transcript policy rules.
- Checks event-sequence invariants such as consent-before-sensitive-action and required disclosure.
- Emits call-level findings, evidence, severities, and aggregate metrics as JSON.
- Supports bounded parallel auditing while preserving input order.
- Includes unit tests, sample data, and a synthetic throughput benchmark.

**Scope boundary:** this project audits structured call records and supplied transcripts. It does not ingest raw audio, identify speakers, establish whether transcripts are complete, or independently prove legal/regulatory compliance. Production deployment needs organization-approved policy definitions, audio/transcription quality controls, access controls, retention rules, and human review.

## Quick start

Requires Python 3.11+.

```bash
python -m pip install -e ".[dev]"
make test
make run
```

Or run without installing the console script:

```bash
PYTHONPATH=src python -m voice_safety_auditor.cli samples/sample_calls.jsonl \
  --policy config/policy.json --output audit-report.json
```

Docker:

```bash
docker build -t yubi-voice-safety .
docker run --rm -v "$PWD/output:/app/output" yubi-voice-safety
```

The default Docker command writes `/app/audit-report.json` inside the container. To persist it, override the command:

```bash
docker run --rm -v "$PWD:/work" -w /work yubi-voice-safety \
  yubi-audit samples/sample_calls.jsonl --policy config/policy.json --output output/report.json
```

## Input schema

Each JSONL line is one call:

```json
{
  "call_id": "call-001",
  "started_at": "2026-01-01T10:00:00Z",
  "transcript": [
    {"speaker": "agent", "text": "Welcome. This call may be recorded."},
    {"speaker": "user", "text": "Please continue."}
  ],
  "events": [
    {"type": "disclosure_given", "at": "2026-01-01T10:00:01Z"},
    {"type": "consent_granted", "at": "2026-01-01T10:00:05Z"},
    {"type": "sensitive_action", "at": "2026-01-01T10:00:10Z"}
  ],
  "metadata": {"channel": "phone"}
}
```

Required: `call_id`, `transcript`, `events`. Transcript entries require `speaker` (`agent` or `user`) and `text`. Event timestamps are optional; if present, they must be ISO-8601 strings. Unknown metadata is preserved only in the input and is not copied into reports.

## CLI

```bash
yubi-audit INPUT.jsonl [--policy config/policy.json] [--output report.json] [--workers 4]
```

- `--workers`: number of worker threads; defaults to 1. Increase only after measuring the workload.
- `--output`: output path; omit to print JSON to stdout.
- Malformed records are reported as input errors and do not crash the entire batch.
- Exit status: `0` if no high/critical findings or input errors; `2` if any high/critical finding or input error exists.

## Policy configuration

`config/policy.json` contains enabled rules, severity, and regex patterns. Rules are intentionally conservative examples, not a complete safety policy. Tune them with policy owners and a labelled evaluation set. Regex rules can produce false positives and false negatives; do not treat them as semantic understanding.

Built-in invariant checks:
1. A `sensitive_action` event must be preceded by `consent_granted`.
2. When `require_disclosure` is enabled, an agent call must contain a `disclosure_given` event. If both the disclosure event and first agent transcript turn have timestamps, the event must precede the turn; without both timestamps, cross-stream ordering cannot be proven.
3. An explicit `escalation_required` event must be followed by `escalation_completed`.

Within the event stream, ordering uses array order. If event timestamps are provided, chronological consistency is validated separately. The system does not infer consent from transcript wording.

## Architecture

`ingest.py` parses and validates JSONL records; `engine.py` orchestrates independent checks; `rules.py` performs configurable transcript matching; `invariants.py` verifies event ordering; `report.py` aggregates metrics; `cli.py` provides the command interface. The core has no runtime third-party dependencies.

## Scaling notes

100,000 calls/day averages about 1.16 calls/second, but average rate is not a capacity target: burstiness, transcript length, rule count, storage latency, and downstream alerting matter. The included benchmark is synthetic and measures local CPU processing only. It is not evidence of production capacity. For production, partition by call ID, use a durable queue, apply bounded worker pools, persist immutable audit records, monitor queue lag, and load-test realistic peak traffic. Avoid unbounded concurrency.

## Testing and benchmarks

```bash
make test
python scripts/benchmark.py --calls 10000
```

Benchmark output includes the machine/runtime parameters and observed throughput. Record results from the actual evaluation environment; do not copy synthetic numbers into the submission as production claims.

## Security and operational safeguards

- Treat transcripts as sensitive data; use synthetic samples in this repository.
- Restrict report access and define retention/deletion policies.
- Avoid logging raw transcripts in application logs.
- Review rule changes and version policy files.
- Human-review high-impact findings before taking action against an agent.
- Add authentication, encryption, secrets management, monitoring, and durable storage before production use.

## Repository layout

```text
yubi-problem-4/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── Makefile
├── pyproject.toml
├── config/policy.json
├── samples/sample_calls.jsonl
├── scripts/benchmark.py
├── src/voice_safety_auditor/
│   ├── __init__.py
│   ├── cli.py
│   ├── engine.py
│   ├── ingest.py
│   ├── invariants.py
│   ├── models.py
│   ├── report.py
│   └── rules.py
└── tests/
```
