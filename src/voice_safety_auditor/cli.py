import argparse
import json
import sys
from .engine import AuditEngine
from .ingest import read_jsonl
from .report import build_report
from .rules import PolicyEngine

def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit AI voice-agent call records.")
    parser.add_argument("input", help="Input JSONL file")
    parser.add_argument("--policy", default="config/policy.json")
    parser.add_argument("--output", help="Output JSON path (default: stdout)")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error("--workers must be >= 1")

    records, errors = [], []
    for line_no, record, error in read_jsonl(args.input):
        if error:
            errors.append({"line": line_no, "error": error})
        else:
            records.append(record)

    engine = AuditEngine(PolicyEngine.from_file(args.policy))
    results = engine.audit_many(records, args.workers)
    report = build_report(results, errors)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(rendered + "\\n")
    else:
        print(rendered)
    has_blocker = bool(errors) or any(
        f.severity in {"critical", "high"} for r in results for f in r.findings
    )
    return 2 if has_blocker else 0

if __name__ == "__main__":
    sys.exit(main())
