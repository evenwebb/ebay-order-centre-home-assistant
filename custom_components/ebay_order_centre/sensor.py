"""Dispatch counts and sync timestamps."""
from datetime import timezone

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util.dt import parse_datetime

from .devices import device_info, is_system_entity


async def async_setup_entry(hass, entry, async_add_entities):
    """Add numeric and timestamp sensors."""
    entities = [
        OverviewSensor(entry, "dispatch", "awaiting", "Orders awaiting dispatch"),
        OverviewSensor(entry, "dispatch", "overdue", "Orders overdue"),
        OverviewSensor(entry, "dispatch", "due_today", "Orders due today"),
        OverviewSensor(entry, "dispatch", "due_tomorrow", "Orders due tomorrow"),
        OverviewSensor(entry, "dispatch", "dispatched_today", "Orders dispatched today"),
        OverviewSensor(entry, "post_order", "open_cancellation_requests", "Open cancellation requests"),
        OverviewSensor(entry, "post_order", "open_item_not_received", "Open item not received inquiries"),
        OverviewSensor(entry, "orders", "today", "Orders today"),
        OverviewSensor(entry, "orders", "yesterday", "Orders yesterday"),
        OverviewSensor(entry, "orders", "last_7_days", "Orders last 7 days"),
        OverviewSensor(entry, "orders", "previous_7_days", "Orders previous 7 days"),
        OverviewSensor(entry, "orders", "last_30_days", "Orders last 30 days"),
        OverviewSensor(entry, "orders", "previous_30_days", "Orders previous 30 days"),
        OverviewSensor(entry, "orders", "total_cached", "Orders in local cache"),
        OverviewSensor(entry, "fulfilment", "printed", "Printed orders"),
        OverviewSensor(entry, "fulfilment", "not_printed", "Orders without a print record"),
        OverviewSensor(entry, "fulfilment", "with_tracking", "Orders with tracking"),
        OverviewSensor(entry, "fulfilment", "dispatched", "Dispatched orders"),
        OverviewSensor(entry, "fulfilment", "cancelled_or_refunded", "Cancelled or refunded orders"),
        OverviewSensor(entry, "post_order", "buyer_cancellations_30d", "Buyer cancellations last 30 days"),
        OverviewSensor(entry, "post_order", "refunds_30d", "Refunds last 30 days"),
        OverviewSensor(entry, "tracking", "awaiting_collection", "Parcels awaiting collection"),
        OverviewSensor(entry, "tracking", "active_monitored", "Parcels actively monitored"),
        OverviewSensor(entry, "tracking", "in_transit", "Parcels in transit"),
        OverviewSensor(entry, "tracking", "out_for_delivery", "Parcels out for delivery"),
        OverviewSensor(entry, "tracking", "tracking_pending", "Parcels awaiting tracking updates"),
        OverviewSensor(entry, "tracking", "lifetime_tracked", "Parcels tracked lifetime"),
        OverviewSensor(entry, "tracking", "lifetime_returned", "Parcels returned to sender lifetime"),
        OverviewSensor(entry, "tracking", "avg_delivery_calendar_days", "Second Class Signed For average calendar days", unit="d"),
        OverviewSensor(entry, "tracking", "first_attempt_delivery_rate_pct", "First attempt delivery rate", unit="%"),
        OverviewSensor(entry, "tracking", "exceptions", "Tracking exceptions"),
        OverviewSensor(entry, "tracking", "delivered_today", "Parcels delivered today"),
        OverviewSensor(entry, "claims", "lost_open", "Loss claims to review"),
        OverviewSensor(entry, "claims", "late_open", "Late delivery claims to review"),
        OverviewSensor(entry, "claims", "lost_claimed", "Loss claims marked claimed"),
        OverviewSensor(entry, "claims", "late_claimed", "Late delivery claims marked claimed"),
        OverviewSensor(entry, "returns", "returns", "Returns opened last 30 days"),
        OverviewSensor(entry, "returns", "open_returns", "Open returns from last 30 days"),
        OverviewSensor(entry, "returns", "refunded_orders", "Refunded orders with returns from last 30 days"),
        OverviewSensor(entry, "sync", "consecutive_failures", "Consecutive sync failures"),
        OverviewSensor(entry, "attention", "print_eligible", "Orders eligible to print"),
        OverviewSensor(entry, "attention", "unread_buyer_conversations", "Unread buyer conversations"),
        OverviewSensor(entry, "attention", "buyer_messages_today", "Buyer messages today"),
        OverviewSensor(entry, "attention", "buyer_messages_7d", "Buyer messages last 7 days"),
        OverviewSensor(entry, "attention", "buyer_messages_30d", "Buyer messages last 30 days"),
        OverviewSensor(entry, "claims", "next_loss_deadline_days", "Days until next loss claim deadline", unit="d"),
        OverviewSensor(entry, "tracking", "avg_delivery_working_days", "Second Class Signed For average working days", unit="d"),
        OverviewSensor(entry, "tracking", "avg_delivery_working_sample_count", "Second Class Signed For delivery sample"),
        OverviewSensor(entry, "claims", "late_total_90d", "Special Delivery parcels delivered late last 90 days"),
        OverviewSensor(entry, "tracking.by_service_90d.tracked_24", "within_estimate_pct", "Tracked 24 within estimate", unit="%"),
        OverviewSensor(entry, "tracking.by_service_90d.tracked_24", "estimate_sample", "Tracked 24 estimate sample"),
        OverviewSensor(entry, "tracking.by_service_90d.tracked_48", "within_estimate_pct", "Tracked 48 within estimate", unit="%"),
        OverviewSensor(entry, "tracking.by_service_90d.tracked_48", "estimate_sample", "Tracked 48 estimate sample"),
        OverviewSensor(entry, "sync", "minutes_since_success", "Minutes since last successful sync", unit="min"),
        OverviewSensor(entry, "usage", "daily_remaining", "eBay API calls remaining"),
        OverviewSensor(entry, "usage", "today_calls", "eBay API calls today"),
        OverviewSensor(entry, "usage", "daily_usage_pct", "eBay API daily usage", unit="%"),
        OverviewSensor(entry, "sync", "last_success_at", "Last successful sync", SensorDeviceClass.TIMESTAMP),
        OverviewSensor(entry, "sync", "next_run_at", "Next scheduled sync", SensorDeviceClass.TIMESTAMP),
    ]
    if entry.data.get("finance_token"):
        today = "finance.dashboard_sales.periods.today"
        week = "finance.dashboard_sales.periods.last_7_days"
        payout = "finance.payouts.latest"
        entities.extend([
            OverviewSensor(entry, today, "sales", "Sales today", currency_path="finance.currency"),
            OverviewSensor(entry, week, "sales", "Sales last 7 days", currency_path="finance.currency"),
            OverviewSensor(entry, "finance.dashboard_sales.periods.last_30_days", "sales", "Sales last 30 days",
                           currency_path="finance.currency"),
            OverviewSensor(entry, week, "change_pct", "Sales change versus previous 7 days", unit="%"),
            OverviewSensor(entry, week, "known_cost_profit", "Known-cost profit last 7 days",
                           currency_path="finance.currency"),
            OverviewSensor(entry, week, "profit_orders", "Orders covered by known-cost profit"),
            OverviewSensor(entry, week, "estimated_finance_orders", "Orders with estimated finance"),
            OverviewSensor(entry, payout, "amount", "Latest payout amount", currency_path=payout + ".currency"),
            OverviewSensor(entry, payout, "payout_date", "Latest payout date", SensorDeviceClass.TIMESTAMP),
            OverviewSensor(entry, "finance.funds", "available_funds", "Available eBay funds",
                           currency_path="finance.currency"),
            OverviewSensor(entry, "finance.funds", "on_hold_funds", "eBay funds on hold",
                           currency_path="finance.currency"),
            OverviewSensor(entry, "finance.returns.30", "seller_label_net", "Seller-paid return postage last 30 days",
                           currency_path="finance.returns_currency"),
        ])
    async_add_entities([
        entity for entity in entities
        if entry.data.get("show_system", True) or not entity._system_entity
    ])


class OverviewSensor(CoordinatorEntity, SensorEntity):
    """Expose a field from the shared overview."""

    def __init__(self, entry, section, field, name, device_class=None, unit=None, currency_path=None):
        super().__init__(entry.runtime_data)
        self._section = section
        self._field = field
        self._attr_name = f"{entry.title} {name}"
        self._attr_unique_id = f"{entry.entry_id}_{section}_{field}"
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._currency_path = currency_path
        self._system_entity = is_system_entity(section, field)
        self._attr_device_info = device_info(entry, section, field)

    def _read(self, path):
        value = self.coordinator.data
        for key in path.split("."):
            value = value.get(key) if isinstance(value, dict) else None
        return value

    @property
    def native_unit_of_measurement(self):
        if self._currency_path:
            return self._read(self._currency_path)
        return self._attr_native_unit_of_measurement

    @property
    def native_value(self):
        section = "returns.windows.30" if self._section == "returns" else self._section
        value = self._read(f"{section}.{self._field}")
        if self.device_class == SensorDeviceClass.TIMESTAMP:
            if not isinstance(value, str) or len(value.strip()) <= 10:
                return None
            try:
                parsed = parse_datetime(value.strip())
            except ValueError:
                return None
            if parsed is None:
                return None
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc)
        if self._currency_path and isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return None
        return value if type(value) in (int, float) else None
