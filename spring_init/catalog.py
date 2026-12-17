"""What the service knows about a Spring Boot version: coordinates and reference poms."""

from . import config, messages
from .errors import HttpError, ValidationError
from .metadata import Metadata
from .pom import DEPENDENCY_SECTION, Coordinate, Pom, read_pom
from .request import DEPENDENCY_SEPARATOR

COORDINATES_KEY = "dependencies"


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

    def reference_pom(self, boot_version: str, language: str, dependencies: list[str]) -> Pom:
        """The pom Initializr would generate for this selection, used only for diffing."""
        build_type = self._metadata.selects[config.TYPE_FIELD].find(config.MAVEN_BUILD_TYPE)
        if build_type is None:
            raise ValidationError(messages.ERR_NO_MAVEN_BUILD.format(type=config.MAVEN_BUILD_TYPE))
        path = build_type.action
        params = {config.TYPE_FIELD: config.MAVEN_BUILD_TYPE,
                  config.BOOT_VERSION_PARAM: boot_version,
                  config.LANGUAGE_PARAM: language,
                  COORDINATES_KEY: DEPENDENCY_SEPARATOR.join(dependencies)}
        response = self._client.get(path, params)
        return read_pom(response.body.decode(), path)


def present_ids(project: Pom, coordinates: dict[str, Coordinate],
                offered: set[str]) -> list[str]:
    """Offered dependency ids the project already declares, in pom order."""
    by_coordinate: dict[Coordinate, list[str]] = {}
    for dep_id, coordinate in coordinates.items():
        if dep_id in offered:
            by_coordinate.setdefault(coordinate, []).append(dep_id)
    declared = project.entries(DEPENDENCY_SECTION)
    return [dep_id for coordinate in declared for dep_id in by_coordinate.get(coordinate, [])]
