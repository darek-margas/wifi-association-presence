"""Device descriptions shared by the platforms.

Each device is described twice from one set of fields: as plain keyword arguments
for device_registry.async_get_or_create, and as DeviceInfo for the entities.
Home Assistant 2026.12 turned DeviceInfo into a dataclass and deprecated unpacking
it or setting items on it, so the registry calls never touch a DeviceInfo. Building
DeviceInfo from keywords works with both the old TypedDict and the new dataclass.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo

from .const import CONF_MAC, CONF_MODEL, DOMAIN
from .coordinator import AssociationCoordinator, ConfiguredAccessPoint


def access_point_device_fields(
    coordinator: AssociationCoordinator, ap: ConfiguredAccessPoint
) -> dict[str, Any]:
    """The access point as a device, with what it reports about itself.

    Only for drivers with OWN_DEVICE; the others use another integration's device.
    """
    state = coordinator.data.access_points.get(ap.subentry_id) if coordinator.data else None
    info = state.info if state else None
    host = ap.driver.config.get("host")
    return {
        "identifiers": {(DOMAIN, ap.subentry_id)},
        "name": coordinator.access_point_name(ap),
        "manufacturer": ap.driver.MANUFACTURER,
        "model": (info.model if info else None) or ap.driver.config.get(CONF_MODEL) or None,
        "sw_version": info.firmware if info else None,
        "hw_version": info.hardware if info else None,
        "configuration_url": f"http://{host}" if host else None,
    }


def access_point_device_info(
    coordinator: AssociationCoordinator, ap: ConfiguredAccessPoint
) -> DeviceInfo:
    """DeviceInfo for the access point's entities."""
    return DeviceInfo(**access_point_device_fields(coordinator, ap))


def tracked_device_fields(subentry: ConfigSubentry) -> dict[str, Any]:
    """The tracked device, identified by its MAC.

    Its device_tracker attaches to this device automatically, because Home
    Assistant links scanner trackers to the device registered with their MAC.
    """
    return {
        "connections": {(CONNECTION_NETWORK_MAC, subentry.data[CONF_MAC])},
        "name": subentry.title,
    }


def tracked_device_info(subentry: ConfigSubentry) -> DeviceInfo:
    """DeviceInfo for the tracked device's entities."""
    return DeviceInfo(**tracked_device_fields(subentry))


def parking_spot_device_fields(subentry: ConfigSubentry) -> dict[str, Any]:
    """The parking spot as a device: its area is where the cars in it are."""
    return {"identifiers": {(DOMAIN, subentry.subentry_id)}, "name": subentry.title}


def parking_spot_device_info(subentry: ConfigSubentry) -> DeviceInfo:
    """DeviceInfo for the parking spot's entities."""
    return DeviceInfo(**parking_spot_device_fields(subentry))
