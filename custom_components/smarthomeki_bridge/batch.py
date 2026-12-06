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
        elif kind == "remove_view":
            if set(op) != {"kind", "path", "old_view"} or len(matches) != 1:
                raise ValueError("Expected exactly one view")
            if len(views) <= 1 or matches[0] != op["old_view"]:
                raise ValueError("Cannot remove last or changed view")
            views.remove(matches[0])
        elif kind == "move_card":
            if set(op) != {"kind", "path", "section", "old_card", "index"} or len(matches) != 1:
                raise ValueError("Invalid card move")
            view = matches[0]
            section = op["section"]
            if section is None:
                cards = view.get("cards")
            else:
                sections = view.get("sections")
                if not isinstance(sections, list) or type(section) is not int or not 0 <= section < len(sections):
                    raise ValueError("Invalid section")
                cards = sections[section].get("cards")
            if not isinstance(cards, list):
                raise ValueError("Unsupported card container")
            indices = [i for i, card in enumerate(cards) if card == op["old_card"]]
            index = op["index"]
            if len(indices) != 1 or type(index) is not int or not 0 <= index < len(cards):
                raise ValueError("Invalid card or destination")
            cards.insert(index, cards.pop(indices[0]))
        elif kind in ("add_card", "replace_card", "remove_card"):
            required = {"kind", "path", "section"}
            if kind != "add_card":
                required.add("old_card")
            if kind != "remove_card":
                required.add("card")
            if set(op) != required or len(matches) != 1:
                raise ValueError("Invalid card operation")
            view = matches[0]
            section = op["section"]
            if section is None:
                cards = view.get("cards")
            else:
                sections = view.get("sections")
                if not isinstance(sections, list) or type(section) is not int or not 0 <= section < len(sections):
                    raise ValueError("Invalid section")
                cards = sections[section].get("cards")
            if not isinstance(cards, list):
                raise ValueError("Unsupported card container")
            if kind != "remove_card":
                card = op["card"]
                if not isinstance(card, dict) or not isinstance(card.get("type"), str) or not card["type"] or len(json.dumps(card).encode()) > 50000:
                    raise ValueError("Invalid card")
            if kind == "add_card":
                cards.append(copy.deepcopy(card))
            else:
                indices = [i for i, existing in enumerate(cards) if existing == op["old_card"]]
                if len(indices) != 1:
                    raise ValueError("Expected exactly one original card")
                if kind == "remove_card":
                    cards.pop(indices[0])
                else:
                    cards[indices[0]] = copy.deepcopy(card)
        else:
            raise ValueError("Unsupported operation")
    return result
