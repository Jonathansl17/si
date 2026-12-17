"""Decides which existing project, if any, `si` should edit."""

from pathlib import Path

from .project_detect import BuildFile, find_build_file, find_build_files_below


def choose_project(cwd: Path, prompter) -> BuildFile | None:
    """The project to edit, or None to create a new one.

    Inside a project, that project. Otherwise the only project found below
    `cwd`, or the one the user picks when there are several.
    """
    enclosing = find_build_file(cwd)
    if enclosing is not None:
        return enclosing
    below = find_build_files_below(cwd)
    if len(below) <= 1:
        return next(iter(below), None)
    labels = [(str(build.path.parent.relative_to(cwd)), build.tool) for build in below]
    picked = prompter.project(labels)
    return None if picked is None else below[picked]
