"""Test the number platform."""

from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.teslafi.const import DOMAIN
from custom_components.teslafi.model import TeslaFiVehicle

_TEST_VIN = "5YJSA1CG3DFP00000"


@pytest.mark.parametrize(
    ("extra_data", "expected_max"),
    [
        ({"charge_limit_soc_max": "90"}, 90),
        # TeslaFi reports no limit: use the default from the description
        ({}, 100),
    ],
)
async def test_charge_limit_range(hass, extra_data, expected_max):
    """The integration loads, and the charge limit has the right range."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        unique_id=_TEST_VIN,
        data={CONF_API_KEY: "test"},
    )
    entry.add_to_hass(hass)
    # The number entities are disabled by default
    entity_id = (
        er.async_get(hass)
        .async_get_or_create(
            "number",
            DOMAIN,
            f"{_TEST_VIN}-charge_limit_soc",
            config_entry=entry,
            disabled_by=None,
        )
        .entity_id
    )
    vehicle = TeslaFiVehicle(
        {
            "vin": _TEST_VIN,
            "display_name": "Test Car",
            "state": "online",
            "carState": "Idling",
            "charge_limit_soc": "80",
            **extra_data,
        }
    )

    with patch(
        "custom_components.teslafi.TeslaFiClient.current_data",
        return_value=vehicle,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    state = hass.states.get(entity_id)
    assert state.state == "80"
    assert state.attributes["min"] == 0
    assert state.attributes["max"] == expected_max

    assert await hass.config_entries.async_unload(entry.entry_id)
