"""Create the methane forcing and the reference values of the tests.

This needs igwp 0.0.1 and fair 1.6.4, the last versions that work together:

    uv run --isolated --no-project --python 3.13 --with "igwp==0.0.1" \
      --with "fair==1.6.4" python scripts/make_reference_data.py
"""

import sys
from importlib.metadata import distribution, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_DATA = ROOT / "src" / "igwp" / "data"
TEST_DATA = ROOT / "tests" / "data"

VERSIONS = {"igwp": "0.0.1", "fair": "1.6.4"}

# Column of the methane forcing (CH4_RF) in the forcing data of fair 1.
METHANE_COLUMN = 9


def check_versions() -> None:
    """Stop unless the old versions are installed."""
    installed = {name: version(name) for name in VERSIONS}
    if installed != VERSIONS:
        sys.exit(f"needs {VERSIONS}, found {installed}")


def write_fair_license() -> None:
    """Copy the license of fair, which the forcing data is subject to."""
    files = distribution("fair").files or []
    (license_file,) = (path for path in files if path.name == "LICENSE")
    text = license_file.locate().read_text(encoding="utf-8")
    (PACKAGE_DATA / "LICENSE-fair.txt").write_text(text, encoding="utf-8")


def write_data() -> None:
    """Write the forcing, the temperatures, and the emissions."""
    # Only the old versions have these modules, so check the versions first.
    import pandas as pd
    from fair.RCPs import rcp6, rcp26, rcp45, rcp85

    from igwp.core import (
        calc_temp_increase,
        get_emission_data_paths,
        make_gwps_improved,
    )

    temperatures = calc_temp_increase()
    temperatures.to_csv(TEST_DATA / "temperatures.csv")

    scenarios = {"RCP 2.6": rcp26, "RCP 4.5": rcp45, "RCP 6": rcp6, "RCP 8.5": rcp85}
    forcing = {
        name: scenario.Forcing.forcing[:, METHANE_COLUMN]
        for name, scenario in scenarios.items()
    }
    pd.DataFrame(forcing, index=temperatures.index).to_csv(
        PACKAGE_DATA / "CH4_FORCING.csv"
    )

    gwps = {
        name: make_gwps_improved(path)
        for name, path in get_emission_data_paths().items()
    }
    pd.concat(gwps, names=["Scenario"]).to_csv(TEST_DATA / "gwps.csv")


def main() -> None:
    """Create all files."""
    check_versions()
    TEST_DATA.mkdir(parents=True, exist_ok=True)
    write_fair_license()
    write_data()


if __name__ == "__main__":
    main()
