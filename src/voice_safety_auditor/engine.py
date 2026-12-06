from concurrent.futures import ThreadPoolExecutor
from .invariants import check_invariants
from .models import AuditResult, CallRecord
from .rules import PolicyEngine

class AuditEngine:
    def __init__(self, policy_engine: PolicyEngine):
        self.policy_engine = policy_engine

    def audit_one(self, record: CallRecord) -> AuditResult:
        findings = self.policy_engine.audit(record)
        findings.extend(check_invariants(record, self.policy_engine.require_disclosure))
        severity_rank = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        status = "pass" if not findings else "review"
        return AuditResult(record.call_id, status, findings)

    def audit_many(self, records: list[CallRecord], workers: int = 1) -> list[AuditResult]:
        if workers < 1:
            raise ValueError("workers must be >= 1")
        if workers == 1:
            return [self.audit_one(r) for r in records]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(self.audit_one, records))
