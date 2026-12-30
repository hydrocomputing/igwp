"""Check and run releases. Use it through the Pixi tasks."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Blank line, list item, heading, quote, or table row in Markdown
NEW_BLOCK = re.compile(r"\s*($|[-*+]\s|\d+[.)]\s|#+\s|[>|]|-{3,}|={3,})")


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


def output(*args: str) -> str:
    """Return the output of a command and stop the release if it fails."""
    result = subprocess.run(args, cwd=ROOT, capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ReleaseError(result.stderr.strip())
    return result.stdout.strip()


def git(*args: str) -> str:
    """Return the output of a Git command."""
    return output("git", *args)


def git_files(*paths: str) -> list[str]:
    """Return the names of the existing files in Git."""
    # Without `-z`, Git quotes names with special characters.
    names = git("ls-files", "-z", "--", *paths).split("\0")
    for name in names:
        path = ROOT / name
        is_other = path.is_dir() or (path.is_symlink() and not path.exists())
        if name.startswith("src/") and is_other:
            raise ReleaseError(
                f"{name} is a submodule or a link that cannot be packaged. "
                "Replace it with files."
            )
    return [name for name in names if (ROOT / name).is_file()]


def check_new_files() -> None:
    """Refuse new files in `src`, because they would be missing in the packages."""
    options = ["--others", "--exclude-standard", "-z"]
    if names := git("ls-files", *options, "--", "src").strip("\0"):
        files = names.replace("\0", "\n")
        raise ReleaseError(f"add these files to Git or ignore them:\n{files}")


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


def changelog_sections() -> list[tuple[str, str]]:
    """Return the versions in the changelog with their changes."""
    path = ROOT / "CHANGELOG.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    _, *parts = re.split(r"^## +(.+?) *$", text, flags=re.MULTILINE)
    changes = [part.strip() for part in parts[1::2]]
    return list(zip(parts[::2], changes, strict=True))


def check_changelog(version: str) -> None:
    """Refuse a changelog that does not start with the changes in this version."""
    sections = changelog_sections()
    if not sections or sections[0][0] != version or not sections[0][1]:
        raise ReleaseError(
            f"CHANGELOG.md must start with a section `## {version}` "
            "that describes the changes"
        )


def join_lines(text: str) -> str:
    """Join the wrapped lines of a Markdown text, except in code blocks."""
    lines = []
    is_code = can_continue = False
    for line in text.splitlines():
        is_fence = line.lstrip().startswith(("```", "~~~"))
        if can_continue and not is_fence and not NEW_BLOCK.match(line):
            lines[-1] += f" {line.strip()}"
            continue
        lines.append(line)
        is_code ^= is_fence
        is_heading = line.startswith("#")
        can_continue = bool(line.strip()) and not (is_code or is_fence or is_heading)
    return "\n".join(lines)


def release_notes(version: str) -> str:
    """Return the changes in this version for GitHub, which shows each line break."""
    changes = dict(changelog_sections()).get(version)
    if not changes:
        raise ReleaseError(f"CHANGELOG.md has no changes for version {version}")
    return join_lines(changes)


def check_release(tag: str, docs: bool) -> None:
    """Run all checks that must pass before a release."""
    check_clean()
    check_untagged(tag)
    check_changelog(tag.removeprefix("v"))
    run("pixi", "lock", "--check")
    run_task("lint", "lint")
    run_task("test", "test")
    if docs:
        run_task("docs", "docs-build")


@contextmanager
def source_copy() -> Iterator[Path]:
    """Provide a copy of the files in Git.

    Build tools also package ignored files, which `git status` does not show.
    """
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory).resolve()
        for name in git_files():
            (source / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, source / name)
        yield source


def check_wheel(wheel: Path) -> None:
    """Refuse a wheel that does not contain exactly the files in Git."""
    with zipfile.ZipFile(wheel) as archive:
        names = {name for name in archive.namelist() if not name.endswith("/")}
    found = {n for n in names if not n.split("/")[0].endswith(".dist-info")}
    expected = {name.removeprefix("src/") for name in git_files("src")}
    if found != expected:
        raise ReleaseError(
            f"{wheel.name} has additional files {sorted(found - expected)} "
            f"and lacks {sorted(expected - found)}"
        )


def build() -> None:
    """Build the source archive, and the wheel from it."""
    check_new_files()
    dist = ROOT / "dist"
    with source_copy() as source:
        run("uv", "build", "--clear", "--out-dir", str(dist), str(source))
    for wheel in dist.glob("*.whl"):
        check_wheel(wheel)


def build_conda(target: str) -> None:
    """Build the conda package and put it into a channel or a local directory."""
    check_new_files()
    if "://" in target:
        options = ["--target-channel", target]
    else:
        options = ["--target-dir", str(ROOT / target), "--force"]
    with source_copy() as source:
        run("pixi", "publish", "--path", str(source), *options)


def check_code(name: str, version: str, commands: list[str]) -> str:
    """Return code that checks an installed package.

    It checks the version, imports all modules, and runs the commands with `--help`.
    """
    package = name.replace("-", "_")
    return f"""
import importlib, pkgutil, shutil, subprocess, sysconfig, {package}
assert {package}.__version__ == "{version}"
for module in pkgutil.walk_packages({package}.__path__, "{package}."):
    if not module.name.endswith(".__main__"):
        importlib.import_module(module.name)
for name in {commands}:
    command = shutil.which(name, path=sysconfig.get_path("scripts"))
    assert command, "missing command: " + name
    subprocess.run([command, "--help"], check=True, timeout=60)
"""


def test_wheel(name: str, version: str, code: str) -> None:
    """Install the built wheel into a fresh environment and check it."""
    package = name.replace("-", "_")
    wheels = list((ROOT / "dist").glob(f"{package}-{version}-*.whl"))
    if len(wheels) != 1:
        raise ReleaseError(f"expected one wheel for {version}, found {len(wheels)}")
    run(
        *("uv", "run", "--isolated", "--no-project", "--python", sys.executable),
        *("--with", str(wheels[0]), "python", "-c", code),
    )


def test_conda(name: str, version: str, channels: list[str | dict], code: str) -> None:
    """Build the conda package, install it into a fresh environment and check it."""
    names = [c if isinstance(c, str) else c["channel"] for c in channels]
    with tempfile.TemporaryDirectory() as directory:
        channel = Path(directory).resolve().as_uri()
        build_conda(channel)
        options = [part for c in [channel, *names] for part in ("--channel", c)]
        run(
            *("pixi", "exec", "--force-reinstall", *options),
            *("--spec", f"{name}=={version}", "--spec", "python"),
            *("python", "-c", code),
        )


def test_packages(config: dict) -> None:
    """Build and test the wheel and, if there is one, the conda package."""
    name, version = config["project"]["name"], config["project"]["version"]
    pixi = config["tool"]["pixi"]
    code = check_code(name, version, list(config["project"].get("scripts", {})))
    build()
    test_wheel(name, version, code)
    if "package" in pixi:
        test_conda(name, version, pixi["workspace"]["channels"], code)


def has_docs(config: dict) -> bool:
    """Tell whether the project has documentation."""
    return "docs" in config["tool"]["pixi"]["environments"]


def github_repository() -> str:
    """Return owner and name of the GitHub repository that is the remote `origin`."""
    # The URL can contain a token, so never show it.
    url = git("remote", "get-url", "origin")
    pattern = r"github\.com[:/](?:\d+/)?([^/]+/[^/]+?)(?:\.git)?/?"
    if not (match := re.search(f"{pattern}$", url)):
        raise ReleaseError("the Git remote `origin` is not a repository on GitHub")
    return match[1]


def github_release(config: dict) -> None:
    """Publish the release on GitHub, unless it already is there."""
    name, version = config["project"]["name"], config["project"]["version"]
    tag = f"v{version}"
    options = ["--repo", github_repository()]
    listing = ["--limit", "1000", "--json", "tagName", "--jq", ".[].tagName"]
    if tag in output("gh", "release", "list", *options, *listing).splitlines():
        print(f"{tag} is already on GitHub.")
        return
    # Without `--verify-tag`, `gh` creates a missing tag.
    options += ["--verify-tag", "--title", f"{name} {version}"]
    if re.search(r"(a|b|rc|dev)\d", version):
        options.append("--prerelease")
    run("gh", "release", "create", tag, *options, "--notes", release_notes(version))


def release(config: dict) -> None:
    """Check, build, test, tag and upload a release."""
    version = config["project"]["version"]
    tag = f"v{version}"
    check_release(tag, has_docs(config))
    test_packages(config)
    # Building must not have changed the source that gets tagged.
    check_clean()
    git("tag", "--annotate", tag, "--message", f"Release {version}")
    uploads = ["upload-pypi"]
    if "package" in config["tool"]["pixi"]:
        uploads.append("upload-conda")
    last_steps = f"git push origin {tag}\n    pixi run github-release"
    try:
        for task in uploads:
            run_task("build", task)
    except ReleaseError as error:
        commands = "\n    ".join(f"pixi run {task}" for task in uploads)
        raise ReleaseError(
            f"{error}\n{tag} exists, but only locally. Do not start `release` again. "
            f"Continue with these commands:\n    {commands}\n    {last_steps}"
        ) from error
    print(f"\nReleased {tag}. Continue with these commands:\n    {last_steps}")


def main() -> None:
    """Run the command given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    names = ["build", "check", "github-release", "package-test", "release", "tag-check"]
    for name in names:
        commands.add_parser(name)
    commands.add_parser("build-conda").add_argument("target")
    arguments = parser.parse_args()
    command = arguments.command
    config = read_config()
    tag = f"v{config['project']['version']}"
    try:
        if command == "build":
            build()
        elif command == "build-conda":
            build_conda(arguments.target)
        elif command == "check":
            check_release(tag, has_docs(config))
        elif command == "github-release":
            github_release(config)
        elif command == "package-test":
            test_packages(config)
        elif command == "tag-check":
            check_tagged(tag)
        else:
            release(config)
    except ReleaseError as error:
        sys.exit(f"Release stopped: {error}")


if __name__ == "__main__":
    main()
