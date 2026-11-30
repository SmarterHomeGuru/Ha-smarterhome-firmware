"""Entities are named after the device they track, and 0.1.0 ids move over once."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.smarterhome_firmware.const import CATALOG_URL, DOMAIN

from .test_init import CATALOG, add_device, setup, update_entity_for


async def test_named_after_device(hass: HomeAssistant, aioclient_mock) -> None:
    porch = add_device(hass, "shelly", "a", manufacturer="Shelly", model="Shelly Plus 1PM", model_id="SNSW-001P16EU", sw_version="1.4.4", name="Porch light")
    garage = add_device(hass, "shelly", "b", manufacturer="Shelly", model="Shelly 1", model_id="SHSW-1", sw_version="1.14.0", name="shelly1-abc")
    dr.async_get(hass).async_update_device(garage.id, name_by_user="Garage door")
    await setup(hass, aioclient_mock)

    st = update_entity_for(hass, porch)
    assert st.entity_id == "update.smarterhome_firmware_porch_light"
    assert st.attributes["friendly_name"] == "SmarterHome Firmware Porch light"

    st = update_entity_for(hass, garage)  # the owner's own name wins
    assert st.entity_id == "update.smarterhome_firmware_garage_door"
    assert st.attributes["friendly_name"] == "SmarterHome Firmware Garage door"

    # Still shown on the device's own page.
    assert er.async_get(hass).async_get(st.entity_id).device_id == garage.id

    # Renaming the device renames the entity (the id stays, as everywhere in HA).
    dr.async_get(hass).async_update_device(porch.id, name_by_user="Front porch")
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=15))
    await hass.async_block_till_done()
    st = update_entity_for(hass, porch)
    assert st.entity_id == "update.smarterhome_firmware_porch_light"
    assert st.attributes["friendly_name"] == "SmarterHome Firmware Front porch"


async def test_unnamed_device_uses_model(hass: HomeAssistant, aioclient_mock) -> None:
    other = MockConfigEntry(domain="tplink", title="SmarterHome Firmware")
    other.add_to_hass(hass)
    cam = dr.async_get(hass).async_get_or_create(
        config_entry_id=other.entry_id, identifiers={("tplink", "cam")}, manufacturer="Reolink", model="P330", sw_version="v3.0.0.4410_2411141903"
    )
    assert cam.name == "SmarterHome Firmware"  # HA filled in the entry title
    await setup(hass, aioclient_mock)
    st = update_entity_for(hass, cam)
    assert st.entity_id == "update.smarterhome_firmware_p330"
    assert st.attributes["friendly_name"] == "SmarterHome Firmware P330"


async def test_migrates_010_entity_ids(hass: HomeAssistant, aioclient_mock) -> None:
    ent_reg = er.async_get(hass)
    porch = add_device(hass, "shelly", "a", manufacturer="Shelly", model="Shelly Plus 1PM", model_id="SNSW-001P16EU", sw_version="1.4.4", name="Porch light")
    garage = add_device(hass, "shelly", "b", manufacturer="Shelly", model="Shelly 1", model_id="SHSW-1", sw_version="1.14.0", name="Garage")
    hub = add_device(hass, "reolink", "e", manufacturer="Reolink", model="P330", sw_version="v3.0.0.4410_2411141903", name="Driveway")

    entry = MockConfigEntry(domain=DOMAIN, title="SmarterHome Firmware", version=1, minor_version=1)
    entry.add_to_hass(hass)
    # What 0.1.0 left in the registry: auto ids, one with a _3 suffix, and one the owner renamed.
    ent_reg.async_get_or_create("update", DOMAIN, f"{porch.id}_firmware", config_entry=entry, device_id=porch.id, suggested_object_id="smarterhome_firmware_smarterhome_firmware_3")
    ent_reg.async_get_or_create("update", DOMAIN, f"{garage.id}_firmware", config_entry=entry, device_id=garage.id, suggested_object_id="garage_smarterhome_firmware")
    ent_reg.async_get_or_create("update", DOMAIN, f"{hub.id}_firmware", config_entry=entry, device_id=hub.id, suggested_object_id="my_camera_fw")

    aioclient_mock.get(CATALOG_URL, json=CATALOG)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.minor_version == 2
    assert update_entity_for(hass, porch).entity_id == "update.smarterhome_firmware_porch_light"
    assert update_entity_for(hass, garage).entity_id == "update.smarterhome_firmware_garage"
    assert update_entity_for(hass, hub).entity_id == "update.my_camera_fw"  # the owner's choice stays
    assert update_entity_for(hass, porch).attributes["friendly_name"] == "SmarterHome Firmware Porch light"
