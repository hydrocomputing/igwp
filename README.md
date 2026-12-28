# igwp - Improved Global Warming Potential (IGWP)

A Global Warming Potential model with improved support for short-lived climate
pollutants (SLCPs).

Documentation: <https://igwp.readthedocs.io>

## Why an improved version

The Global Warming Potential (GWP) is a commonly used, simple model to
"normalize" the warming impact of different climate pollutants to $CO_2$
equivalents. This approach works well for long-lived climate pollutants (LLCPs)
but fails for short-lived climate pollutants (SLCPs). The improved version IGWP
accounts much better for impacts of SLCPs.

## Scientific background

This project:

* is based on the findings in this paper:
  Cain, M., Lynch, J., Allen, M.R., Fuglestvedt, J.S., Frame, D.J. & Macey, A.H.
  (2019). Improved calculation of warming-equivalent emissions for short-lived
  climate pollutants. npj Climate and Atmospheric Science. 2(29).
  Retrieved from <https://www.nature.com/articles/s41612-019-0086-4>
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

With pip:

```shell
pip install igwp
```

With Pixi:

```shell
pixi workspace channel add https://conda.anaconda.org/hydrocomputing
pixi add igwp
```

## Example

This plot shows the differences between GWP, GWP*, and IGWP:

```python
from igwp.core import get_emission_data_paths, make_gwps_improved
from igwp.plotting import plot_all

rcp_scenarios = get_emission_data_paths()

plot_all(rcp_scenarios, make_df=make_gwps_improved)
```

The [documentation](https://igwp.readthedocs.io) shows the result and more
examples.

## License

The code is under the [MIT license](LICENSE). The data files are from FaIR and
under the [Apache License 2.0](src/igwp/data/LICENSE-fair.txt), see the
[notice](src/igwp/data/NOTICE.txt).

## Development

This project uses [Pixi](https://pixi.sh). Run `pixi run setup` once per clone
to activate the pre-commit hook.

| Task | Purpose |
| --- | --- |
| `pixi run test` | Run the tests with branch coverage |
| `pixi run lint` | Check code and formatting |
| `pixi run format` | Fix and format the code |
| `pixi run pylint` | Occasional checks that Ruff lacks |
| `pixi run docs-build` | Build the documentation |
| `pixi run lab` | Edit the notebooks of the documentation |
| `pixi run package-test` | Build, install and import the packages |
| `pixi run release-check` | Check that a release may start |
| `pixi run release` | Check, build, tag and upload a release |

GitHub Actions runs the tests for every pull request and every push to `main`, on
all supported Python versions. Linux and Windows belong to the workflow `CI`. macOS
has its own workflow, because GitHub does not always have a machine for it. Locally,
`pixi run -e test-py315 test` runs the tests on Python 3.15.

## Releasing

1. Change the version in `pyproject.toml` and commit.
2. Run `pixi run release`.
3. Push the commit and the tag.

If an upload fails, repeat it with `pixi run upload-pypi` or
`pixi run upload-conda`.
If the fix changes the source, yank the version and release the next one. Never
move a tag.
