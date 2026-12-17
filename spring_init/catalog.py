"""What the service knows about a Spring Boot version: coordinates and reference builds."""

from . import config, messages
from .errors import HttpError, ValidationError
from .extract import read_member
from .metadata import Metadata
from .pom import Coordinate
from .request import DEPENDENCY_SEPARATOR

COORDINATES_KEY = "dependencies"
BUILD_FILE_NAMES = {tool: name for name, tool in config.BUILD_FILES}


class Catalog:
    """Asks Initializr through an injected HTTP client."""

    def __init__(self, client, metadata: Metadata):
        self._client = client
        self._metadata = metadata

    def coordinates(self, boot_version: str) -> dict[str, Coordinate]:
        """Dependency id -> groupId:artifactId, resolved for `boot_version`."""
        document = self._client.get_json(
            config.DEPENDENCIES_PATH, config.DEPENDENCIES_ACCEPT,
            {config.BOOT_VERSION_PARAM: boot_version})
        try:
            return {dep_id: (dep["groupId"], dep["artifactId"])
                    for dep_id, dep in document[COORDINATES_KEY].items()}
        except (KeyError, TypeError, AttributeError) as exc:
            raise HttpError(messages.ERR_BAD_JSON.format(
                url=config.DEPENDENCIES_PATH, reason=exc)) from exc

    def reference_build(self, tool: str, boot_version: str, language: str,
                        dependencies: list[str]) -> str:
        """The build file Initializr would generate for this selection, used only for diffing."""
        project_type = config.PROJECT_TYPES[tool]
        found = self._metadata.selects[config.TYPE_FIELD].find(project_type)
        if found is None:
            raise ValidationError(messages.ERR_NO_PROJECT_TYPE.format(type=project_type))
        params = {config.TYPE_FIELD: project_type,
                  config.BOOT_VERSION_PARAM: boot_version,
                  config.LANGUAGE_PARAM: language,
                  config.BASE_DIR_PARAM: "",
                  COORDINATES_KEY: DEPENDENCY_SEPARATOR.join(dependencies)}
        archive = self._client.get(found.action, params).body
        return read_member(archive, BUILD_FILE_NAMES[tool], found.action)


def present_ids(project, coordinates: dict[str, Coordinate],
                offered: set[str]) -> list[str]:
    """Offered dependency ids the project already declares, in file order.

    `project` is a Pom or a GradleBuild: anything with `declared()` coordinates.
    """
    by_coordinate: dict[Coordinate, list[str]] = {}
    for dep_id, coordinate in coordinates.items():
        if dep_id in offered and coordinate != config.BUILD_ONLY_COORDINATE:
            by_coordinate.setdefault(coordinate, []).append(dep_id)
    found = [dep_id for coordinate in project.declared()
             for dep_id in by_coordinate.get(coordinate, [])]
    return list(dict.fromkeys(found))
