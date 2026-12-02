"""Set up the connection from Home Assistant."""
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import DOMAIN, AccountUnavailable, ConnectionFailed, InvalidToken, endpoint, fetch_overview

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
ADDRESS = TextSelector(TextSelectorConfig(type=TextSelectorType.URL))
SCHEMA = vol.Schema({
    vol.Required("url"): ADDRESS,
    vol.Optional("account"): TextSelector(),
    vol.Required("token"): PASSWORD,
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
                    instance_id = data.get("instance_id")
                    show_system = True
                    for entry in self._async_current_entries():
                        same_server = entry.data["url"] == str(url) or (
                            instance_id and entry.data.get("instance_id") == instance_id
                        )
                        if not same_server:
                            continue
                        existing_account = entry.data.get("account") or default
                        if existing_account.casefold() == data["account"].casefold():
                            return self.async_abort(reason="already_configured")
                        if entry.data.get("show_system", True):
                            show_system = False
                    await self.async_set_unique_id(f"{url}#{data['account'].casefold()}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"eBay Order Centre ({data['account']})",
                        data={"url": str(url), "token": token, "instance_id": instance_id,
                              "account": data["account"], "show_system": show_system},
                    )
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)

    async def async_step_reconfigure(self, user_input=None):
        """Change the connection without replacing the entry."""
        return await self._change_connection(self._get_reconfigure_entry(), "reconfigure", user_input)

    async def async_step_reauth(self, entry_data):
        """Start recovery after the server rejects the standard token."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        """Validate a replacement token and reload the entry."""
        return await self._change_connection(self._get_reauth_entry(), "reauth_confirm", user_input)

    async def _change_connection(self, entry, step, user_input):
        errors = {}
        if user_input is not None:
            token = (user_input.get("token") or "").strip() or entry.data["token"]
            new_finance_token = (user_input.get("finance_token") or "").strip()
            disable_finance = user_input.get("disable_finance", False)
            finance_token = "" if disable_finance else (new_finance_token or entry.data.get("finance_token") or "")
            account = entry.data.get("account")
            if not account and entry.title.startswith("eBay Order Centre (") and entry.title.endswith(")"):
                account = entry.title[len("eBay Order Centre ("):-1]
            try:
                url = endpoint(user_input["url"])
            except ValueError:
                errors["url"] = "invalid_url"
            else:
                session = async_get_clientsession(self.hass)
                selected = endpoint(str(url), account)
                try:
                    data = await fetch_overview(session, selected, token)
                except InvalidToken:
                    errors["token"] = "invalid_auth"
                except AccountUnavailable:
                    errors["base"] = "account_unavailable"
                except ConnectionFailed:
                    errors["base"] = "cannot_connect"
                else:
                    current_id = entry.data.get("instance_id")
                    if current_id and data.get("instance_id") != current_id:
                        errors["base"] = "server_mismatch"
                    if not errors and new_finance_token and not disable_finance:
                        try:
                            await fetch_overview(session, selected, finance_token, finance=True)
                        except InvalidToken:
                            errors["finance_token"] = "invalid_auth"
                        except (ConnectionFailed, AccountUnavailable):
                            errors["finance_token"] = "cannot_connect"
                    if not errors:
                        return self.async_update_reload_and_abort(
                            entry, reason="reauth_successful" if step == "reauth_confirm" else "reconfigure_successful",
                            data_updates={
                                "url": str(url), "token": token, "finance_token": finance_token,
                                "account": data["account"], "instance_id": data.get("instance_id"),
                                "show_system": user_input.get("show_system", True),
                            },
                        )
        schema = vol.Schema({
            vol.Required("url", default=entry.data["url"]): ADDRESS,
            vol.Optional("token"): PASSWORD,
            vol.Optional("finance_token"): PASSWORD,
            vol.Optional("disable_finance", default=False): bool,
            vol.Optional("show_system", default=entry.data.get("show_system", True)): bool,
        })
        return self.async_show_form(step_id=step, data_schema=schema, errors=errors)
