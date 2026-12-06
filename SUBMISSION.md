# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Atharv Roshan Shah]
**Institution & Roll Identifier:** [VIT Bhopal University | 23BEY10023]
**GitHub Repository Link:** [https://github.com/Atharv431/yubi-voice-agent-safety-23BEY10023-/?utm_source=chatgpt.com]
**Target Commit Hash:** ca3a1e6e379e70c897edfab4226fff4879073a13

## 1. Problem Definition
Build a repeatable framework to audit autonomous voice-agent call records for configured policy violations and safety invariant failures at the assignment's stated scale of 100,000 daily calls. The implementation audits structured transcripts and event logs; it does not claim to validate raw audio or all legal requirements.

## 2. Solution Approach with use case
A call record enters through JSONL ingestion, is schema-validated, then independently evaluated by transcript rules and event-sequence invariants. Findings are combined into a call result and aggregated into a JSON report. A reviewer can trace each finding to a rule ID and evidence excerpt. Rule configuration separates policy choices from execution code.

Trade-off: deterministic rules are fast, explainable, and reproducible, but regex matching cannot reliably understand context, sarcasm, or paraphrases. A semantic model can be added as a separately measured review signal, not as an unverified replacement for hard invariants.

## 3. User Interface Design
The initial deliverable is a command-line interface and machine-readable JSON report. A dashboard is deliberately outside the first implementation scope; the report schema supports a later review UI.

## 4. System Architecture & Technical Approach
The system is divided into ingestion, models, policy rules, invariant verification, orchestration, reporting, and CLI modules. JSONL enables streaming input. Each call is audited independently; a bounded `ThreadPoolExecutor` supports parallel processing while `map` preserves input order. Regex rules are compiled once per engine. Event invariants use ordered event arrays and do not infer consent from transcript text.

## 5. Invariants, Concurrency & Edge Conditions
Implemented checks include consent before a sensitive action, required disclosure presence (and temporal precedence when both relevant timestamps are supplied), completion after an explicit escalation-required event, and chronological timestamp consistency when event timestamps are supplied. Malformed JSON and invalid records are isolated as input errors. Tests cover missing consent, ordering, escalation, malformed input, and deterministic output ordering. The implementation does not claim zero policy violations in an external call population.

## 6. Empirical Benchmarks & Performance Metrics

Benchmark command:
`python scripts/benchmark.py --calls 10000`

Measured results:
- Calls processed: 10,000
- Workers: 1
- Elapsed time: 0.021865 seconds
- Observed throughput: 457,343.57 calls/second
- Python version: 3.14.3
- Platform: Windows 11

Note: This is a synthetic, in-memory engine-only benchmark. It excludes file I/O, audio processing, network latency, storage, and production overhead. Results should not be interpreted as guaranteed production throughput.

## 7. Trade-Off Analysis & Scalability Limits
The design favors explainability and low dependency overhead over semantic breadth. At 10× throughput, likely bottlenecks are regex scanning, transcript size, report serialization, and downstream persistence. Remediation: partitioned durable queues, bounded worker pools, horizontal stateless workers, batched writes, indexed policy versions, and backpressure. Peak-load tests with representative transcript lengths are required before setting an SLA.

## 8. AI Assistance Audit Log

**Tools used:** ChatGPT for development guidance and troubleshooting; Visual Studio Code for editing; Python and pytest for implementation and testing; Docker for containerization; Git and GitHub for version control and submission.

**Flawed AI-generated logic and correction:** No specific AI-generated logic defect was identified and verified during development. Therefore, no unverified bug or correction is claimed. The implementation was validated using 11 automated tests, and Docker execution was checked separately.
