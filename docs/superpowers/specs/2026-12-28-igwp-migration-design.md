# Migrate igwp to the reference project

Status: approved by Mike on 2026-12-28.
Items marked *(call)* were proposals that he accepted with this document.

Update after the final review: the difference of 0.013 K mentioned below came
from a one-year offset and a smoothing of the forcing, not from the physics.
With both removed, temperatures differ from `fair` 1.6.4 by less than 0.0001 K.

## Intent

igwp was a 2021 experiment with nbdev, which is discontinued. Since `fair` 2
removed the modules igwp imports, a fresh `pip install igwp` can no longer
import `igwp.core` or `igwp.plotting`. The project gets a new skeleton from the
[reference project](https://github.com/hydrocomputing/reference-project-hydrocomputing)
and works with current `fair`, pandas, and Python. It is also the first real
trial of that template.

## Goals

- igwp installs and works from PyPI and from the `hydrocomputing` conda channel.
- The public API does not change.
- The project follows the conventions of the reference project, version 0.2.1,
  and can receive later ones through `copier update`.
- The docs are on Read the Docs.

## Non-goals

- New features, new scenarios, or newer climate parameters (see "Later").
- Keeping any nbdev, Jekyll, Docker, or old CI file.
- GitHub Actions; the reference project has none yet.

## Anti-goals

- Silently different numbers. Every change in results is known and tested.
- Losing the Git history or Mike's uncommitted notebook edits.

## Approaches

How `calc_temp_increase()` works with `fair` 2:

- **A, chosen by Mike**: the energy balance model of `fair` 2 with the climate
  parameters of `fair` 1.6.4. Results differ by at most 0.013 K.
- **B, planned for later**: the same model with IPCC AR6 climate sensitivity.
  More current, but the plot moves away from the published figure.
- **C, rejected**: the full, emissions-driven `fair` 2 model. Much more setup
  and data, and no longer a like-for-like port.

Pinning `fair<2` and shipping a precomputed temperature table were discussed
earlier and not chosen.

## Design

### Repository

- Keep the GitHub repository `hydrocomputing/igwp` and its history. Work happens
  on the branch `feature/reference-project`.
- Remove the old files and generate the project with Copier from tag `v0.2.1`:
  `project_name=igwp`, `description=Improved Global Warming Potential`,
  `version=0.1.0`, `cli=false`, docs, notebooks, and conda on, PyPI and
  `https://anaconda.org/hydrocomputing` as upload targets, MIT license.
- Move files with `git mv` where possible, so that their history stays
  traceable: `igwp/` becomes `src/igwp/`.
- The CSV files must stay byte-identical. Two of them use old Mac line endings.
- Keep the copyright line `2021 hydrocomputing` in `LICENSE`. *(call)*
- Drop `CONTRIBUTING.md`; it describes nbdev. *(call)*
- Version 0.1.0, because the supported Python versions and the dependencies
  change while the API does not. *(call)*
- Author name and address are the template's defaults. *(call)*

### Code

- Public names, signatures, and defaults stay as they are, including the
  misspelled parameters `emissons` and `additional_emssions`.
- `igwp.__version__` stays available. `igwp/_nbdev.py` goes.
- The modules become ordinary source files without nbdev comments. Ruff's rules
  apply, so public functions get type hints.
- Dependencies: `fair>=2.2,<3`, `matplotlib`, `numpy`, `pandas`.

`calc_temp_increase()` keeps its result: a DataFrame with the columns RCP 2.6,
RCP 4.5, RCP 6, and RCP 8.5, and the years 1765 to 2500 as a float index. Inside:

- `fair` 2 has no RCP data. A new file in `src/igwp/data/` holds the methane
  forcing (`CH4_RF`) of the four scenarios, taken from `fair` 1.6.4, with a
  notice that states its source and license.
- The forcing is multiplied by 1.65, as today.
- `fair.energy_balance_model.EnergyBalanceModel` runs with two layers and a deep
  ocean efficacy of 1. Its heat capacities and transfer coefficients are derived
  in code from the `fair` 1.6.4 defaults, which are named constants: TCR 1.6 K,
  ECS 2.75 K, response times 239 and 4.1 years, 3.71 W/m² for doubled CO2, and
  69.661 years to doubling. The result should be about 9.82 and 136.5 W yr/m²/K
  for the capacities, 1.349 and 1.014 W/m²/K for the coefficients.

`plot_one()` fails with pandas 3 because it slices years without `.loc`. This is
fixed there, without changing the plot.

### Tests

Written before the code they cover:

- GWP, GWP*, and IGWP of all four scenarios equal the output of the old code.
- Temperatures differ from saved `fair` 1.6.4 output by at most 0.015 K.
- `additional_emssions` reproduces the example in the README.
- `plot_one()` and `plot_all()` run, and draw the expected lines.
- All data files are found in the installed wheel, not only in the source tree.

The reference values are small CSV files in `tests/`. The script that creates
them and the forcing file with `fair` 1.6.4 is kept in `scripts/`. *(call)*

### Documentation

- `index.ipynb`, with Mike's uncommitted corrections, becomes the usage
  notebook. The template's example notebook goes.
- The plots of `01_plotting.ipynb` move into the usage notebook. *(call)*
- The API reference comes from docstrings through Sphinx's own autodoc, because
  the old site had one and the notebooks no longer contain the code. *(call)*
- Notebooks are stored without outputs; the docs build runs them.
- The README keeps purpose, background, equation, and a short example. It loses
  the Jekyll tags and the HTML tables. Known typos are corrected.
- A note states that temperatures come from `fair` 2 and differ slightly from
  igwp 0.0.1.

### Publishing

Nothing here happens without Mike's explicit yes at that point:

1. Merge into `master` and rename the branch to `main`, as in the reference
   project. *(call)*
2. Connect the repository to Read the Docs through its GitHub App.
3. Turn off GitHub Pages and change the repository's website link. The old site
   is built from `docs/`, so it breaks with the merge. *(call)*
4. Run `pixi run release`, which tags `v0.1.0` and uploads to PyPI and the conda
   channel.

## Constraints

- Python `>=3.13`, from the conventions. On older versions, pip still offers
  the broken 0.0.1.
- Mike's checkout stays untouched; work happens in
  `.worktrees/reference-project`.
- Problems with the template are fixed in the reference project, not worked
  around here.

## Later

Approach B becomes a release of its own. It changes the named constants and the
reference values, after the AR6 numbers and matching response times have been
checked against the report.

## Left to the builder

File names of data, tests, and scripts, the internal structure of the
temperature calculation, and the order of the work.
