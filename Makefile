.PHONY: install test run benchmark
install:
	python -m pip install -e ".[dev]"
test:
	python -m pytest
run:
	yubi-audit samples/sample_calls.jsonl --policy config/policy.json --output audit-report.json
benchmark:
	python scripts/benchmark.py --calls 10000
