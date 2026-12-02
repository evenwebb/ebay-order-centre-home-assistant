"""Share one Order Centre request across the integration entities."""
from datetime import timedelta
import logging

from homeassistant.const import Platform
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
            if finance_token:
                try:
                    return await fetch_overview(session, url, finance_token, details=True, finance=True)
                except (InvalidToken, AccountUnavailable):
                    pass
            return await fetch_overview(session, url, entry.data["token"], details=True)
        except (AccountUnavailable, ConnectionFailed, InvalidToken) as exc:
            raise UpdateFailed("Check the Order Centre address and token") from exc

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
