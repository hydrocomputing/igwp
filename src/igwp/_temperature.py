"""Temperature response to radiative forcing, calculated with FaIR 2."""

import numpy as np
from fair.energy_balance_model import EnergyBalanceModel

# Defaults of FaIR 1.6.4, which igwp 0.0.1 used. For newer climate parameters,
# these are the only values to change.
TCR = 1.6  # transient climate response [K]
ECS = 2.75  # equilibrium climate sensitivity [K]
RESPONSE_TIMES = (239.0, 4.1)  # slow and fast response [years]
FORCING_2CO2 = 3.71  # forcing for doubled CO2 [W/m2]
DOUBLING_TIME = 69.661  # doubling of CO2 at 1 % increase per year [years]

# FaIR 2 smooths the forcing over 1 / gamma years, also without its stochastic
# option. FaIR 1 does not, so make this negligible.
GAMMA = 1000


def calc_layers(
    tcr: float,
    ecs: float,
    response_times: tuple[float, float],
    forcing_2co2: float,
    doubling_time: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Convert the impulse response of FaIR 1 to the two ocean layers of FaIR 2.

    Both describe the same two-layer energy balance. FaIR 1 uses its response
    times and sensitivities, see Eqs. (4) and (5) of Millar et al. (2017),
    FaIR 2 the properties of the layers.

    :param tcr: transient climate response in K
    :param ecs: equilibrium climate sensitivity in K
    :param response_times: slow and fast response time in years
    :param forcing_2co2: forcing for doubled CO2 in W/m2
    :param doubling_time: years to doubled CO2 at 1 % increase per year
    :return: heat capacities in W yr/m2/K and heat transfer coefficients in
             W/m2/K, both with the top layer first
    """
    d = np.array(response_times)
    k = 1 - (d / doubling_time) * (1 - np.exp(-doubling_time / d))
    q = np.array([tcr - ecs * k[1], ecs * k[0] - tcr])
    q /= forcing_2co2 * (k[0] - k[1])
    feedback = 1 / q.sum()
    top = 1 / (q / d).sum()
    rate_sum, rate_product = (1 / d).sum(), 1 / d.prod()
    exchange = (rate_sum - rate_product * top / feedback) * top - feedback
    deep = exchange * feedback / (rate_product * top)
    return np.array([top, deep]), np.array([feedback, exchange])


def calc_temperature(forcing: np.ndarray) -> np.ndarray:
    """Calculate the surface temperature increase caused by a forcing.

    :param forcing: yearly forcing in W/m2
    :return: yearly temperature increase in K
    """
    capacities, transfers = calc_layers(
        TCR, ECS, RESPONSE_TIMES, FORCING_2CO2, DOUBLING_TIME
    )
    # FaIR 2 returns the temperature at the start of a year, FaIR 1 the one at its
    # end. So run one more year and skip the initial state.
    forcing = np.append(forcing, 0)
    model = EnergyBalanceModel(
        capacities,
        transfers,
        deep_ocean_efficacy=1,
        forcing_4co2=2 * FORCING_2CO2,
        gamma_autocorrelation=GAMMA,
        n_timesteps=len(forcing),
    )
    model.add_forcing(forcing, timestep=1)
    model.run()
    return model.temperature[1:, 0]
