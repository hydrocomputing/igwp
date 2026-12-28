"""Calculation of GWP, GWP*, IGWP, and temperature increases for methane."""

from pathlib import Path

import pandas as pd

from igwp._temperature import calc_temperature

__all__ = [
    "GWP100_CH4",
    "calc_gwpstar_emissions",
    "calc_temp_increase",
    "get_emission_data_paths",
    "make_gwps",
    "make_gwps_improved",
    "read_data",
]

DATA_PATH = Path(__file__).parent / "data"

# Factor on the direct methane forcing, unchanged since igwp 0.0.1.
METHANE_FORCING_FACTOR = 1.65

#: :math:`GWP_{100}` for methane according to the IPCC's AR5.
GWP100_CH4 = 28


def get_emission_data_paths(data_path: str | Path | None = None) -> dict[str, Path]:
    """Get paths of the emission data files.

    :param data_path: path to the files, defaults to the data of this package
    :return: dict with scenario names as keys and paths to data files as values
    """
    data_path = Path(data_path) if data_path else DATA_PATH
    rcp_scenarios = {
        "RCP 2.6": "RCP3PD_EMISSIONS.csv",
        "RCP 4.5": "RCP45_EMISSIONS.csv",
        "RCP 6": "RCP6_EMISSIONS.csv",
        "RCP 8.5": "RCP85_EMISSIONS.csv",
    }
    return {name: data_path / file_name for name, file_name in rcp_scenarios.items()}


def calc_temp_increase() -> pd.DataFrame:
    """Calculate the temperature increase caused by methane only.

    This uses the energy balance model of FaIR 2
    (https://github.com/OMS-NetZero/FAIR) with the best-estimate climate
    parameters of the IPCC's AR6, Working Group I, Section 7.SM.5.2.

    Only these parameters are from AR6. The methane forcing is from the RCP data
    of FaIR 1.6.4, multiplied by 1.65 as in all versions of igwp.

    :return: temperature increases in K with the columns RCP 2.6, RCP 4.5,
             RCP 6, and RCP 8.5 and one row per year from 1765 to 2500
    """
    forcings = pd.read_csv(DATA_PATH / "CH4_FORCING.csv", index_col=0)
    temperatures = {
        name: calc_temperature(forcing.to_numpy() * METHANE_FORCING_FACTOR)
        for name, forcing in forcings.items()
    }
    return pd.DataFrame(temperatures, index=forcings.index)


def calc_gwpstar_emissions(
    emissons: pd.Series, gwp_h: float = GWP100_CH4, h: int = 100, delt: int = 20
) -> pd.Series:
    """Calculate GWP* from emissions, based on Allen et al. (2018).

    :param emissons: emission values with years as index
    :param gwp_h: GWP for `h` years
    :param h: time horizon in years
    :param delt: time difference for the change of the emissions in years, at
                 least 1
    :return: GWP*
    """
    if delt < 1:
        raise ValueError(f"delt must be at least 1 year, got {delt}")
    emissons_0 = emissons.iloc[:-delt]
    emissons_1 = emissons.iloc[delt:]
    emissons_0.index = emissons_1.index  # assume pandas Series
    return ((emissons_1 - emissons_0) / delt) * gwp_h * h


def read_data(
    file_name: str | Path,
    sep: str = ",",
    skiprows: int = 36,
    index_col: int = 0,
    species: str = "CH4",
    unit_converter: float = 0.001,
) -> pd.Series:
    """Read emission data from a CSV file.

    By default, this reads methane data from a file in the format of the files
    in `igwp/data`. These files are from FaIR: https://github.com/OMS-NetZero/FAIR

    :param file_name: path to the file
    :param sep: column separator
    :param skiprows: number of rows before the header
    :param index_col: number of the column with the years
    :param species: name of the column to read
    :param unit_converter: factor applied to the values, by default Mt to Gt
    :return: emissions with years as index
    """
    data = pd.read_csv(file_name, sep=sep, skiprows=skiprows, index_col=index_col)
    return data[species] * unit_converter


def make_gwps(
    file_name: str | Path,
    start_year: int = 1765,
    end_year: int = 2500,
    base_year: int = 1765,
    delt: int = 20,
) -> pd.DataFrame:
    """Compute GWP_100 and GWP*_100.

    :param file_name: path to a file that :func:`read_data` can read
    :param start_year: first year; GWP starts `delt` years earlier. If that is
                       before 1765, GWP starts in 1765 and GWP* `delt` years later.
    :param end_year: last year; GWP* continues for `delt` years more
    :param base_year: first year in the file
    :param delt: time difference for the change of the emissions in years, at
                 least 1
    :return: one column per model and one row per year
    """
    emissons = read_data(file_name)
    start_year = max(1765, start_year - delt)
    start_index = start_year - base_year
    end_index = end_year - base_year + 1
    e_co2_eq = (emissons * GWP100_CH4)[start_index:end_index]
    e_co2_eq_star = calc_gwpstar_emissions(emissons, delt=delt)[start_index:end_index]
    e_co2_eq.name = "$CH_4$ GWP"
    e_co2_eq_star.name = "$CH_4$ GWP*"
    df = pd.DataFrame([e_co2_eq, e_co2_eq_star]).T
    df.index.name = "Years"
    return df


def make_gwps_improved(
    file_name: str | Path,
    additional_emssions: float | pd.Series = 0,
    start_year: int = 1765,
    end_year: int = 2500,
    base_year: int = 1765,
    delt: int = 20,
    r: float = 0.75,
    s: float = 0.25,
) -> pd.DataFrame:
    """Compute GWP_100, GWP*_100, and IGWP_100.

    :param file_name: path to a file that :func:`read_data` can read
    :param additional_emssions: emissions in Gt/yr added to those in the file,
                                either one value for all years or a Series with
                                years as index
    :param start_year: first year; GWP starts `delt` years earlier. If that is
                       before 1765, GWP starts in 1765 and GWP* `delt` years later.
    :param end_year: last year; GWP* continues for `delt` years more
    :param base_year: first year in the file
    :param delt: time difference for the change of the emissions in years, at
                 least 1
    :param r: flow term fraction
    :param s: stock term fraction
    :return: one column per model and one row per year
    """
    emissons = read_data(file_name)
    if isinstance(additional_emssions, pd.Series):
        additional_emssions = additional_emssions.reindex(emissons.index, fill_value=0)
    emissons += additional_emssions
    start_year = max(1765, start_year - delt)
    start_index = start_year - base_year
    end_index = end_year - base_year + 1
    e_co2_eq = (emissons * GWP100_CH4)[start_index:end_index]
    e_co2_eq_star = calc_gwpstar_emissions(emissons, delt=delt)[start_index:end_index]
    # here's the meat
    e_co2_eq_star_mod = r * e_co2_eq_star + s * e_co2_eq
    e_co2_eq.name = "$CH_4$ GWP"
    e_co2_eq_star.name = "$CH_4$ GWP*"
    e_co2_eq_star_mod.name = "$CH_4$ IGWP"

    df = pd.DataFrame([e_co2_eq, e_co2_eq_star, e_co2_eq_star_mod]).T
    df.index.name = "Years"
    return df
