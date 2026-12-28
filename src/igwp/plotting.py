"""Plots of GWP, GWP*, and IGWP together with the temperature increase."""

from collections.abc import Callable
from pathlib import Path

import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.axes import Axes

from igwp.core import calc_temp_increase, make_gwps

__all__ = ["plot_all", "plot_one"]


def plot_one(
    ax: Axes,
    name: str,
    path: str | Path,
    make_df: Callable[..., pd.DataFrame],
    temp_increases: pd.Series,
) -> tuple[Axes, Axes]:
    """Plot the results of one scenario.

    :param ax: axes to plot into
    :param name: name of the scenario, used as title
    :param path: path to the emission data of the scenario
    :param make_df: function that computes the emissions, either
                    :func:`igwp.core.make_gwps` or
                    :func:`igwp.core.make_gwps_improved`
    :param temp_increases: temperature increases of the scenario
    :return: axes of the emissions and axes of the temperature
    """
    start_year = 1900
    end_year = 2100
    df = make_df(path, start_year=start_year, end_year=end_year)
    ax1 = df.cumsum().plot(ax=ax, title=name, legend=None)
    ax1.set_ylim((0, 2000))
    ax1.set_xlim((1900, 2100))
    ax2 = ax1.twinx()
    ax2.set_ylim((0, 0.99))
    temp_diff = temp_increases.loc[start_year:end_year]
    # set first year to 0K
    temp_diff = temp_diff - temp_diff.loc[start_year]
    temp_diff.plot(ax=ax2, color="black", style="--", label="temperature increase [K]")
    return ax1, ax2


def plot_all(
    rcp_scenarios: dict[str, Path], make_df: Callable[..., pd.DataFrame] = make_gwps
) -> None:
    """Plot the results of all scenarios.

    :param rcp_scenarios: scenario names and paths to their emission data, as
                          returned by :func:`igwp.core.get_emission_data_paths`
    :param make_df: function that computes the emissions, either
                    :func:`igwp.core.make_gwps` or
                    :func:`igwp.core.make_gwps_improved`
    """
    temperatures = calc_temp_increase()
    fig, subs = plt.subplots(2, 2)
    fig.set_size_inches(10, 5)
    subs_flat = subs.flat
    for name, path in rcp_scenarios.items():
        sub = next(subs_flat)
        ax1, ax2 = plot_one(
            sub, name, path, make_df=make_df, temp_increases=temperatures[name]
        )
    ax1.legend(loc=(1.2, 0))
    ax2.legend(loc=(1.2, 0.6))
    fig.text(0.75, 0.5, "temperature increase [K]", rotation="vertical")
    fig.text(
        -0.01, 0.25, "Emissions [$GtCO_2e$ or $GtCO_2e*$ / year]", rotation="vertical"
    )
    fig.tight_layout()
