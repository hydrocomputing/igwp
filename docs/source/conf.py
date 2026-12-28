"""Sphinx configuration."""

from importlib.metadata import version as get_version

project = "igwp"
author = "Mike Müller"
release = version = get_version("igwp")

extensions = ["myst_nb", "sphinx.ext.autodoc"]
myst_enable_extensions = ["dollarmath"]

nb_execution_mode = "auto"
nb_execution_raise_on_error = True
