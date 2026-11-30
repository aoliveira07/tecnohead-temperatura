import pytest

from custom_components.tholz.entities.heating.heating_solar_setpoint_number import (
    get_heating_solar_setpoint_numbers,
)


@pytest.mark.asyncio
async def test_solar_setpoint_is_exposed_separately_and_is_writable(
    hass, entry, manager, client
):
    client.get_status.return_value = {
        "id": 21534,
        "heatings": {
            "heat0": {
                "type": 3,
                "sp": 620,
                "minSp": 400,
                "maxSp": 900,
                "step": 10,
                "t2": 371,
            },
            "heat1": {"type": 5, "sp": 450, "t2": 371},
        },
    }
    data = await manager.get_status()
    number = get_heating_solar_setpoint_numbers(hass, entry, manager, data)[0]
    client.set_status.return_value = data

    assert number.name == "Controlador Limite Solar"
    assert number.native_value == 62.0
    assert number.native_min_value == 40.0
    assert number.native_max_value == 90.0
    assert number.native_step == 1.0

    await number.async_set_native_value(65.0)

    client.set_status.assert_called_once_with(
        {
            "heatings": {
                "heat0": {
                    **data["heatings"]["heat0"],
                    "sp": 650,
                }
            }
        }
    )
