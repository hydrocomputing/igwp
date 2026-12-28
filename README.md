# igwp

Improved Global Warming Potential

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
| `pixi run release-check` | Check that a release may start |
| `pixi run release` | Check, build, tag and upload a release |

## Releasing

1. Change the version in `pyproject.toml` and commit.
2. Run `pixi run release`.
3. Push the commit and the tag.

If an upload fails, repeat it with `pixi run upload-pypi` or
`pixi run upload-conda`.
If the fix changes the source, yank the version and release the next one. Never
move a tag.
