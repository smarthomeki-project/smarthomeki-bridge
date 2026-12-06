"""Discover native HA tools without invoking them."""
async def discover(hass, context):
    from homeassistant.helpers import llm
    if context is None or not context.user_id:
        raise ValueError("Authenticated user context required")
    user = await hass.auth.async_get_user(context.user_id)
    if user is None or not user.is_active or not user.is_admin:
        raise ValueError("Active administrator required")
    api = await llm.async_get_api(hass, "homeassistant", llm.LLMContext(
        platform="smarthomeki_bridge", context=context, language="*",
        assistant="conversation", device_id=None))
    return {"tools": sorted([
        {"name": tool.name, "read_only": tool.annotations.read_only,
         "destructive": tool.annotations.destructive,
         "open_world": tool.annotations.open_world}
        for tool in api.tools], key=lambda item: item["name"]),
        "executed": False}
