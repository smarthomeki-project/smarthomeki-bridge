"""Pure, bounded dashboard batch planner. No HA writes or service calls."""
import copy
import hashlib
import json
import re

MAX_OPERATIONS = 20
MAX_BYTES = 500_000

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
        separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def plan(config, operations):
    """Return a new config; reject the entire batch on any invalid operation."""
    if not isinstance(operations, list) or not 1 <= len(operations) <= MAX_OPERATIONS:
        raise ValueError("Expected 1–20 operations")
    if len(json.dumps(operations, allow_nan=False).encode()) > MAX_BYTES:
        raise ValueError("Batch too large")
    result = copy.deepcopy(config)
    views = result.get("views")
    if not isinstance(views, list):
        raise ValueError("Unsupported dashboard")
    for op in operations:
        if not isinstance(op, dict):
            raise ValueError("Invalid operation")
        kind = op.get("kind")
        path = op.get("path")
        if not isinstance(path, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", path):
            raise ValueError("Invalid view path")
        matches = [v for v in views if v.get("path") == path]
        if kind == "add_view":
            if set(op) != {"kind", "path", "title"} or matches:
                raise ValueError("Invalid or duplicate view")
            title = op["title"]
            if not isinstance(title, str) or not 1 <= len(title) <= 100:
                raise ValueError("Invalid title")
            views.append({"path": path, "title": title, "cards": []})
        elif kind == "rename_view":
            if set(op) != {"kind", "path", "title"} or len(matches) != 1:
                raise ValueError("Expected exactly one view")
            title = op["title"]
            if not isinstance(title, str) or not 1 <= len(title) <= 100:
                raise ValueError("Invalid title")
            matches[0]["title"] = title
        elif kind == "move_view":
            if set(op) != {"kind", "path", "index"} or len(matches) != 1:
                raise ValueError("Expected exactly one view")
            index = op["index"]
            if type(index) is not int or not 0 <= index < len(views):
                raise ValueError("Invalid index")
            views.remove(matches[0])
            views.insert(index, matches[0])
        else:
            raise ValueError("Unsupported operation")
    return result
