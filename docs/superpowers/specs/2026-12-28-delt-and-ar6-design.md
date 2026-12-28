# Fix `delt` and use the AR6 climate parameters

Status: approved by Mike on 2026-12-28.
Items marked *(call)* were decided while writing this document.

## Intent

igwp 0.1.0 kept two known weaknesses of 0.0.1 so that the migration did not
change results. Each fix is a release of its own, so that every change in
results has one clear cause.

## 0.2.0: `delt`

`make_gwps()` and `make_gwps_improved()` use `delt` only to move the start year.
GWP* always uses the change of the emissions over 20 years.

- Both functions pass `delt` on to `calc_gwpstar_emissions()`.
- With the default of 20 years, all results stay exactly the same.
- With other values, GWP* and IGWP change. Both now begin in `start_year`, GWP
  begins `delt` years earlier, and GWP* ends `delt` years after `end_year`. As
  before, nothing begins before the data does.
- `delt` below 1 raises a `ValueError`. *(call: in `calc_gwpstar_emissions()`, so
  that all three functions behave the same)*

## 0.3.0: AR6 climate parameters

`calc_temp_increase()` uses the best-estimate two-layer parameters of the IPCC's
AR6, Working Group I, Section 7.SM.5.2:

| Parameter | Value |
| --- | --- |
| C, heat capacity of the top layer | 7.7 W yr/m²/K |
| C_d, heat capacity of the deep layer | 147 W yr/m²/K |
| α, feedback (positive in FaIR 2) | 1.31 W/m²/K |
| ε, efficacy of the deep ocean heat uptake | 1.03 |
| κ = ε γ, FaIR 2 needs γ = κ / ε | 0.88 W/m²/K |
| Forcing for doubled CO2 | 3.93 W/m² |

- The report built this set to match an ECS of 3.0 K and a TCR of 1.8 K. FaIR 2
  gives 3.00 K and 1.81 K.
- The largest warming from 1900 to 2100, relative to 1900, changes from 0.332,
  0.376, 0.425, and 0.848 K to 0.345, 0.385, 0.434, and 0.878 K (RCP 2.6, 4.5,
  6, and 8.5).
- GWP, GWP*, and IGWP do not change.
- The conversion from FaIR 1 parameters goes, because nothing needs it anymore.
- Not from AR6: the GWP100 of methane (28, AR5), the forcing data, and the factor
  of 1.65. The docs say so.

## Approaches

For the climate parameters:

- **Section 7.SM.5.2, chosen**: a complete set for exactly this kind of model.
- **Section 7.SM.2.3**: the means of CMIP6 models with the same ECS and TCR. The
  largest warming differs by about 0.002 K.
- **A parameter to choose old or new values**: adds to the API. Anyone who needs
  the old temperatures can install 0.2.0.

For `delt` there is one sensible way. Documenting the old behavior, as 0.1.0
does, leaves a parameter that does not do what its name says.

## Non-goals

- Other changes to the API, including the misspelled parameter names.
- A newer GWP100, new scenarios, or new forcing data.

## Constraints

- Merging and publishing need Mike's explicit yes. He runs `pixi run release`.
