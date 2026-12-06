"""Prepare disabled automation drafts; never write configuration."""
import copy
from . import automation_validation

async def prepare(hass, args, exists):
    await automation_validation.preview(hass, args)
    key = args["automation_id"]
    if await exists(key):
        raise ValueError("Automation ID already exists")
    draft = copy.deepcopy(args["config"])
    draft["id"] = key
    draft["initial_state"] = False
    await automation_validation.preview(hass, {"automation_id": key, "config": draft})
    return {"automation_id": key, "config": draft, "saved": False, "activated": False}
