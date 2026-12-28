import tomllib
from pathlib import Path

import igwp


def test_version_matches_pyproject():
    path = Path(__file__).parents[1] / "pyproject.toml"
    project = tomllib.loads(path.read_text(encoding="utf-8"))["project"]
    assert igwp.__version__ == project["version"]
