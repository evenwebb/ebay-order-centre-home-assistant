"""Set up the connection from Home Assistant."""
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import DOMAIN, AccountUnavailable, ConnectionFailed, InvalidToken, endpoint, fetch_overview

SCHEMA = vol.Schema({
    vol.Required("url"): TextSelector(TextSelectorConfig(type=TextSelectorType.URL)),
    vol.Optional("account"): TextSelector(),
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
                account = (user_input.get("account") or "").strip()
                try:
                    data = await fetch_overview(
                        async_get_clientsession(self.hass), endpoint(str(url), account), token,
                    )
                except InvalidToken:
                    errors["base"] = "invalid_auth"
                except AccountUnavailable:
                    errors["account"] = "account_unavailable"
                except ConnectionFailed:
                    errors["base"] = "cannot_connect"
                else:
                    default = data.get("default_account", data["account"])
                    for entry in self._async_current_entries():
                        existing_account = entry.data.get("account") or default
                        if entry.data["url"] == str(url) and existing_account.casefold() == data["account"].casefold():
                            return self.async_abort(reason="already_configured")
                    await self.async_set_unique_id(f"{url}#{data['account'].casefold()}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"eBay Order Centre ({data['account']})",
                        data={"url": str(url), "token": token,
                              "account": data["account"] if account else ""},
                    )
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)
