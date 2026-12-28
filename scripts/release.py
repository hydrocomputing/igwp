"""Check and run releases. Use it through the Pixi tasks."""

import argparse
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReleaseError(Exception):
    """A release must not start or continue."""


def read_config() -> dict:
    """Return the content of `pyproject.toml`."""
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def run(*args: str) -> None:
    """Run a command and stop the release if it fails."""
    print(f"\n==> {' '.join(args)}", flush=True)
    if subprocess.run(args, cwd=ROOT).returncode:
        raise ReleaseError(f"failed: {' '.join(args)}")


def run_task(environment: str, task: str) -> None:
    """Run a Pixi task.

    A nested `pixi run` stays in the calling environment unless told otherwise.
    """
    run("pixi", "run", "--environment", environment, task)


def git(*args: str) -> str:
    """Return the output of a Git command."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise ReleaseError(result.stderr.strip())
    return result.stdout.strip()


def check_clean() -> None:
    """Refuse uncommitted or untracked files."""
    if changes := git("status", "--porcelain"):
        raise ReleaseError(f"the working tree is not clean:\n{changes}")


def check_untagged(tag: str) -> None:
    """Refuse a version that was already released."""
    if git("tag", "--list", tag):
        raise ReleaseError(
            f"{tag} already exists. Bump the version, or repeat a failed upload "
            "of the unchanged source with the upload tasks."
        )


def check_tagged(tag: str) -> None:
    """Refuse a source that is not exactly the tagged one."""
    check_clean()
    if not git("tag", "--list", tag):
        raise ReleaseError(f"{tag} does not exist. Start with `pixi run release`.")
    if git("rev-parse", "HEAD") != git("rev-parse", f"{tag}^{{commit}}"):
        raise ReleaseError(f"the current commit is not {tag}. Check out the tag first.")


def check_release(tag: str) -> None:
    """Run all checks that must pass before a release."""
    check_clean()
    check_untagged(tag)
    run("pixi", "lock", "--check")
    run_task("lint", "lint")
    run_task("test", "test")


def test_wheel(name: str, version: str) -> None:
    """Install the built wheel into a fresh environment and import it."""
    package = name.replace("-", "_")
    wheels = list((ROOT / "dist").glob(f"{package}-{version}-*.whl"))
    if len(wheels) != 1:
        raise ReleaseError(f"expected one wheel for {version}, found {len(wheels)}")
    code = f"import {package}; assert {package}.__version__ == '{version}'"
    run(
        *("uv", "run", "--isolated", "--no-project", "--python", sys.executable),
        *("--with", str(wheels[0]), "python", "-c", code),
    )


def release(name: str, version: str, tag: str, conda: bool) -> None:
    """Check, build, tag and upload a release."""
    check_release(tag)
    run_task("build", "build-wheel")
    test_wheel(name, version)
    if conda:
        run_task("build", "build-conda")
    # Building must not have changed the source that gets tagged.
    check_clean()
    git("tag", "--annotate", tag, "--message", f"Release {version}")
    run_task("build", "upload-pypi")
    if conda:
        run_task("build", "upload-conda")
    print(f"\nReleased {tag}. Publish the tag with: git push origin {tag}")


def main() -> None:
    """Run the command given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "release", "tag-check"])
    command = parser.parse_args().command
    config = read_config()
    name, version = config["project"]["name"], config["project"]["version"]
    tag = f"v{version}"
    try:
        if command == "check":
            check_release(tag)
        elif command == "tag-check":
            check_tagged(tag)
        else:
            conda = "package" in config["tool"]["pixi"]
            release(name, version, tag, conda)
    except ReleaseError as error:
        sys.exit(f"Release stopped: {error}")


if __name__ == "__main__":
    main()
