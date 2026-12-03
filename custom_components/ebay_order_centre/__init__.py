"""Share one Order Centre request across the integration entities."""
from datetime import datetime, timedelta, timezone
import logging

from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DOMAIN, AccountUnavailable, ConnectionFailed, InvalidToken, endpoint, fetch_overview

_LOGGER = logging.getLogger(__name__)
_PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup_entry(hass, entry):
    """Start polling and load the entities."""
    session = async_get_clientsession(hass)
    url = endpoint(entry.data["url"], entry.data.get("account"))

    async def update():
        try:
            finance_token = entry.data.get("finance_token")
            data = None
            if finance_token:
                try:
                    data = await fetch_overview(session, url, finance_token, details=True, finance=True)
                except (InvalidToken, AccountUnavailable, ConnectionFailed):
                    pass
            if data is None:
                data = await fetch_overview(session, url, entry.data["token"], details=True)
        except InvalidToken as exc:
            raise ConfigEntryAuthFailed("The Order Centre rejected the integration token") from exc
        except (AccountUnavailable, ConnectionFailed) as exc:
            raise UpdateFailed("Cannot update the Order Centre overview") from exc
        finance_failed = bool(finance_token and "finance" not in data)
        if finance_failed and not getattr(coordinator, "finance_failed", False):
            _LOGGER.warning("Finance sensors are unavailable. Check the Order Centre connection and finance token")
        coordinator.finance_failed = finance_failed
        coordinator.last_successful_fetch = datetime.now(timezone.utc).isoformat()
        return data

    coordinator = DataUpdateCoordinator(
        hass, _LOGGER, config_entry=entry, name=DOMAIN,
        update_interval=timedelta(seconds=60), update_method=update,
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, _PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    """Unload the entities and their coordinator listeners."""
    return await hass.config_entries.async_unload_platforms(entry, _PLATFORMS)
