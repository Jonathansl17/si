"""Read-only view of a pom.xml: what `si` needs to know and to diff.

Entries are the pieces a dependency change can touch, each keyed so two poms
can be compared: project dependencies and BOM imports by groupId:artifactId,
properties by name.
"""

from dataclasses import dataclass

from . import config, messages
from .errors import ValidationError
from .xml_scan import Element, parse, text_of

PROJECT = "project"
PARENT = "parent"
VERSION = "version"
GROUP_ID = "groupId"
ARTIFACT_ID = "artifactId"
PROPERTIES = "properties"
DEPENDENCIES = "dependencies"
DEPENDENCY = "dependency"
MANAGEMENT = "dependencyManagement"
BUILD = "build"

DEPENDENCY_SECTION = (DEPENDENCIES,)
BOM_SECTION = (MANAGEMENT, DEPENDENCIES)
PROPERTY_SECTION = (PROPERTIES,)
SECTIONS = (DEPENDENCY_SECTION, BOM_SECTION, PROPERTY_SECTION)

Coordinate = tuple[str, str]


@dataclass(frozen=True)
class Pom:
    source: str
    root: Element

    def sections(self) -> tuple:
        return SECTIONS

    def declared(self) -> list[Coordinate]:
        """groupId:artifactId of every project dependency, in file order."""
        return list(self.entries(DEPENDENCY_SECTION))

    def section(self, path: tuple[str, ...]) -> Element | None:
        return self.root.path(*path)

    def entries(self, path: tuple[str, ...]) -> dict:
        """Key -> element for one section, in file order."""
        section = self.section(path)
        if section is None:
            return {}
        if path == PROPERTY_SECTION:
            return {child.tag: child for child in section.children}
        return {self.coordinate(c): c for c in section.all_children(DEPENDENCY)}

    def coordinate(self, element: Element) -> Coordinate:
        return (text_of(element.child(GROUP_ID), self.source),
                text_of(element.child(ARTIFACT_ID), self.source))

    def boot_version(self) -> str:
        """Version of the spring-boot-starter-parent; empty when the parent is another pom."""
        parent = self.root.child(PARENT)
        if parent is None or text_of(parent.child(ARTIFACT_ID), self.source) != config.BOOT_PARENT:
            return ""
        return text_of(parent.child(VERSION), self.source)

    def language(self) -> str:
        kotlin = config.KOTLIN_PLUGIN in self.build_artifacts()
        return config.KOTLIN_LANGUAGE if kotlin else config.JAVA_LANGUAGE

    def markers(self) -> set[str]:
        """What build-only dependencies leave behind: their <build> artifacts."""
        return self.build_artifacts()

    def build_artifacts(self) -> set[str]:
        """artifactIds named anywhere under <build>: plugins and annotation processors."""
        build = self.root.child(BUILD)
        if build is None:
            return set()
        return {text_of(a, self.source) for a in build.descendants(ARTIFACT_ID)}


def read_pom(source: str, origin: str) -> Pom:
    """Parse a pom; `origin` (a path or URL) names it in the error."""
    root = parse(source).child(PROJECT)
    if root is None:
        raise ValidationError(messages.ERR_NOT_A_POM.format(path=origin))
    return Pom(source, root)
