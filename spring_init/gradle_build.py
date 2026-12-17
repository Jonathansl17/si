"""Read-only view of a Gradle build script: what `si` needs to know and to diff.

Mirrors `pom.Pom`. Entries are the statements a dependency change can touch,
each keyed so two scripts can be compared even across Groovy and Kotlin
syntax: plugins by id, dependencies by configuration and groupId:artifactId,
BOM imports by groupId:artifactId, extra properties by name. Statements `si`
cannot read (version catalogs, project dependencies) have no key and are
never touched.
"""

from dataclasses import dataclass

from . import config
from .gradle_keys import (KOTLIN_PLUGIN_PREFIX, bom_key, dependency_key, plugin_key,
                          plugin_version, property_key)
from .gradle_scan import Statement, parse

PLUGINS = "plugins"
DEPENDENCIES = "dependencies"
MANAGEMENT = "dependencyManagement"
IMPORTS = "imports"
EXT = "ext"
BOMS = (MANAGEMENT, IMPORTS)
PROPERTIES = "properties"
SECTIONS = ((PLUGINS,), (DEPENDENCIES,), BOMS, (PROPERTIES,))
# Top-level blocks the sections live in; other blocks are only reported, never edited.
EDITED_BLOCKS = {PLUGINS, DEPENDENCIES, MANAGEMENT, EXT}
GROOVY_PLUGIN = "groovy"


@dataclass(frozen=True)
class GradleBuild:
    source: str
    statements: list[Statement]
    kotlin_dsl: bool

    def sections(self) -> tuple:
        return SECTIONS

    def block(self, path: tuple[str, ...]) -> Statement | None:
        """The nested block named by `path`, e.g. ("dependencyManagement", "imports")."""
        found, level = None, self.statements
        for name in path:
            found = next((s for s in level if s.body is not None and s.head == name), None)
            if found is None:
                return None
            level = found.children
        return found

    def entries(self, path: tuple[str, ...]) -> dict:
        """Key -> statement for one section, in file order."""
        if path == (PROPERTIES,):
            return self._properties()
        block = self.block(path)
        key_of = {(PLUGINS,): plugin_key, (DEPENDENCIES,): dependency_key, BOMS: bom_key}[path]
        children = block.children if block is not None else []
        return {key: s for s in children if (key := key_of(s.text)) is not None}

    def declared(self) -> list[tuple[str, str]]:
        """groupId:artifactId of every dependency, in file order, without repeats."""
        coordinates = [key[1:] for key in self.entries((DEPENDENCIES,))]
        return list(dict.fromkeys(coordinates))

    def boot_version(self) -> str:
        plugin = self.entries((PLUGINS,)).get(config.BOOT_PLUGIN)
        return plugin_version(plugin.text) if plugin is not None else ""

    def language(self) -> str:
        plugins = self.entries((PLUGINS,))
        if any(key.startswith(KOTLIN_PLUGIN_PREFIX) for key in plugins):
            return config.KOTLIN_LANGUAGE
        return config.GROOVY_LANGUAGE if GROOVY_PLUGIN in plugins else config.JAVA_LANGUAGE

    def markers(self) -> set[str]:
        """What build-only dependencies leave behind: plugins and extra blocks."""
        return set(self.entries((PLUGINS,))) | self.build_artifacts()

    def build_artifacts(self) -> set[str]:
        """Other top-level blocks (configurations, tasks, kotlin options): edited by hand."""
        return {s.head for s in self.statements
                if s.body is not None and s.head not in EDITED_BLOCKS}

    def _properties(self) -> dict:
        ext = self.block((EXT,))
        inside = [(property_key(s.text, nested=True), s) for s in (ext.children if ext else [])]
        top = [(property_key(s.text, nested=False), s) for s in self.statements]
        return {key: s for key, s in inside + top if key is not None}


def read_gradle(source: str, kotlin_dsl: bool) -> GradleBuild:
    return GradleBuild(source, parse(source), kotlin_dsl)
