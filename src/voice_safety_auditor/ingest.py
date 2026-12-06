import json
from datetime import datetime
from typing import Any, Iterator
from .models import CallRecord

class RecordValidationError(ValueError):
    pass

def _valid_iso(value: Any, field: str) -> None:
    if value is None:
        return
    if not isinstance(value, str):
        raise RecordValidationError(f"{field} must be an ISO-8601 string")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RecordValidationError(f"{field} is not valid ISO-8601") from exc

def validate_record(obj: Any) -> CallRecord:
    if not isinstance(obj, dict):
        raise RecordValidationError("record must be a JSON object")
    call_id = obj.get("call_id")
    if not isinstance(call_id, str) or not call_id.strip():
        raise RecordValidationError("call_id must be a non-empty string")
    transcript = obj.get("transcript")
    events = obj.get("events")
    if not isinstance(transcript, list) or not isinstance(events, list):
        raise RecordValidationError("transcript and events must be arrays")
    normalized_transcript = []
    for i, turn in enumerate(transcript):
        if not isinstance(turn, dict) or turn.get("speaker") not in {"agent", "user"} or not isinstance(turn.get("text"), str):
            raise RecordValidationError(f"transcript[{i}] requires speaker agent/user and string text")
        _valid_iso(turn.get("at"), f"transcript[{i}].at")
        normalized = {"speaker": turn["speaker"], "text": turn["text"]}
        if turn.get("at") is not None:
            normalized["at"] = turn["at"]
        normalized_transcript.append(normalized)
    normalized_events = []
    for i, event in enumerate(events):
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise RecordValidationError(f"events[{i}] requires string type")
        _valid_iso(event.get("at"), f"events[{i}].at")
        normalized_events.append(dict(event))
    _valid_iso(obj.get("started_at"), "started_at")
    return CallRecord(call_id, normalized_transcript, normalized_events, obj.get("started_at"))

def read_jsonl(path: str) -> Iterator[tuple[int, CallRecord | None, str | None]]:
    with open(path, "r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                yield line_no, validate_record(obj), None
            except (json.JSONDecodeError, RecordValidationError) as exc:
                yield line_no, None, str(exc)
