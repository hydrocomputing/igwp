from collections.abc import Callable, Iterator

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest
from matplotlib import pyplot as plt

from igwp.core import (
    calc_temp_increase,
    get_emission_data_paths,
    make_gwps,
    make_gwps_improved,
)
from igwp.plotting import plot_all, plot_one


@pytest.fixture(autouse=True)
def close_figures() -> Iterator[None]:
    yield
    plt.close("all")


def test_plot_one_draws_emissions_and_temperature():
    temperatures = calc_temp_increase()["RCP 2.6"]
    before = temperatures.copy()
    _, ax = plt.subplots()
    path = get_emission_data_paths()["RCP 2.6"]
    ax1, ax2 = plot_one(ax, "RCP 2.6", path, make_gwps_improved, temperatures)
    assert (ax1.get_title(), len(ax1.lines), len(ax2.lines)) == ("RCP 2.6", 3, 1)
    years, values = ax2.lines[0].get_data()
    assert (years[0], years[-1]) == (1900, 2100)
    assert values[0] == 0
    assert values[-1] == pytest.approx(before[2100.0] - before[1900.0])
    pd.testing.assert_series_equal(temperatures, before)


@pytest.mark.parametrize(
    ("make_df", "lines"), [(make_gwps, 2), (make_gwps_improved, 3)]
)
def test_plot_all_draws_every_scenario(make_df: Callable, lines: int):
    plot_all(get_emission_data_paths(), make_df=make_df)
    axes = plt.gcf().axes
    titles = [ax.get_title() for ax in axes[:4]]
    assert titles == ["RCP 2.6", "RCP 4.5", "RCP 6", "RCP 8.5"]
    assert [len(ax.lines) for ax in axes] == [lines] * 4 + [1] * 4
