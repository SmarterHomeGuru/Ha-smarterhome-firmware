"""SmarterHome Firmware: firmware notes and update alerts for the devices Home Assistant knows."""

from __future__ import annotations

import logging
import re

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .coordinator import CatalogCoordinator

PLATFORMS = [Platform.UPDATE]

_LOGGER = logging.getLogger(__name__)

# Entity ids 0.1.0 generated on its own: "<device name> SmarterHome firmware", plus HA's _2, _3 for repeats.
_OLD_AUTO_ID = re.compile(r"^update\.(?:.+_)?smarterhome_firmware(?:_\d+)?$")

type SmarterHomeConfigEntry = ConfigEntry[CatalogCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: SmarterHomeConfigEntry) -> bool:
    """Set up from a config entry."""
    coordinator = CatalogCoordinator(hass, entry)
    await coordinator.async_load_cached()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: SmarterHomeConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: SmarterHomeConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Move 0.1.0 installs to entity ids named after the tracked device."""
    if entry.version > 1:
        return False  # a newer release made this entry; don't guess
    if entry.minor_version < 2:
        from .update import entity_name  # noqa: PLC0415  (update imports this module)

        ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
        for reg_entry in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
            # Leave ids the owner chose themselves alone.
            if reg_entry.domain != "update" or not _OLD_AUTO_ID.match(reg_entry.entity_id):
                continue
            device = dev_reg.async_get(reg_entry.unique_id.removesuffix("_firmware"))
            if device is None:
                continue
            new_id = ent_reg.async_get_available_entity_id(
                "update", entity_name(device), current_entity_id=reg_entry.entity_id
            )
            if new_id != reg_entry.entity_id:
                _LOGGER.info("Renaming %s to %s", reg_entry.entity_id, new_id)
                ent_reg.async_update_entity(reg_entry.entity_id, new_entity_id=new_id)
        hass.config_entries.async_update_entry(entry, minor_version=2)
    if entry.minor_version < 3:
        from .update import SINGLE_OWNER_DEVICES  # noqa: PLC0415

        if SINGLE_OWNER_DEVICES:
            _move_off_stray_devices(hass, entry)
        hass.config_entries.async_update_entry(entry, minor_version=3)
    return True


def _move_off_stray_devices(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Undo what 0.2.0 did on HA 2026.8+: a second, empty device under our entry for each tracked device.

    0.2.0 attached its entities by repeating the tracked device's identifiers. Since HA 2026.8 a device
    belongs to one config entry, so that created a copy owned by this integration. Point our entities back
    at the real device and remove the copies. This integration never owns devices of its own.
    """
    ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
    strays = dr.async_entries_for_config_entry(dev_reg, entry.entry_id)
    if not strays:
        return
    others = [d for d in all_devices(dev_reg) if d.config_entry_id != entry.entry_id]
    for stray in strays:
        real = next(
            (d for d in others if (d.identifiers & stray.identifiers) or (d.connections & stray.connections)),
            None,
        )
        for reg_entry in er.async_entries_for_device(ent_reg, stray.id, include_disabled_entities=True):
            if reg_entry.config_entry_id == entry.entry_id:
                ent_reg.async_update_entity(reg_entry.entity_id, device_id=real.id if real else None)
        _LOGGER.info("Removing duplicate device %s (tracked device: %s)", stray.id, real.id if real else "gone")
        dev_reg.async_remove_device(stray.id)


def all_devices(dev_reg: dr.DeviceRegistry) -> list[dr.DeviceEntry]:
    """Every device entry (newer registries iterate entries, older ones are id-keyed mappings)."""
    items = list(dev_reg.devices)
    if items and isinstance(items[0], str):
        return [dev_reg.devices[i] for i in items]
    return items
