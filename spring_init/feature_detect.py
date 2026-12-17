"""Finds build-only dependencies (GraalVM native, SBOM) an existing project uses.

Initializr lists them with a placeholder coordinate (spring-boot itself), so
they cannot be found among the declared dependencies. What they add are build
plugins, so one is present when the project has every plugin it brings.
"""

from typing import Callable

from . import config


def build_only_ids(coordinates: dict, offered: set[str]) -> list[str]:
    return [dep_id for dep_id, coordinate in coordinates.items()
            if dep_id in offered and coordinate == config.BUILD_ONLY_COORDINATE]


def present_features(reference: Callable, project, ids: list[str]) -> list[str]:
    """Ids in `ids` whose plugins the project has; `reference(ids)` renders a build."""
    if not ids:
        return []
    base, have = reference([]).markers(), project.markers()
    found = []
    for dep_id in ids:
        brought = reference([dep_id]).markers() - base
        if brought and brought <= have:
            found.append(dep_id)
    return found
