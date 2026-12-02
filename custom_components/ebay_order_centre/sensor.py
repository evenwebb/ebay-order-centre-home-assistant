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
        value = self.coordinator.data.get(self._section, {}).get(self._field)
        if self.device_class == SensorDeviceClass.TIMESTAMP:
            return parse_datetime(value) if isinstance(value, str) else None
        return value if type(value) is int else None
