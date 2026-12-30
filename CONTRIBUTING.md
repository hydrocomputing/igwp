# Contributing to igwp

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
| `pixi run package-test` | Build, install and check the packages |
| `pixi run release-check` | Check that a release may start |
| `pixi run release` | Check, build, tag and upload a release |
| `pixi run github-release` | Publish the release on GitHub |

GitHub Actions runs the tests for every pull request and every push to `main`, on
Python 3.11, 3.14, and 3.15. Linux and Windows belong to the workflow `CI`. macOS has
its own workflow, because GitHub does not always have a machine for it. Locally,
`pixi run -e test-py311 test` runs the tests on Python 3.11.

Describe changes that users will notice at the top of `CHANGELOG.md`, below a heading
with the next version, for example `## 1.2.0`.

## Releasing

Release from an up-to-date `main` without uncommitted or untracked files:

1. Change the version in `pyproject.toml`, make sure that `CHANGELOG.md` starts with it,
   and commit.
2. Run `pixi run release-check`. It changes nothing.
3. Run `pixi run release`. It repeats the checks, builds and tests the packages, creates
   the tag, and uploads.
4. Push the commit and the tag.
5. Run `pixi run github-release`. It publishes the release on GitHub with the changes from
   `CHANGELOG.md`. You can edit the text there afterwards.

`uv` needs a token for PyPI in the environment variable `UV_PUBLISH_TOKEN`. Pixi
needs a login for the conda channel, see `pixi auth login --help`. Log in
to GitHub once with `pixi run -e build gh auth login`.

The packages contain only files that are in Git. A new file in `src` that is neither in
Git nor ignored stops the build.

If `release` stops before it creates the tag, fix the cause and start it again. If an
upload fails, do not start it again but repeat the upload with `pixi run upload-pypi` or
`pixi run upload-conda`.

An uploaded version cannot be replaced. Yank it and correct the mistake with a new
version. Never move a tag.
