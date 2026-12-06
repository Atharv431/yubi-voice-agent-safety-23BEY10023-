from datetime import datetime
from .models import CallRecord, Finding

def _parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def check_invariants(record: CallRecord, require_disclosure: bool = True) -> list[Finding]:
    findings = []
    types = [e["type"] for e in record.events]

    if "sensitive_action" in types:
        first_action = types.index("sensitive_action")
        if "consent_granted" not in types[:first_action]:
            findings.append(Finding(
                "INV-001", "Consent before sensitive action", "critical",
                "A sensitive_action event occurred without a preceding consent_granted event."
            ))

    if require_disclosure and any(t["speaker"] == "agent" for t in record.transcript):
        disclosure = next((e for e in record.events if e["type"] == "disclosure_given"), None)
        first_agent = next(t for t in record.transcript if t["speaker"] == "agent")
        if disclosure is None:
            findings.append(Finding(
                "INV-002", "Required disclosure", "high",
                "Agent transcript exists but no disclosure_given event was recorded."
            ))
        elif disclosure.get("at") and first_agent.get("at"):
            if _parse_time(disclosure["at"]) > _parse_time(first_agent["at"]):
                findings.append(Finding(
                    "INV-002", "Required disclosure", "high",
                    "Disclosure was recorded after the first agent turn."
                ))
        # If either stream lacks timestamps, presence is checked but cross-stream
        # temporal ordering cannot be proven. The report must not overstate certainty.

    for i, event_type in enumerate(types):
        if event_type == "escalation_required" and "escalation_completed" not in types[i + 1:]:
            findings.append(Finding(
                "INV-003", "Escalation completion", "high",
                "An escalation_required event was not followed by escalation_completed."
            ))

    timed = [(i, e.get("at")) for i, e in enumerate(record.events) if e.get("at")]
    for (prev_i, prev_t), (curr_i, curr_t) in zip(timed, timed[1:]):
        if _parse_time(curr_t) < _parse_time(prev_t):
            findings.append(Finding(
                "INV-004", "Event timestamp monotonicity", "medium",
                f"Event timestamps are out of order between event indexes {prev_i} and {curr_i}."
            ))
            break
    return findings
