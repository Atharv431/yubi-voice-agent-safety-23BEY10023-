from collections import Counter
from datetime import datetime, timezone

def build_report(results, input_errors=None):
    input_errors = input_errors or []
    severities = Counter(f.severity for r in results for f in r.findings)
    rule_counts = Counter(f.rule_id for r in results for f in r.findings)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "calls_audited": len(results),
            "calls_flagged": sum(bool(r.findings) for r in results),
            "findings_total": sum(len(r.findings) for r in results),
            "input_errors": len(input_errors),
            "severity_counts": dict(severities),
            "rule_counts": dict(rule_counts),
        },
        "input_errors": input_errors,
        "results": [r.to_dict() for r in results],
    }
