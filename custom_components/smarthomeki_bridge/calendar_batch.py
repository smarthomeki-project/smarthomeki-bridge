"""Read-only preflight for family calendar creation batches."""
from datetime import datetime
from zoneinfo import ZoneInfo
import copy

async def preview(hass, args, validate):
    if not isinstance(args, dict) or set(args) != {"events"}:
        raise ValueError("Expected events")
    events = args["events"]
    if not isinstance(events, list) or not 1 <= len(events) <= 20:
        raise ValueError("Expected 1–20 events")
    zone = ZoneInfo(hass.config.time_zone)
    now = datetime.now(zone)
    seen = []
    draft = copy.deepcopy(events)
    for event in draft:
        if not isinstance(event, dict) or set(event) != {"summary", "start", "end"}:
            raise ValueError("Invalid event fields")
        if not all(isinstance(v, str) for v in event.values()):
            raise ValueError("Invalid event values")
        start = datetime.fromisoformat(event["start"])
        end = datetime.fromisoformat(event["end"])
        start = start.replace(tzinfo=zone) if start.tzinfo is None else start.astimezone(zone)
        end = end.replace(tzinfo=zone) if end.tzinfo is None else end.astimezone(zone)
        if (len(event["start"]) == 10 and start.date() < now.date()) or (len(event["start"]) != 10 and start < now):
            raise ValueError("Past event")
        if any(title == event["summary"].strip().casefold() and start < old_end and old_start < end for title, old_start, old_end in seen):
            raise ValueError("Overlapping duplicate in batch")
        await validate(hass, "calendar_event", event)
        seen.append((event["summary"].strip().casefold(), start, end))
    return {"valid": True, "saved": False, "count": len(draft), "events": draft}


async def execute(hass, args, validate, create):
    """Preflight all events, then stop on first uncertain write."""
    checked = await preview(hass, args, validate)
    completed = []
    for index, event in enumerate(checked["events"]):
        try:
            await validate(hass, "calendar_event", event)
        except Exception:
            return {"status": "partial" if completed else "failed",
                    "completed": completed, "blocked_index": index,
                    "remaining": list(range(index, checked["count"]))}
        try:
            await create(event)
        except Exception:
            return {"status": "uncertain", "completed": completed,
                    "uncertain_index": index,
                    "remaining": list(range(index + 1, checked["count"]))}
        completed.append(index)
    return {"status": "executed", "completed": completed, "remaining": []}
