from copy import deepcopy

from homeassistant.components.number import NumberEntity
from homeassistant.const import UnitOfTemperature

from ...utils.const import DOMAIN, CONF_NAME_KEY, ENTITIES_SCAN_INTERVAL
from ...utils.device import get_device_info
from ...utils.dict import get_in, set_in
from .const import HEATING_TYPE
from .utils import get_heating_type, get_valid_heatings


def get_heating_solar_setpoint_numbers(hass, entry, manager, data):
    device_info = get_device_info(entry, data)
    return [
        HeatingSolarSetpointNumber(
            hass,
            entry,
            manager,
            device_info,
            heating_key,
            state,
        )
        for heating_key, state in get_valid_heatings(data)
        if get_heating_type(state) == HEATING_TYPE.SOLAR_RESIDENCIAL
    ]


class HeatingSolarSetpointNumber(NumberEntity):
    """Writable solar setpoint, separate from the boiler water target."""

    def __init__(self, hass, entry, manager, device_info, heating_key, state):
        self._hass = hass
        self._entry = entry
        self._manager = manager
        self._device_info = device_info
        self._heating_key = heating_key
        self._state = state

        self._attr_should_poll = True
        self._attr_scan_interval = ENTITIES_SCAN_INTERVAL

    async def async_update(self):
        data = await self._manager.get_status()
        if data:
            self._state = get_in(data, self._heating_key, self._state)

    async def async_set_native_value(self, value: float):
        state = deepcopy(self._state)
        state["sp"] = round(value * 10)
        data = await self._manager.set_status(set_in({}, self._heating_key, state))
        if data and isinstance(data, dict):
            self._state = get_in(data, self._heating_key, state)

    @property
    def native_value(self):
        value = self._state.get("sp")
        return value / 10 if value is not None else None

    @property
    def native_unit_of_measurement(self):
        return UnitOfTemperature.CELSIUS

    @property
    def native_min_value(self):
        value = self._state.get("minSp")
        return value / 10 if value is not None else 0

    @property
    def native_max_value(self):
        value = self._state.get("maxSp")
        return value / 10 if value is not None else 100

    @property
    def native_step(self):
        value = self._state.get("stepSp", self._state.get("step"))
        return value / 10 if value is not None else 1

    @property
    def name(self):
        return f"{self._entry.data.get(CONF_NAME_KEY)} Limite Solar"

    @property
    def icon(self):
        return "mdi:weather-sunny"

    @property
    def unique_id(self):
        return (
            f"{DOMAIN}_{self._entry.entry_id}_heating_"
            f"{self._heating_key[-1]}_solar_setpoint_number"
        )

    @property
    def device_info(self):
        return self._device_info
