# igwp - Improved Global Warming Potential (IGWP)

A Global Warming Potential model with improved support for short-lived climate
pollutants (SLCPs).

::::{grid} 2
:gutter: 3

:::{grid-item-card} Usage
:link: usage
:link-type: doc

Plots and values for the RCP scenarios
:::

:::{grid-item-card} API
:link: api
:link-type: doc

All public functions
:::
::::

## Why an improved version

The Global Warming Potential (GWP) is a commonly used, simple model to
"normalize" the warming impact of different climate pollutants to $CO_2$
equivalents. This approach works well for long-lived climate pollutants (LLCPs)
but fails for short-lived climate pollutants (SLCPs). The improved version IGWP
accounts much better for impacts of SLCPs.

## Scientific background

This project:

* is based on the findings of {cite:t}`cain_2019`
* is inspired by:
  <https://gitlab.ouce.ox.ac.uk/OMP_climate_pollutants/co2-warming-equivalence/>
* and uses the simple emissions-based impulse response and carbon cycle model
  FaIR: <https://github.com/OMS-NetZero/FAIR>

Since version 0.3.0, temperatures are calculated with the best-estimate climate
parameters of the IPCC's AR6 (Working Group I,
[Section 7.SM.5.2](https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07_SM.pdf)).
The largest warming by methane from 1900 to 2100, relative to 1900, is up to
0.03 K higher than in earlier versions. For the earlier temperatures, install
version 0.2.0. GWP, GWP*, and IGWP are unchanged. They still use a $GWP_{100}$ of
28 for methane, which is from AR5.

Since version 0.2.0, the parameter `delt` of `make_gwps()` and
`make_gwps_improved()` sets $\Delta t$ for GWP* and IGWP. Before, these functions
always used 20 years, which is still the default.

### The maths

$$IGWP = GWP_H * (r * \frac{\Delta E_{SLCP}}{\Delta t} * H + s * E_{SLCP})$$

with:

* $IGWP$ - Improved Global Warming Potential
* $GWP_H$ - Global Warming Potential for period $H$ (e.g. $GWP_{100}$ for 100
  years)
* $H$ - time horizon (commonly 100 years)
* $r$ - flow term fraction, found to be 0.75 with linear regression
* $s$ - stock term fraction, found to be 0.25 with linear regression, condition:
  $r + s = 1$
* $\Delta E_{SLCP}$ - rate of change of short-lived climate pollutant
* $\Delta t$ - time difference for $\Delta E_{SLCP}$, typical value: 20 years
* $E_{SLCP}$ - emission of short-lived climate pollutant for investigated year

## Install

::::{tab-set}

:::{tab-item} pip
```shell
pip install igwp
```
:::

:::{tab-item} Pixi
```shell
pixi workspace channel add https://conda.anaconda.org/hydrocomputing
pixi add igwp
```
:::
::::

## References

```{bibliography}
```

```{toctree}
:hidden:

usage
api
changelog
```
