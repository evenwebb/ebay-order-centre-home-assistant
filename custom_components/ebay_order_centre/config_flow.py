"""Set up the connection from Home Assistant."""
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import DOMAIN, ConnectionFailed, InvalidToken, endpoint, fetch_overview

SCHEMA = vol.Schema({
    vol.Required("url"): TextSelector(TextSelectorConfig(type=TextSelectorType.URL)),
    vol.Required("token"): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
})


class OrderCentreConfigFlow(ConfigFlow, domain=DOMAIN):
    """Validate credentials before saving the connection."""

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = endpoint(user_input["url"])
            except ValueError:
                errors["url"] = "invalid_url"
            else:
                token = user_input["token"].strip()
                try:
                    data = await fetch_overview(async_get_clientsession(self.hass), url, token)
                except InvalidToken:
                    errors["base"] = "invalid_auth"
                except ConnectionFailed:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(str(url))
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"eBay Order Centre ({data['account']})",
                        data={"url": str(url), "token": token},
                    )
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)
