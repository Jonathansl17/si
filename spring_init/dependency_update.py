"""Edits the dependencies of an existing Maven project in place."""

from dataclasses import dataclass, field
from pathlib import Path

from . import messages
from .catalog import Catalog, present_ids
from .dependency_plan import BuildNote, build_note, plan
from .errors import AbortedError, GoBack, ValidationError
from .metadata import Metadata
from .pom import Pom, read_pom
from .pom_edit import apply


@dataclass(frozen=True)
class UpdateResult:
    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    note: BuildNote = field(default_factory=lambda: BuildNote([], []))


class DependencyUpdater:
    def __init__(self, catalog: Catalog, metadata: Metadata, prompter):
        self._catalog = catalog
        self._metadata = metadata
        self._prompter = prompter

    def run(self, pom_path: Path) -> UpdateResult:
        """Show the dependency screen with the current ones marked, then rewrite the pom."""
        project = read_pom(pom_path.read_text(), str(pom_path))
        boot = project.boot_version()
        if not boot:
            raise ValidationError(messages.ERR_NO_BOOT_PARENT.format(path=pom_path))
        offered = self._metadata.dependencies_for(boot)
        coordinates = self._catalog.coordinates(boot)
        before = present_ids(project, coordinates, {dep.id for dep in offered})
        after = self._ask(offered, before)
        added = [dep_id for dep_id in after if dep_id not in before]
        removed = [dep_id for dep_id in before if dep_id not in after]
        if not added and not removed:
            return UpdateResult()
        old, new = self._reference(project, before), self._reference(project, after)
        edited = apply(project, new, plan(old, new, project), str(pom_path))
        pom_path.write_text(edited)
        return UpdateResult(added, removed, build_note(old, new, project))

    def _ask(self, offered, before: list[str]) -> list[str]:
        try:
            return self._prompter.dependencies(offered, before, messages.DEPS_HEADER_PROJECT)
        except GoBack as back:
            # There is no previous question to go back to.
            raise AbortedError(messages.ABORTED) from back

    def _reference(self, project: Pom, ids: list[str]) -> Pom:
        return self._catalog.reference_pom(project.boot_version(), project.language(), ids)
