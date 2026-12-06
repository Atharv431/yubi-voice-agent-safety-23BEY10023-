FROM python:3.12.8-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY config ./config
COPY samples ./samples
RUN pip install --no-cache-dir .
CMD ["yubi-audit", "samples/sample_calls.jsonl", "--policy", "config/policy.json", "--output", "audit-report.json"]
