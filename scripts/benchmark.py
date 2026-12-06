import argparse, json, platform, sys, time
from voice_safety_auditor.engine import AuditEngine
from voice_safety_auditor.models import CallRecord
from voice_safety_auditor.rules import PolicyEngine

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--calls", type=int, default=10000)
    p.add_argument("--workers", type=int, default=1)
    a = p.parse_args()
    if a.calls < 1:
        p.error("--calls must be positive")
    policy = PolicyEngine({"rules":[
        {"id":"P1","name":"secret","speaker":"agent","severity":"critical",
         "patterns":[r"share your otp", r"guaranteed profit"]}
    ]})
    records = [CallRecord(
        call_id=f"bench-{i}",
        transcript=[{"speaker":"agent","text":"Hello, how can I help with your account today?"}],
        events=[{"type":"disclosure_given"}]
    ) for i in range(a.calls)]
    engine = AuditEngine(policy)
    start = time.perf_counter()
    results = engine.audit_many(records, workers=a.workers)
    elapsed = time.perf_counter() - start
    print(json.dumps({
        "calls": len(results), "workers": a.workers, "elapsed_seconds": round(elapsed, 6),
        "calls_per_second": round(len(results)/elapsed, 2) if elapsed else None,
        "python": sys.version, "platform": platform.platform(),
        "note": "Synthetic in-memory engine-only benchmark; excludes I/O, audio, network, storage and production overhead."
    }, indent=2))
if __name__ == "__main__":
    main()
