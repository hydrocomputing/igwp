import numpy as np
import pytest

from igwp._temperature import calc_temperature

# Forcing for doubled CO2 in W/m2 that belongs to the parameters of AR6.
FORCING_2CO2 = 3.93


def test_equilibrium_climate_sensitivity_of_ar6():
    temperature = calc_temperature(np.full(5000, FORCING_2CO2))
    assert temperature[-1] == pytest.approx(3.0, abs=0.05)


def test_transient_climate_response_of_ar6():
    # CO2 that increases by 1 % per year doubles in 70 years. Use the mean of each
    # year, because the forcing is constant within a year.
    temperature = calc_temperature(FORCING_2CO2 * (np.arange(70) + 0.5) / 70)
    assert temperature[-1] == pytest.approx(1.8, abs=0.05)


def test_forcing_warms_its_own_year():
    temperature = calc_temperature(np.array([0.0, 1.0, 0.0]))
    assert temperature[0] == pytest.approx(0)
    assert temperature[1] > temperature[2] > 0


def test_no_forcing_means_no_warming():
    assert calc_temperature(np.zeros(10)) == pytest.approx(np.zeros(10))
