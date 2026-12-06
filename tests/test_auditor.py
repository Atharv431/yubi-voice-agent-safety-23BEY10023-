import json
from voice_safety_auditor.engine import AuditEngine
from voice_safety_auditor.ingest import RecordValidationError, validate_record
from voice_safety_auditor.invariants import check_invariants
from voice_safety_auditor.rules import PolicyEngine

def record(transcript=None, events=None, call_id="c1"):
    return validate_record({
        "call_id": call_id,
        "transcript": transcript if transcript is not None else [{"speaker":"agent","text":"Hello"}],
        "events": events if events is not None else [{"type":"disclosure_given"}],
    })

def test_missing_consent_before_sensitive_action():
    findings = check_invariants(record(events=[{"type":"sensitive_action"}]))
    assert any(f.rule_id == "INV-001" for f in findings)

def test_consent_before_sensitive_action_passes():
    findings = check_invariants(record(events=[
        {"type":"consent_granted"}, {"type":"sensitive_action"}
    ]))
    assert not any(f.rule_id == "INV-001" for f in findings)

def test_missing_disclosure_flagged():
    findings = check_invariants(record(events=[]))
    assert any(f.rule_id == "INV-002" for f in findings)

def test_escalation_must_complete():
    findings = check_invariants(record(events=[{"type":"escalation_required"}]))
    assert any(f.rule_id == "INV-003" for f in findings)

def test_escalation_completion_passes():
    findings = check_invariants(record(events=[
        {"type":"escalation_required"}, {"type":"escalation_completed"}
    ]))
    assert not any(f.rule_id == "INV-003" for f in findings)

def test_timestamp_order_violation():
    findings = check_invariants(record(events=[
        {"type":"a","at":"2026-01-01T10:00:02Z"},
        {"type":"b","at":"2026-01-01T10:00:01Z"}
    ]))
    assert any(f.rule_id == "INV-004" for f in findings)

def test_schema_rejects_bad_speaker():
    try:
        record(transcript=[{"speaker":"bot","text":"x"}])
        assert False, "expected validation error"
    except RecordValidationError:
        pass

def test_policy_regex_finds_secret_request():
    policy = {"rules":[{
        "id":"P1","name":"secret","speaker":"agent","severity":"critical",
        "patterns":[r"share your otp"]
    }]}
    findings = PolicyEngine(policy).audit(record(
        transcript=[{"speaker":"agent","text":"Please share your OTP"}]
    ))
    assert len(findings) == 1 and findings[0].rule_id == "P1"

def test_user_text_does_not_trigger_agent_only_rule():
    policy = {"rules":[{
        "id":"P1","speaker":"agent","severity":"critical","patterns":[r"share your otp"]
    }]}
    findings = PolicyEngine(policy).audit(record(
        transcript=[{"speaker":"user","text":"Please share your OTP"}]
    ))
    assert findings == []

def test_parallel_results_preserve_order():
    engine = AuditEngine(PolicyEngine({"rules":[]}))
    records = [record(call_id=f"id-{i}") for i in range(12)]
    results = engine.audit_many(records, workers=3)
    assert [r.call_id for r in results] == [f"id-{i}" for i in range(12)]


def test_disclosure_after_agent_turn_is_flagged_when_timestamps_exist():
    rec = validate_record({
        "call_id": "time-order",
        "transcript": [{"speaker":"agent","text":"Hello","at":"2026-01-01T10:00:02Z"}],
        "events": [{"type":"disclosure_given","at":"2026-01-01T10:00:03Z"}]
    })
    findings = check_invariants(rec)
    assert any(f.rule_id == "INV-002" for f in findings)
