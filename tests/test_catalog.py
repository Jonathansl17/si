import unittest

from spring_init.catalog import Catalog, present_ids
from spring_init.errors import HttpError
from spring_init.pom import read_pom
from tests.poms import PROJECT
from tests.support import load_metadata

WEBMVC = ("org.springframework.boot", "spring-boot-starter-webmvc")


class FakeClient:
    def __init__(self, document):
        self.document = document
        self.params = None

    def get_json(self, path, accept, params=None):
        self.params = params
        return self.document


class CoordinatesTest(unittest.TestCase):
    def test_maps_ids_to_coordinates_for_the_boot_version(self):
        client = FakeClient({"dependencies": {"web": {"groupId": WEBMVC[0],
                                                      "artifactId": WEBMVC[1]}}})
        coordinates = Catalog(client, load_metadata()).coordinates("4.2.0")
        self.assertEqual(coordinates, {"web": WEBMVC})
        self.assertEqual(client.params, {"bootVersion": "4.2.0"})

    def test_unexpected_document_is_an_http_error(self):
        with self.assertRaises(HttpError):
            Catalog(FakeClient({}), load_metadata()).coordinates("4.2.0")


class PresentIdsTest(unittest.TestCase):
    def test_only_offered_ids_declared_in_the_pom(self):
        project = read_pom(PROJECT, "pom.xml")
        coordinates = {"web": WEBMVC, "lombok": ("org.projectlombok", "lombok"),
                       "legacy-web": WEBMVC}
        self.assertEqual(present_ids(project, coordinates, {"web", "lombok"}), ["web"])


if __name__ == "__main__":
    unittest.main()
