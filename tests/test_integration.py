"""Exercise the installed component in Home Assistant Core."""
import json
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ebay_order_centre.api import DOMAIN, ConnectionFailed, InvalidToken
from custom_components.ebay_order_centre.diagnostics import async_get_config_entry_diagnostics


def payload(account="Example shop"):
    return {
        "version": 1, "account": account, "instance_id": "demo-server",
        "dispatch": {"awaiting": 2}, "sync": {}, "printer": {"ready": True},
    }


async def test_existing_entry_preserves_entities_and_recovers(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, title="eBay Order Centre (Example shop)", data={
        "url": "http://orders.example/api/integrations/v1/overview", "token": "demo-token",
    })
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    old_entity = registry.async_get_or_create(
        "sensor", DOMAIN, f"{entry.entry_id}_dispatch_awaiting",
        config_entry=entry, suggested_object_id="existing_orders_waiting",
    )
    client = AsyncMock(return_value=payload())
    with patch("custom_components.ebay_order_centre.fetch_overview", client):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_dispatch_awaiting")
        assert entity_id == old_entity.entity_id
        assert hass.states.get(entity_id).state == "2"
        client.side_effect = ConnectionFailed
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == "unavailable"
        client.side_effect = None
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == "2"
        diagnostic = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
        assert "demo-token" not in diagnostic and "Example shop" not in diagnostic
        assert "orders.example" not in diagnostic and "demo-server" not in diagnostic


async def test_reconfigure_preserves_entry_and_restores_operations_without_finance(
    hass, enable_custom_integrations,
):
    entry = MockConfigEntry(domain=DOMAIN, title="eBay Order Centre (Example shop)", data={
        "url": "http://orders.example/api/integrations/v1/overview",
        "token": "old-token", "finance_token": "old-finance-token",
    })
    entry.add_to_hass(hass)
    client = AsyncMock(return_value=payload())
    with patch("custom_components.ebay_order_centre.config_flow.fetch_overview", client), patch(
        "custom_components.ebay_order_centre.fetch_overview", client,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id}
        )
        assert result["type"] is FlowResultType.FORM
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {
            "url": "http://new-address.example", "token": "replacement-token",
        })
        await hass.async_block_till_done()
        assert result["reason"] == "reconfigure_successful"
        assert hass.config_entries.async_get_entry(entry.entry_id) is entry
        assert entry.data["token"] == "replacement-token"
        assert entry.data["finance_token"] == "old-finance-token"
        assert entry.data["url"] == "http://new-address.example/api/integrations/v1/overview"


@pytest.mark.parametrize("finance_error", [InvalidToken, ConnectionFailed])
async def test_finance_failure_leaves_standard_connection_healthy(hass, enable_custom_integrations, finance_error):
    entry = MockConfigEntry(domain=DOMAIN, title="eBay Order Centre (Example shop)", data={
        "url": "http://orders.example", "token": "standard", "finance_token": "expired",
    })
    entry.add_to_hass(hass)
    data = payload()
    data["tracking"] = {"out_for_delivery": 0, "in_transit": 3}
    data["attention"] = {"buyer_messages_today": 0, "buyer_messages_7d": 4, "unread_buyer_conversations": 2}
    data["sync"] = {"last_success_at": "2026-10-25T01:15:00+01:00", "next_run_at": "2026-10-25 01:15:00"}
    client = AsyncMock(side_effect=[finance_error, data])
    with patch("custom_components.ebay_order_centre.fetch_overview", client):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.runtime_data.last_update_success
        assert entry.runtime_data.finance_failed
        assert "finance" not in entry.runtime_data.data
        registry = er.async_get(hass)
        for key, expected in (("out_for_delivery", "0"), ("in_transit", "3"), ("lifetime_tracked", "unknown")):
            entity = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_tracking_{key}")
            assert hass.states.get(entity).state == expected
        for key, expected in (("last_success_at", "00:15:00"), ("next_run_at", "01:15:00")):
            entity = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_sync_{key}")
            assert hass.states.get(entity).state == f"2026-10-25T{expected}+00:00"
        for key, expected in (("buyer_messages_today", "0"), ("buyer_messages_7d", "4"),
                              ("buyer_messages_30d", "unknown"), ("unread_buyer_conversations", "2")):
            entity = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_attention_{key}")
            assert hass.states.get(entity).state == expected


async def test_second_account_hides_its_copy_of_the_shared_sensors(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, data={
        "url": "http://orders.example/api/integrations/v1/overview", "token": "demo-token",
        "account": "First shop", "instance_id": "demo-server",
    })
    entry.add_to_hass(hass)
    client = AsyncMock(return_value=payload("Second shop"))
    with patch("custom_components.ebay_order_centre.config_flow.fetch_overview", client), patch(
        "custom_components.ebay_order_centre.fetch_overview", client,
    ):
        flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
        result = await hass.config_entries.flow.async_configure(flow["flow_id"], {
            "url": "http://same-server.example", "token": "demo-token", "account": "Second shop",
        })
        await hass.async_block_till_done()
        assert result["type"] is FlowResultType.CREATE_ENTRY
        second = result["result"]
        assert second.data["show_system"] is False
        registry = er.async_get(hass)
        assert registry.async_get_entity_id("sensor", DOMAIN, f"{second.entry_id}_dispatch_awaiting")
        assert registry.async_get_entity_id("binary_sensor", DOMAIN, f"{second.entry_id}_printer_ready") is None


async def test_reauth_replaces_token_without_recreating_entry(hass, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, title="eBay Order Centre (Example shop)", data={
        "url": "http://orders.example/api/integrations/v1/overview",
        "token": "expired-token", "account": "Example shop",
    })
    entry.add_to_hass(hass)
    client = AsyncMock(return_value=payload())
    with patch("custom_components.ebay_order_centre.config_flow.fetch_overview", client), patch(
        "custom_components.ebay_order_centre.fetch_overview", client,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "reauth", "entry_id": entry.entry_id}, data=entry.data,
        )
        assert result["step_id"] == "reauth_confirm"
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {
            "url": "http://orders.example", "token": "replacement-token",
        })
        await hass.async_block_till_done()
        assert result["reason"] == "reauth_successful"
        assert hass.config_entries.async_get_entry(entry.entry_id) is entry
        assert entry.data["token"] == "replacement-token"
