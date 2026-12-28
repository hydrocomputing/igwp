# igwp Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move igwp onto the reference project's skeleton and onto `fair` 2, without changing its API.

**Architecture:** Copier generates the project; the two modules and the data move to `src/igwp/`. A new private module turns methane forcing into temperatures with the energy balance model of `fair` 2. Reference values come from the published igwp 0.0.1 with `fair` 1.6.4.

**Tech Stack:** Python, Pixi, uv, Copier, pytest, Ruff, fair 2, pandas, Matplotlib, Sphinx with MyST-NB

**Spec:** `docs/superpowers/specs/2026-12-28-igwp-migration-design.md`

## Global Constraints

- Work only in `/Users/mike/Dev/hydrocomputing/igwp/.worktrees/reference-project` on `feature/reference-project`. All paths and commands are relative to it. Do not change Mike's checkout two levels up; reading it is fine.
- Never push, merge, tag, upload, or change anything on GitHub, PyPI, anaconda.org, or Read the Docs. Do not run `pixi run release`, `upload-pypi`, or `upload-conda`.
- Do not run `pixi run setup`: it changes the Git configuration shared with Mike's checkout. Run the hook with `git -c core.hooksPath=.githooks commit` where a task says so.
- Run `unset PIXI_WORKSPACE_MANIFEST` first in every shell.
- Python `>=3.13`; dependencies `fair>=2.2,<3`, `matplotlib`, `numpy`, `pandas`; version `0.1.0`.
- Public names, signatures, and defaults stay, including the parameters `emissons` and `additional_emssions`.
- The four `RCP*_EMISSIONS.csv` files stay byte-identical.
- If the template itself is at fault, stop and report it. It is fixed in the reference project, not here.

## Review Focus

1. `get_emission_data_paths("some/dir")` with a string: returns paths, as with a `Path`; igwp 0.0.1 raises `TypeError` (Task 2).
2. `additional_emssions` passed as a Series: the caller's Series is unchanged afterwards (Task 2).
3. Changing the DataFrame returned by `calc_temp_increase()`: the next call is unaffected (Task 2).
4. `plot_one()` called with a temperature Series: that Series is unchanged afterwards (Task 3).
5. `make_gwps_improved(start_year=1900, end_year=2100)`: returns 1880 to 2120, as in 0.0.1. It looks odd, but it must not change unnoticed (Task 2).

## File Structure

| File | Responsibility |
| --- | --- |
| `src/igwp/__init__.py` | Version, from the template |
| `src/igwp/core.py` | Public calculations |
| `src/igwp/_temperature.py` | Forcing to temperature with `fair` 2 |
| `src/igwp/plotting.py` | Public plots |
| `src/igwp/data/` | RCP emissions, methane forcing, notice, and license |
| `scripts/make_reference_data.py` | Creates forcing and reference values with old versions |
| `tests/data/` | Reference values |
| `tests/test_core.py`, `tests/test_temperature.py`, `tests/test_plotting.py` | Tests |
| `docs/source/usage.ipynb`, `docs/source/api.md` | Usage and API docs |

---

### Task 1: Skeleton and reference data

**Files:**
- Move: `igwp/{core,plotting}.py` and `igwp/data/` to `src/igwp/`; `index.ipynb` to `docs/source/usage.ipynb`
- Create: everything Copier generates, `scripts/make_reference_data.py`, `src/igwp/data/CH4_FORCING.csv`, `src/igwp/data/NOTICE.txt`, `src/igwp/data/LICENSE-fair.txt`, `tests/data/temperatures.csv`, `tests/data/gwps.csv`
- Modify: `pyproject.toml`, `LICENSE`
- Delete: all other old files, and `docs/source/example.ipynb`

**Interfaces:**
- Produces: `CH4_FORCING.csv` and `temperatures.csv` with the unnamed year index 1765.0 to 2500.0 and the columns `RCP 2.6`, `RCP 4.5`, `RCP 6`, `RCP 8.5`; `gwps.csv` with the columns `Scenario`, `Years`, `$CH_4$ GWP`, `$CH_4$ GWP*`, `$CH_4$ IGWP`.

- [ ] **Step 1: Move the files that stay and remove the rest**

```bash
mkdir -p src/igwp docs/source
git mv igwp/core.py igwp/plotting.py igwp/data src/igwp/
git mv index.ipynb docs/source/usage.ipynb
git rm -rq .devcontainer.json .github .gitignore 00_core.ipynb 01_plotting.ipynb \
  CONTRIBUTING.md LICENSE MANIFEST.in Makefile README.md docker-compose.yml \
  docs/.gitignore docs/Gemfile docs/Gemfile.lock docs/_config.yml docs/_data \
  docs/core.html docs/feed.xml docs/images docs/index.html docs/plotting.html \
  docs/sidebar.json docs/sitemap.xml igwp settings.ini setup.py
```

Run: `git ls-files`
Expected: only `docs/source/usage.ipynb`, `docs/superpowers/`, and `src/igwp/`

- [ ] **Step 2: Generate the project**

```bash
pixi exec --spec copier copier copy --defaults --vcs-ref v0.2.1 \
  -d project_name=igwp -d "description=Improved Global Warming Potential" \
  -d version=0.1.0 -d cli=false \
  https://github.com/hydrocomputing/reference-project-hydrocomputing.git .
rm docs/source/example.ipynb
```

Expected: `.copier-answers.yml` contains `_commit: v0.2.1`

- [ ] **Step 3: Adapt the generated files**

- `pyproject.toml`: `dependencies = ["fair>=2.2,<3", "matplotlib", "numpy", "pandas"]` and `license-files = ["LICENSE", "src/igwp/data/LICENSE-fair.txt", "src/igwp/data/NOTICE.txt"]`
- `LICENSE`: the copyright line becomes `Copyright (c) 2021 hydrocomputing`
- `docs/source/index.md`: the toctree entry `example` becomes `usage`

- [ ] **Step 4: Write `scripts/make_reference_data.py`**

It takes no arguments and locates the repository through `__file__`. Its docstring contains the command from Step 5. It writes these files at full float precision:

- `src/igwp/data/CH4_FORCING.csv`: `Forcing.forcing[:, 9]` of `rcp26`, `rcp45`, `rcp6`, and `rcp85` from `fair.RCPs`, not multiplied by 1.65, with the index of `calc_temp_increase()`
- `tests/data/temperatures.csv`: the result of `igwp.core.calc_temp_increase()`
- `tests/data/gwps.csv`: `make_gwps_improved()` for each path of `get_emission_data_paths()`, joined with `pd.concat(..., names=["Scenario"])`
- `src/igwp/data/LICENSE-fair.txt`: the `LICENSE` file from the installed `fair` 1.6.4 distribution, through `importlib.metadata`

It stops with an error unless igwp is 0.0.1 and `fair` is 1.6.4.

- [ ] **Step 5: Run it with the old versions**

```bash
uv run --isolated --no-project --python 3.13 --with "igwp==0.0.1" --with "fair==1.6.4" \
  python scripts/make_reference_data.py
```

Expected: `CH4_FORCING.csv` and `temperatures.csv` have 737 lines, `gwps.csv` has 2945

- [ ] **Step 6: Write `src/igwp/data/NOTICE.txt`**

```text
CH4_FORCING.csv contains the methane radiative forcing (CH4_RF, in W/m2) of the
scenarios RCP3PD (RCP 2.6), RCP4.5, RCP6, and RCP8.5. It was extracted from the
*_MIDYEAR_RADFORCING.csv files of FaIR 1.6.4
(https://github.com/OMS-NetZero/FAIR), which is licensed under the Apache
License 2.0; see LICENSE-fair.txt. Only this one column was taken over; its
values are unchanged.

Original data: M. Meinshausen, S. Smith et al. (2011), "The RCP GHG
concentrations and their extension from 1765 to 2300", Climatic Change,
DOI 10.1007/s10584-011-0156-z.
```

- [ ] **Step 7: Verify**

Run: `pixi run test`
Expected: 1 passed (`test_version_matches_pyproject`)

Run: `git add -A && git diff --cached -M --summary master | grep EMISSIONS`
Expected: four renames, each `(100%)`

`pixi run lint` and `pixi run docs-build` still fail here. Lint is clean after Task 3, the docs after Task 4.

- [ ] **Step 8: Commit**

```bash
git commit -m "Generate the project from the reference project"
```

---

### Task 2: Calculations with fair 2

**Files:**
- Create: `src/igwp/_temperature.py`, `tests/test_temperature.py`, `tests/test_core.py`
- Modify: `src/igwp/core.py`

**Interfaces:**
- Consumes: the CSV files from Task 1
- Produces, in `igwp._temperature`:
  - `calc_layers(tcr: float, ecs: float, response_times: tuple[float, float], forcing_2co2: float, doubling_time: float) -> tuple[np.ndarray, np.ndarray]`, returning heat capacities and heat transfer coefficients, top layer first
  - `calc_temperature(forcing: np.ndarray) -> np.ndarray`, one value per year
- Produces, in `igwp.core`, with unchanged parameters and defaults: `GWP100_CH4`, `get_emission_data_paths`, `calc_temp_increase`, `calc_gwpstar_emissions`, `read_data`, `make_gwps`, `make_gwps_improved`

- [ ] **Step 1: Write the failing tests**

`tests/test_temperature.py`:

```python
def test_layers_of_fair_1_defaults():
    capacities, transfers = calc_layers(1.6, 2.75, (239.0, 4.1), 3.71, 69.661)
    assert capacities == pytest.approx([9.82, 136.5], rel=1e-3)
    assert transfers == pytest.approx([1.349, 1.014], rel=1e-3)


def test_no_forcing_means_no_warming():
    assert calc_temperature(np.zeros(10)) == pytest.approx(np.zeros(10))
```

`tests/test_core.py`, with `DATA = Path(__file__).parent / "data"`:

```python
def test_temperatures_stay_close_to_fair_1():
    expected = pd.read_csv(DATA / "temperatures.csv", index_col=0)
    result = calc_temp_increase()
    pd.testing.assert_index_equal(result.index, expected.index)
    assert list(result.columns) == ["RCP 2.6", "RCP 4.5", "RCP 6", "RCP 8.5"]
    assert (result - expected).abs().max().max() <= 0.015


def test_temperature_results_are_independent():
    calc_temp_increase().iloc[:] = 99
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
    assert result.loc[2005:2008].to_numpy() == pytest.approx(
        np.array(expected), abs=1e-6
    )
    assert additional.to_dict() == {2005: 0.1, 2006: 0.5, 2007: 0.2}


def test_data_path_may_be_a_string():
    assert get_emission_data_paths("some/dir")["RCP 6"] == Path(
        "some/dir/RCP6_EMISSIONS.csv"
    )
```

- [ ] **Step 2: Run them to see them fail**

Run: `pixi run test`
Expected: collection errors, `No module named 'igwp._temperature'` and `No module named 'fair.forward'`

- [ ] **Step 3: Implement `src/igwp/_temperature.py`**

Named constants hold the `fair` 1.6.4 defaults: TCR 1.6, ECS 2.75, response times (239.0, 4.1), forcing for doubled CO2 3.71, doubling time 69.661. A comment says that they are the only values to change for newer climate parameters.

`calc_layers()` converts the impulse response to two layers. With response times `d`, all arrays in the order of `d`:

```python
k = 1 - (d / doubling_time) * (1 - np.exp(-doubling_time / d))
q = np.array([tcr - ecs * k[1], ecs * k[0] - tcr]) / (forcing_2co2 * (k[0] - k[1]))
feedback = 1 / q.sum()
top = 1 / (q / d).sum()
rate_sum, rate_product = (1 / d).sum(), 1 / d.prod()
exchange = (rate_sum - rate_product * top / feedback) * top - feedback
deep = exchange * feedback / (rate_product * top)
return np.array([top, deep]), np.array([feedback, exchange])
```

`calc_temperature()` creates `EnergyBalanceModel(capacities, transfers, deep_ocean_efficacy=1, forcing_4co2=2 * 3.71, n_timesteps=len(forcing))` with the constant instead of the number, calls `add_forcing(forcing, timestep=1)` and `run()`, and returns the first column of `temperature`.

- [ ] **Step 4: Update `src/igwp/core.py`**

- Remove the nbdev comments; keep `__all__`. Add type hints and a module docstring. Give `GWP100_CH4` a `#:` comment so that autodoc finds it.
- `calc_temp_increase()` reads `CH4_FORCING.csv`, multiplies by 1.65, and applies `calc_temperature()` per column. Its docstring says that results differ from igwp 0.0.1 by at most 0.013 K.
- `get_emission_data_paths()` wraps `data_path` in `Path` and finds the package data relative to `__file__`.
- Docstrings: `:param: name` becomes `:param name:`. Fix typos in prose only.

- [ ] **Step 5: Run the tests**

Run: `pixi run test`
Expected: all pass

Run: `pixi run -e lint ruff check src/igwp/core.py src/igwp/_temperature.py tests scripts`
Expected: `All checks passed!`

- [ ] **Step 6: Commit**

```bash
git add src tests && git commit -m "Calculate temperatures with fair 2"
```

---

### Task 3: Plotting

**Files:**
- Create: `tests/test_plotting.py`
- Modify: `src/igwp/plotting.py`

**Interfaces:**
- Consumes: `igwp.core` from Task 2
- Produces: `plot_one(ax, name, path, make_df, temp_increases)`, returning both axes, and `plot_all(rcp_scenarios, make_df=make_gwps)`, returning `None`

- [ ] **Step 1: Write the failing tests**

Call `matplotlib.use("Agg")` before importing `pyplot`, and close all figures after each test with an autouse fixture.

```python
def test_plot_one_draws_emissions_and_temperature():
    temperatures = calc_temp_increase()["RCP 2.6"]
    before = temperatures.copy()
    _, ax = plt.subplots()
    path = get_emission_data_paths()["RCP 2.6"]
    ax1, ax2 = plot_one(ax, "RCP 2.6", path, make_gwps_improved, temperatures)
    assert (ax1.get_title(), len(ax1.lines), len(ax2.lines)) == ("RCP 2.6", 3, 1)
    years, values = ax2.lines[0].get_data()
    assert (years[0], years[-1]) == (1900, 2100)
    assert values[0] == 0
    assert values[-1] == pytest.approx(before[2100.0] - before[1900.0])
    pd.testing.assert_series_equal(temperatures, before)


@pytest.mark.parametrize(
    ("make_df", "lines"), [(make_gwps, 2), (make_gwps_improved, 3)]
)
def test_plot_all_draws_every_scenario(make_df: Callable, lines: int):
    plot_all(get_emission_data_paths(), make_df=make_df)
    axes = plt.gcf().axes
    assert [ax.get_title() for ax in axes[:4]] == [
        "RCP 2.6",
        "RCP 4.5",
        "RCP 6",
        "RCP 8.5",
    ]
    assert [len(ax.lines) for ax in axes] == [lines] * 4 + [1] * 4
```

- [ ] **Step 2: Run them to see them fail**

Run: `pixi run test`
Expected: three failures with `KeyError: 1900`

- [ ] **Step 3: Fix `src/igwp/plotting.py`**

Select years with `.loc` and subtract the first value without changing the input. Remove the nbdev comments, keep `__all__`, add type hints and a module docstring. Everything that affects the look of the plot stays.

- [ ] **Step 4: Run all checks**

Run: `pixi run format && pixi run test && pixi run pylint`
Expected: all tests pass, Pylint reports nothing

Run: `pixi run lint`
Expected: no findings outside `docs/source/usage.ipynb`. Fix findings in the notebook now as well, so that lint passes.

- [ ] **Step 5: Commit, from here on with the hook**

```bash
git add -A && git -c core.hooksPath=.githooks commit -m "Make the plots work with pandas 3"
```

---

### Task 4: Documentation

**Files:**
- Create: `docs/source/api.md`
- Modify: `docs/source/usage.ipynb`, `docs/source/index.md`, `docs/source/conf.py`, `README.md`

**Interfaces:**
- Consumes: docstrings of `igwp.core` and `igwp.plotting`

- [ ] **Step 1: Build the docs to see them fail**

Run: `pixi run docs-build`
Expected: FAIL; the first cell of `usage.ipynb` imports `nbdev`

- [ ] **Step 2: Turn `usage.ipynb` into the usage notebook**

- Take over Mike's uncommitted edits from `../../index.ipynb`: the corrected paragraph under "Add emissions for some years and see effects", the reformatted cells, and the heading "Show the Numbers", as a level 3 heading.
- Title: `# Usage`. Remove the nbdev cell and the introduction, background, and install cells; they move to `index.md`.
- After "Plot all results", add a section "Plot GWP and GWP* only" with `plot_all(rcp_scenarios, make_df=make_gwps)`, from the old `01_plotting.ipynb`.
- Correct the sentence below the first plot to: "This plot reproduces Fig. 1 of the paper describing IGWP, although it does not use this name: https://www.nature.com/articles/s41612-019-0086-4."
- No outputs and no execution counts. Every cell has an `id`; `nbformat_minor` is 5.

- [ ] **Step 3: Write the other pages**

- `conf.py`: `extensions = ["myst_nb", "sphinx.ext.autodoc"]` and `myst_enable_extensions = ["dollarmath"]`
- `api.md`: title `# API`, then one `{eval-rst}` block per module with `automodule` and `:members:` for `igwp.core` and `igwp.plotting`
- `index.md`: "Why an improved version", "Scientific background", the equation with its legend, and "Install" from `git show master:README.md`, without the `{% raw %}` tags; toctree with `usage` and `api`
- `README.md`: the same purpose, background, and equation; install with `pip install igwp`, and with `pixi add igwp` after adding the channel `https://conda.anaconda.org/hydrocomputing`; the first example without its output; a link to `https://igwp.readthedocs.io`; then the generated sections "Development" and "Releasing" unchanged
- Both pages contain: "Since version 0.1.0, temperatures are calculated with FaIR 2. They differ from igwp 0.0.1 by at most 0.013 K. GWP, GWP*, and IGWP are unchanged."
- Correct in both: "pollutions" to "pollutants", "warming- equivalent" to "warming-equivalent", "flow term faction" to "flow term fraction", "change of rate" to "rate of change"

- [ ] **Step 4: Verify**

Run: `pixi run docs-build`
Expected: `build succeeded.` without warnings

Run: `grep -c 'id="igwp\.' docs/_build/html/api.html; ls docs/_build/html/_images/*.png; grep -rn 'raw %}' README.md docs/source`
Expected: 9 API entries, two plots, no Jekyll tags

Look at both plots: four panels, dashed temperature line in each, legend to the right.

- [ ] **Step 5: Commit**

```bash
git add -A && git -c core.hooksPath=.githooks commit -m "Move the documentation to Sphinx"
```

---

### Task 5: Packages and final check

**Files:**
- Modify: only what a failed check requires

- [ ] **Step 1: Test the built wheel outside the source tree, on both Python versions**

```bash
pixi run build-wheel
WHEEL=$(ls "$PWD"/dist/igwp-0.1.0-*.whl)
for v in 3.13 3.14; do
  (cd / && uv run --isolated --no-project --python $v --with "$WHEEL" python -c "
from igwp.core import calc_temp_increase, get_emission_data_paths
assert all(p.is_file() for p in get_emission_data_paths().values())
assert calc_temp_increase().shape == (736, 4)
print('ok')")
done
unzip -l "$WHEEL" | grep -E "NOTICE|LICENSE|csv"
```

Expected: `ok` twice; five CSV files, the notice, and both licenses in the wheel

- [ ] **Step 2: Test the conda package the same way**

```bash
pixi run build-conda
T=$(mktemp -d) && mkdir -p "$T/channel/noarch" && cp conda-dist/igwp-0.1.0-*.conda "$T/channel/noarch/"
pixi exec --spec rattler-index rattler-index fs "$T/channel"
(cd / && pixi exec -c "file://$T/channel" -c conda-forge --spec igwp python -c "
from igwp.core import calc_temp_increase
assert calc_temp_increase().shape == (736, 4)
print('ok')")
```

Expected: `ok`

- [ ] **Step 3: Run the release checks**

Run: `git status --short && pixi run release-check && pixi run docs-build`
Expected: clean tree, everything passes. This neither tags nor uploads.

- [ ] **Step 4: Check that Mike's checkout is unchanged**

```bash
git -C ../.. -c filter.clean-nbs.clean=cat -c filter.clean-nbs.required=false \
  --no-optional-locks status --short --branch
```

Expected: `master`, with the three notebooks modified as before

- [ ] **Step 5: Commit fixes, if any, and report**

Report the largest temperature difference, the coverage, and anything about the template that had to be changed or worked around.

---

## After this plan

These steps need Mike's yes one by one and are not part of the implementation:

1. Merge into `master` and rename it to `main`. Mike's uncommitted notebook edits block the merge in his checkout. Task 4 takes over those in `index.ipynb`; the other two notebooks differ only in outputs and metadata. Save them as a patch before discarding them, and remove the nbdev `include.path` from the Git configuration.
2. Connect Read the Docs through its GitHub App.
3. Turn off GitHub Pages and change the website link of the repository.
4. Run `pixi run release`, then push the tag.
