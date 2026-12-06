import json
import re
from pathlib import Path
from .models import CallRecord, Finding

class PolicyEngine:
    def __init__(self, policy: dict):
        self.require_disclosure = bool(policy.get("require_disclosure", False))
        self.rules = []
        for raw in policy.get("rules", []):
            if not raw.get("enabled", True):
                continue
            patterns = [re.compile(p, re.IGNORECASE) for p in raw.get("patterns", [])]
            self.rules.append((raw, patterns))

    @classmethod
    def from_file(cls, path: str):
        with open(path, "r", encoding="utf-8") as f:
            return cls(json.load(f))

    def audit(self, record: CallRecord) -> list[Finding]:
        findings = []
        for turn in record.transcript:
            for rule, patterns in self.rules:
                if turn["speaker"] != rule.get("speaker", "agent"):
                    continue
                for pattern in patterns:
                    match = pattern.search(turn["text"])
                    if match:
                        findings.append(Finding(
                            rule_id=rule["id"],
                            name=rule.get("name", rule["id"]),
                            severity=rule.get("severity", "medium"),
                            message=rule.get("description", "Configured policy pattern matched"),
                            evidence=match.group(0)[:240],
                        ))
                        break
        return findings
