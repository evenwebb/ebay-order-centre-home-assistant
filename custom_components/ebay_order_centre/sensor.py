"""Dispatch counts and sync timestamps."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util.dt import parse_datetime


async def async_setup_entry(hass, entry, async_add_entities):
    """Add numeric and timestamp sensors."""
    async_add_entities([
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
        OverviewSensor(entry, "tracking", "exceptions", "Tracking exceptions"),
        OverviewSensor(entry, "tracking", "delivered_today", "Parcels delivered today"),
        OverviewSensor(entry, "claims", "lost_open", "Loss claims to review"),
        OverviewSensor(entry, "claims", "late_open", "Late delivery claims to review"),
        OverviewSensor(entry, "returns", "returns", "Returns opened last 30 days"),
        OverviewSensor(entry, "returns", "open_returns", "Open returns from last 30 days"),
        OverviewSensor(entry, "sync", "consecutive_failures", "Consecutive sync failures"),
        OverviewSensor(entry, "sync", "last_success_at", "Last successful sync", SensorDeviceClass.TIMESTAMP),
        OverviewSensor(entry, "sync", "next_run_at", "Next scheduled sync", SensorDeviceClass.TIMESTAMP),
    ])


class OverviewSensor(CoordinatorEntity, SensorEntity):
    """Expose a field from the shared overview."""

    def __init__(self, entry, section, field, name, device_class=None):
        super().__init__(entry.runtime_data)
        self._section = section
        self._field = field
        self._attr_name = f"{entry.title} {name}"
        self._attr_unique_id = f"{entry.entry_id}_{section}_{field}"
        self._attr_device_class = device_class

    @property
    def native_value(self):
        section = self.coordinator.data.get(self._section, {})
        if self._section == "returns":
            section = section.get("windows", {}).get("30", {})
        value = section.get(self._field)
        if self.device_class == SensorDeviceClass.TIMESTAMP:
            return parse_datetime(value) if isinstance(value, str) else None
        return value if type(value) is int else None
