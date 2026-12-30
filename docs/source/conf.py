"""Sphinx configuration."""

from importlib.metadata import version as get_version

project = "igwp"
author = copyright = "Mike Müller"
release = version = get_version("igwp")

extensions = [
    "myst_nb",
    "sphinx.ext.autodoc",
    "sphinx_autodoc_typehints",
    "sphinx_copybutton",
    "sphinx_design",
    "sphinxcontrib.bibtex",
]
myst_enable_extensions = ["colon_fence", "dollarmath"]
bibtex_bibfiles = ["references.bib"]

# Copy only the code from examples with prompts
copybutton_exclude = ".linenos, .gp, .go"

html_theme = "furo"
# Shown on every page
html_title = f"{project} {release}"
html_static_path = ["_static"]
html_css_files = ["notebooks.css"]

nb_execution_mode = "auto"
nb_execution_raise_on_error = True
# On a new machine, Matplotlib first searches for fonts, which can take a while.
nb_execution_timeout = 300
# Also render formulas in HTML output, such as column names of pandas tables
myst_mathjax_classes = "tex2jax_process|mathjax_process|math|output_area|text_html"
mathjax4_config = {"tex": {"inlineMath": [["$", "$"], ["\\(", "\\)"]]}}
