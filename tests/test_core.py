from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from igwp.core import (
    calc_gwpstar_emissions,
    calc_temp_increase,
    get_emission_data_paths,
    make_gwps,
    make_gwps_improved,
    read_data,
)

DATA = Path(__file__).parent / "data"


def test_temperatures_equal_independent_solution():
    expected = pd.read_csv(DATA / "temperatures.csv", index_col=0)
    result = calc_temp_increase()
    pd.testing.assert_index_equal(result.index, expected.index)
    assert list(result.columns) == ["RCP 2.6", "RCP 4.5", "RCP 6", "RCP 8.5"]
    assert (result - expected).abs().max().max() < 1e-4


def test_temperature_results_are_independent():
    result = calc_temp_increase()
    result.iloc[:] = 99
    assert calc_temp_increase().max().max() < 2


@pytest.mark.parametrize("name", ["RCP 2.6", "RCP 4.5", "RCP 6", "RCP 8.5"])
def test_gwps_equal_igwp_0_0_1(name: str):
    expected = pd.read_csv(DATA / "gwps.csv", index_col=["Scenario", "Years"]).loc[name]
    path = get_emission_data_paths()[name]
    pd.testing.assert_frame_equal(make_gwps_improved(path), expected, rtol=1e-12)
    pd.testing.assert_frame_equal(make_gwps(path), expected.iloc[:, :2], rtol=1e-12)


def test_year_range_equals_igwp_0_0_1():
    path = get_emission_data_paths()["RCP 2.6"]
    result = make_gwps_improved(path, start_year=1900, end_year=2100)
    assert (result.index[0], result.index[-1]) == (1880, 2120)
    assert result.isna().sum().tolist() == [20, 20, 40]


@pytest.mark.parametrize("delt", [1, 10, 30])
def test_delt_sets_the_period_of_the_emission_change(delt: int):
    path = get_emission_data_paths()["RCP 6"]
    result = make_gwps_improved(path, start_year=1900, end_year=2100, delt=delt)
    starts = result.apply(pd.Series.first_valid_index).tolist()
    ends = result.apply(pd.Series.last_valid_index).tolist()
    assert starts == [1900 - delt, 1900, 1900]
    assert ends == [2100, 2100 + delt, 2100]
    emissions = read_data(path)
    for year in (1900, 2000, 2100):
        change = (emissions[year] - emissions[year - delt]) / delt
        gwp, gwp_star = 28 * emissions[year], 28 * change * 100
        expected = [gwp, gwp_star, 0.75 * gwp_star + 0.25 * gwp]
        assert result.loc[year].tolist() == pytest.approx(expected)
    two_models = make_gwps(path, start_year=1900, end_year=2100, delt=delt)
    pd.testing.assert_frame_equal(two_models, result.iloc[:, :2])


def test_long_delt_starts_with_the_data():
    path = get_emission_data_paths()["RCP 6"]
    result = make_gwps_improved(path, start_year=1800, delt=50)
    starts = result.apply(pd.Series.first_valid_index).tolist()
    assert starts == [1765, 1815, 1815]


@pytest.mark.parametrize("delt", [0, -5])
def test_delt_below_one_year_is_an_error(delt: int):
    path = get_emission_data_paths()["RCP 6"]
    with pytest.raises(ValueError, match="delt"):
        calc_gwpstar_emissions(read_data(path), delt=delt)
    for make_df in (make_gwps, make_gwps_improved):
        with pytest.raises(ValueError, match="delt"):
            make_df(path, delt=delt)


def test_additional_emissions_reproduce_readme():
    additional = pd.Series([0.1, 0.5, 0.2], index=[2005, 2006, 2007])
    path = get_emission_data_paths()["RCP 2.6"]
    result = make_gwps_improved(path, additional_emssions=additional)
    expected = [
        [11.645276, 12.919228, 12.600740],
        [22.961719, 69.025096, 57.509252],
        [14.677956, 27.129929, 24.016936],
        [9.193784, -0.767278, 1.722987],
    ]
    values = result.loc[2005:2008].to_numpy()
    assert values == pytest.approx(np.array(expected), abs=1e-6)
    assert additional.to_dict() == {2005: 0.1, 2006: 0.5, 2007: 0.2}


def test_data_path_may_be_a_string():
    paths = get_emission_data_paths("some/dir")
    assert paths["RCP 6"] == Path("some/dir/RCP6_EMISSIONS.csv")
