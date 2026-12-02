"""Printer, queue and scheduler status."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity


async def async_setup_entry(hass, entry, async_add_entities):
    """Add status entities."""
    async_add_entities([
        OverviewStatus(entry, "sync", "stale", "Sync stale", BinarySensorDeviceClass.PROBLEM),
        OverviewStatus(entry, "sync", "quiet_hours", "Quiet hours"),
        OverviewStatus(entry, "printer", "queue_active", "Print queue active"),
        OverviewStatus(entry, "printer", "ready", "Printer ready"),
        OverviewStatus(entry, "attention", "printer_out_of_paper", "Printer out of paper", BinarySensorDeviceClass.PROBLEM),
        OverviewStatus(entry, "attention", "royal_mail_posting_disruption", "Royal Mail posting-area disruption", BinarySensorDeviceClass.PROBLEM),
    ])


class OverviewStatus(CoordinatorEntity, BinarySensorEntity):
    """Expose a boolean field while preserving unknown values."""

    def __init__(self, entry, section, field, name, device_class=None):
        super().__init__(entry.runtime_data)
        self._section = section
        self._field = field
        self._attr_name = f"{entry.title} {name}"
        self._attr_unique_id = f"{entry.entry_id}_{section}_{field}"
        self._attr_device_class = device_class

    @property
    def is_on(self):
        value = self.coordinator.data.get(self._section, {}).get(self._field)
        return value if isinstance(value, bool) else None
