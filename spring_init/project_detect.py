"""Finds the build files of the projects around the directory the user is in."""

import os
from dataclasses import dataclass
from pathlib import Path

from . import config


@dataclass(frozen=True)
class BuildFile:
    path: Path
    tool: str


def find_build_file(start: Path) -> BuildFile | None:
    """Nearest Maven or Gradle build file in `start` or one of its parents."""
    for directory in (start, *start.parents):
        found = _build_file_in(directory)
        if found is not None:
            return found
    return None


def find_build_files_below(start: Path, max_depth: int = config.SCAN_MAX_DEPTH) -> list[BuildFile]:
    """Build files in the subdirectories of `start`, sorted by path.

    A project's own subdirectories are not searched, so the modules of a
    multi-module build do not show up as projects of their own.
    """
    found = []
    for directory, children in _walk(start, max_depth):
        build_file = _build_file_in(directory)
        if build_file is None:
            continue
        found.append(build_file)
        children.clear()
    return sorted(found, key=lambda build_file: build_file.path)


def _walk(start: Path, max_depth: int):
    """(directory, mutable list of children to descend into) below `start`."""
    base_depth = len(start.parts)
    for root, children, _files in os.walk(start):
        directory = Path(root)
        depth = len(directory.parts) - base_depth
        children[:] = [] if depth >= max_depth else sorted(
            name for name in children if not _skipped(name))
        if depth:
            yield directory, children


def _skipped(name: str) -> bool:
    return name.startswith(config.HIDDEN_PREFIX) or name in config.SCAN_SKIPPED_DIRS


def _build_file_in(directory: Path) -> BuildFile | None:
    for name, tool in config.BUILD_FILES:
        candidate = directory / name
        if candidate.is_file():
            return BuildFile(candidate, tool)
    return None
