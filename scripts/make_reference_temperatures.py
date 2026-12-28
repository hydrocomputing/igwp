"""Create the reference temperatures of the tests.

This solves the two-layer model of the IPCC's AR6 numerically and on purpose
without FaIR, so that the tests compare two independent calculations:

    pixi run python scripts/make_reference_temperatures.py

Model and parameters are from the supplementary material of AR6, Working Group I,
Chapter 7, Equation (7.SM.2.1) and Section 7.SM.5.2.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FORCING_PATH = ROOT / "src" / "igwp" / "data" / "CH4_FORCING.csv"
TEMPERATURE_PATH = ROOT / "tests" / "data" / "temperatures.csv"

FORCING_FACTOR = 1.65

C = 7.7  # W yr/m2/K
C_D = 147  # W yr/m2/K
ALPHA = 1.31  # W/m2/K, positive for a stabilizing feedback
EPSILON = 1.03
KAPPA = 0.88  # W/m2/K, epsilon * gamma

STEPS_PER_YEAR = 100


def calc_change(temperatures: np.ndarray, forcing: np.ndarray) -> np.ndarray:
    """Calculate the change of the surface and deep temperatures in K/yr."""
    surface, deep = temperatures
    difference = surface - deep
    return np.array(
        [
            (forcing - ALPHA * surface - KAPPA * difference) / C,
            KAPPA / EPSILON * difference / C_D,
        ]
    )


def solve(forcings: np.ndarray) -> np.ndarray:
    """Calculate the surface temperatures at the end of each year.

    This is the classic Runge-Kutta method with constant forcing within a year.

    :param forcings: forcing in W/m2 with one row per year
    :return: temperature increase in K in the same shape
    """
    step = 1 / STEPS_PER_YEAR
    temperatures = np.zeros((2, forcings.shape[1]))
    result = []
    for forcing in forcings:
        for _ in range(STEPS_PER_YEAR):
            k1 = calc_change(temperatures, forcing)
            k2 = calc_change(temperatures + step / 2 * k1, forcing)
            k3 = calc_change(temperatures + step / 2 * k2, forcing)
            k4 = calc_change(temperatures + step * k3, forcing)
            temperatures = temperatures + step / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        result.append(temperatures[0])
    return np.array(result)


def main() -> None:
    """Write the temperatures of all scenarios."""
    forcings = pd.read_csv(FORCING_PATH, index_col=0) * FORCING_FACTOR
    temperatures = pd.DataFrame(
        solve(forcings.to_numpy()), index=forcings.index, columns=forcings.columns
    )
    temperatures.round(8).to_csv(TEMPERATURE_PATH)


if __name__ == "__main__":
    main()
