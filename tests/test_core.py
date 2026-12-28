from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from igwp.core import (
    calc_temp_increase,
    get_emission_data_paths,
    make_gwps,
    make_gwps_improved,
)

DATA = Path(__file__).parent / "data"


def test_temperatures_stay_close_to_fair_1():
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


def test_delt_only_moves_the_start_as_in_igwp_0_0_1():
    path = get_emission_data_paths()["RCP 6"]
    expected = make_gwps_improved(path, start_year=1900)
    result = make_gwps_improved(path, start_year=1900, delt=10)
    starts = [
        df.apply(pd.Series.first_valid_index).tolist() for df in (expected, result)
    ]
    assert starts == [[1880, 1900, 1900], [1890, 1910, 1910]]
    pd.testing.assert_frame_equal(result.loc[1910:], expected.loc[1910:])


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
