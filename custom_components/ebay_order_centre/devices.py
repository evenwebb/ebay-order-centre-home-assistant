"""Group account entities separately from shared server entities."""
from homeassistant.helpers.device_registry import DeviceInfo

from .api import DOMAIN


def is_system_entity(section, field):
    return section in {"printer", "sync", "usage"} or (
        section == "attention" and field in {"printer_out_of_paper", "royal_mail_posting_disruption"}
    )


def device_info(entry, section, field):
    if is_system_entity(section, field):
        instance = entry.runtime_data.data.get("instance_id") or entry.data["url"]
        return DeviceInfo(identifiers={(DOMAIN, f"server:{instance}")}, name="eBay Order Centre server")
    return DeviceInfo(identifiers={(DOMAIN, f"account:{entry.entry_id}")}, name=entry.title)
