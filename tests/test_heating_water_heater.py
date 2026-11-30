"""Water heater current temperature across legacy and current structures."""

import pytest
from homeassistant.components.water_heater import STATE_HEAT_PUMP

from custom_components.tholz.entities.heating.heating_water_heater import (
    get_heating_water_heaters,
)


@pytest.mark.asyncio
async def test_smartheat_v1_current_temperature_falls_back_to_t2(
    hass, entry, manager, client
):
    """Legacy SmartHeat 1st gen exposes only t1/t2; current temperature uses t2."""
    client.get_status.return_value = {
        "id": 21392,
        "heating": {
            "on": False,
            "mode": 3,
            "opMode": 3,
            "unit": True,
            "t1": 550,
            "t2": 450,
            "sp": 450,
            "maxSp": 600,
        },
    }
    data = await manager.get_status()
    water_heater = get_heating_water_heaters(hass, entry, manager, data)[0]
    await water_heater.async_update()
    assert water_heater.current_temperature == 45.0
    assert water_heater.target_temperature == 45.0


@pytest.mark.asyncio
async def test_current_temperature_prefers_t3_when_available(
    hass, entry, manager, client
):
    """Structures that expose t3 keep using it as the current temperature."""
    client.get_status.return_value = {
        "id": 21505,
        "heatings": {
            "h1": {"type": 3, "t1": 245, "t2": 251, "t3": 463, "sp": 420},
        },
    }
    data = await manager.get_status()
    water_heater = get_heating_water_heaters(hass, entry, manager, data)[0]
    await water_heater.async_update()
    assert water_heater.current_temperature == 46.3


@pytest.mark.asyncio
async def test_basic_smartheat_snapshot_uses_requested_air_conditioner_icon(
    hass, entry, manager, client
):
    """The Tecnohead controller keeps water-heater semantics and the AC icon."""
    client.get_status.return_value = {
        "id": 21534,
        "heatings": {
            "heat0": {
                "on": False,
                "onAut": False,
                "opMode": 2,
                "type": 3,
                "step": 10,
                "sp": 620,
                "maxSp": 900,
                "minSp": 400,
                "aux": 1,
                "t1": 383,
                "t2": 371,
                "t3": None,
            },
            "heat1": {
                "on": False,
                "onAut": False,
                "opMode": 0,
                "type": 5,
                "sp": 450,
                "maxSp": 600,
                "minSp": 300,
                "aux": 1,
                "t2": 371,
            },
        },
    }

    data = await manager.get_status()
    water_heater = get_heating_water_heaters(hass, entry, manager, data)[0]

    assert water_heater.icon == "mdi:air-conditioner"
    assert water_heater.current_temperature == 37.1
    assert water_heater.target_temperature == 62.0
    assert water_heater.current_operation == STATE_HEAT_PUMP
