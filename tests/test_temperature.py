import numpy as np
import pytest

from igwp._temperature import calc_layers, calc_temperature


def test_layers_of_fair_1_defaults():
    capacities, transfers = calc_layers(1.6, 2.75, (239.0, 4.1), 3.71, 69.661)
    assert capacities == pytest.approx([9.82, 136.5], rel=1e-3)
    assert transfers == pytest.approx([1.349, 1.014], rel=1e-3)


def test_forcing_warms_its_own_year():
    temperature = calc_temperature(np.array([0.0, 1.0, 0.0]))
    assert temperature[0] == pytest.approx(0)
    assert temperature[1] > temperature[2] > 0


def test_no_forcing_means_no_warming():
    assert calc_temperature(np.zeros(10)) == pytest.approx(np.zeros(10))
