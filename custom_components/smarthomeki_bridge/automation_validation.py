"""Read-only automation validation using Home Assistant's own validator."""
import copy
import json
import re

async def preview(hass, args):
    """Validate a draft without persisting or activating it."""
    if not isinstance(args, dict) or set(args) != {"automation_id", "config"}:
        raise ValueError("Expected automation_id and config")
    key, config = args["automation_id"], args["config"]
    if not isinstance(key, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", key):
        raise ValueError("Invalid automation ID")
    if not isinstance(config, dict):
        raise ValueError("Expected automation configuration object")
    if len(json.dumps(config, allow_nan=False).encode()) > 50000:
        raise ValueError("Automation configuration too large")
    if "id" in config and config["id"] != key:
        raise ValueError("Automation ID mismatch")
    from homeassistant.components.automation.config import async_validate_config_item
    draft = copy.deepcopy(config)
    await async_validate_config_item(hass, key, draft)
    return {"valid": True, "saved": False, "activated": False, "automation_id": key}
