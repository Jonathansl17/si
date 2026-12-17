"""How to read and edit each kind of build file, behind one interface."""

from dataclasses import dataclass
from typing import Callable

from . import config, gradle_edit, pom_edit
from .gradle_build import read_gradle
from .pom import read_pom


@dataclass(frozen=True)
class BuildFormat:
    """`read(text, origin)` parses a build; `apply(project, after, changes, origin)` edits it."""
    read: Callable
    apply: Callable


def _gradle(kotlin_dsl: bool) -> BuildFormat:
    def read(text: str, origin: str):
        return read_gradle(text, kotlin_dsl)

    def apply(project, after, changes, origin: str) -> str:
        return gradle_edit.apply(project, after, changes)
    return BuildFormat(read, apply)


FORMATS = {
    config.MAVEN: BuildFormat(read_pom, pom_edit.apply),
    config.GRADLE: _gradle(kotlin_dsl=False),
    config.GRADLE_KOTLIN: _gradle(kotlin_dsl=True),
}
