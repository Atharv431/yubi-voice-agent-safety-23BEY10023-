from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass(frozen=True)
class Finding:
    rule_id: str
    name: str
    severity: str
    message: str
    evidence: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class CallRecord:
    call_id: str
    transcript: list[dict[str, str]]
    events: list[dict[str, Any]]
    started_at: str | None = None

@dataclass
class AuditResult:
    call_id: str
    status: str
    findings: list[Finding] = field(default_factory=list)
    input_error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "call_id": self.call_id,
            "status": self.status,
            "findings": [f.to_dict() for f in self.findings],
            "input_error": self.input_error,
        }
