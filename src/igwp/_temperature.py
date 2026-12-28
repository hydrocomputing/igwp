"""Temperature response to radiative forcing, calculated with FaIR 2."""

import numpy as np
from fair.energy_balance_model import EnergyBalanceModel

# Best estimate of the IPCC's AR6, Working Group I, Section 7.SM.5.2, for a model
# with two ocean layers. It gives an equilibrium climate sensitivity of 3.0 K and
# a transient climate response of 1.8 K.
HEAT_CAPACITIES = (7.7, 147)  # top and deep layer [W yr/m2/K]
FEEDBACK = 1.31  # climate feedback, positive in FaIR 2 [W/m2/K]
EFFICACY = 1.03  # efficacy of the deep ocean heat uptake
KAPPA = 0.88  # efficacy times heat transfer between the layers [W/m2/K]

# FaIR 2 smooths the forcing over 1 / gamma years, also without its stochastic
# option. Make this negligible.
GAMMA = 1000


def calc_temperature(forcing: np.ndarray) -> np.ndarray:
    """Calculate the surface temperature increase caused by a forcing.

    :param forcing: yearly forcing in W/m2
    :return: temperature increase in K at the end of each year
    """
    # FaIR 2 returns the temperature at the start of a year. So run one more year
    # and skip the initial state.
    forcing = np.append(forcing, 0)
    model = EnergyBalanceModel(
        HEAT_CAPACITIES,
        (FEEDBACK, KAPPA / EFFICACY),
        deep_ocean_efficacy=EFFICACY,
        gamma_autocorrelation=GAMMA,
        n_timesteps=len(forcing),
    )
    model.add_forcing(forcing, timestep=1)
    model.run()
    return model.temperature[1:, 0]
