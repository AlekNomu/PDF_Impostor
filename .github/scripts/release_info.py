"""Read the release version and its notes for the Release workflow.

Usage: python .github/scripts/release_info.py --notes <output.md>

- Reads the version from pyproject.toml.
- Checks that the version shown in the app title (MainWindow.VERSION) matches it.
- Extracts the matching "## [x.y.z]" section of CHANGELOG.md into <output.md>.
- Writes ``version=x.y.z`` and ``tag=vx.y.z`` to $GITHUB_OUTPUT when it is set.

Fails (exit code 1) if any of these is missing or inconsistent, so a release can
never be published with a stale version number or without notes.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = ROOT / "pyproject.toml"
MAIN_WINDOW = ROOT / "impostor" / "gui" / "main_window.py"
CHANGELOG = ROOT / "CHANGELOG.md"


def read_version() -> str:
    with PYPROJECT.open("rb") as fh:
        return tomllib.load(fh)["project"]["version"]


def read_app_version() -> str:
    match = re.search(r'^\s*VERSION\s*=\s*"([^"]+)"', MAIN_WINDOW.read_text("utf-8"), re.M)
    if match is None:
        sys.exit(f"error: no VERSION constant found in {MAIN_WINDOW.relative_to(ROOT)}")
    return match.group(1)


def changelog_section(version: str) -> str:
    text = CHANGELOG.read_text("utf-8")
    heading = re.search(rf"^## \[{re.escape(version)}\].*$", text, re.M)
    if heading is None:
        sys.exit(f"error: CHANGELOG.md has no '## [{version}]' section")
    following = re.search(r"^(## \[|\[[^\]]+\]: )", text[heading.end() :], re.M)
    end = heading.end() + following.start() if following else len(text)
    body = text[heading.end() : end].strip()
    if not body:
        sys.exit(f"error: the CHANGELOG.md section for {version} is empty")
    return body + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--notes", type=Path, required=True, help="where to write the notes")
    args = parser.parse_args()

    version = read_version()
    app_version = read_app_version()
    if app_version != version:
        sys.exit(f"error: pyproject.toml says {version} but MainWindow.VERSION says {app_version}")

    args.notes.write_text(changelog_section(version), "utf-8")

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with Path(github_output).open("a", encoding="utf-8") as fh:
            fh.write(f"version={version}\ntag=v{version}\n")
    print(f"version {version}, notes written to {args.notes}")


if __name__ == "__main__":
    main()
