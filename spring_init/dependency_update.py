"""Edits the dependencies of an existing Maven or Gradle project in place."""

from dataclasses import dataclass, field
from functools import partial

from . import messages
from .build_formats import FORMATS, BuildFormat
from .catalog import Catalog, present_ids
from .dependency_plan import BuildNote, build_note, plan
from .errors import AbortedError, GoBack, ValidationError
from .feature_detect import build_only_ids, present_features
from .metadata import Metadata
from .project_detect import BuildFile


@dataclass(frozen=True)
class UpdateResult:
    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    note: BuildNote = field(default_factory=lambda: BuildNote([], []))


class DependencyUpdater:
    def __init__(self, catalog: Catalog, metadata: Metadata, prompter,
                 formats: dict[str, BuildFormat] = FORMATS):
        self._catalog = catalog
        self._metadata = metadata
        self._prompter = prompter
        self._formats = formats

    def run(self, build_file: BuildFile) -> UpdateResult:
        """Show the dependency screen with the current ones marked, then rewrite the build."""
        path, tool = build_file.path, build_file.tool
        build_format = self._formats[tool]
        project = build_format.read(path.read_text(), str(path))
        boot = project.boot_version()
        if not boot:
            raise ValidationError(messages.ERR_NO_BOOT_VERSION.format(path=path))
        offered = self._metadata.dependencies_for(boot)
        coordinates = self._catalog.coordinates(boot)
        offered_ids = {dep.id for dep in offered}
        before = present_ids(project, coordinates, offered_ids)
        reference = partial(self._reference, build_format, tool, project)
        before += present_features(reference, project, build_only_ids(coordinates, offered_ids))
        after = self._ask(offered, before)
        added = [dep_id for dep_id in after if dep_id not in before]
        removed = [dep_id for dep_id in before if dep_id not in after]
        if not added and not removed:
            return UpdateResult()
        old, new = reference(before), reference(after)
        edited = build_format.apply(project, new, plan(old, new, project), str(path))
        path.write_text(edited)
        return UpdateResult(added, removed, build_note(old, new, project))

    def _ask(self, offered, before: list[str]) -> list[str]:
        try:
            return self._prompter.dependencies(offered, before, messages.DEPS_HEADER_PROJECT)
        except GoBack as back:
            # There is no previous question to go back to.
            raise AbortedError(messages.ABORTED) from back

    def _reference(self, build_format: BuildFormat, tool: str, project, ids: list[str]):
        text = self._catalog.reference_build(tool, project.boot_version(), project.language(), ids)
        return build_format.read(text, tool)
