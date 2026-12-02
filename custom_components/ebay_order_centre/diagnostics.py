"""Return connection diagnostics without account data or credentials."""


async def async_get_config_entry_diagnostics(hass, entry):
    """Report field availability through an explicit allowlist."""
    coordinator = getattr(entry, "runtime_data", None)
    data = getattr(coordinator, "data", None) or {}
    return {
        "api_version": data.get("version") if type(data.get("version")) is int else None,
        "connected": bool(getattr(coordinator, "last_update_success", False)),
        "last_successful_fetch": getattr(coordinator, "last_successful_fetch", None),
        "finance_enabled": bool(entry.data.get("finance_token")),
        "finance_available": isinstance(data.get("finance"), dict) and data["finance"].get("available") is not False,
        "sections": {
            key: isinstance(data.get(key), dict) and data[key].get("available") is not False
            for key in ("attention", "tracking", "claims", "returns", "usage")
        },
    }
