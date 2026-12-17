import unittest

from spring_init.feature_detect import build_only_ids, present_features

BOOT = ("org.springframework.boot", "spring-boot")
PLUGINS = {"native": {"graalvm"}, "sbom": {"cyclonedx"}}


class Build:
    def __init__(self, markers):
        self._markers = set(markers)

    def markers(self):
        return self._markers


def reference(ids):
    return Build({"boot"}.union(*(PLUGINS[i] for i in ids)))


class FeatureDetectTest(unittest.TestCase):
    def test_build_only_ids_have_the_placeholder_coordinate(self):
        coordinates = {"native": BOOT, "web": ("g", "web"), "sbom": BOOT}
        self.assertEqual(build_only_ids(coordinates, {"native", "web"}), ["native"])

    def test_present_when_the_project_has_every_plugin_it_brings(self):
        project = Build({"boot", "graalvm"})
        self.assertEqual(present_features(reference, project, ["native", "sbom"]), ["native"])

    def test_nothing_to_check_makes_no_request(self):
        def failing(ids):
            raise AssertionError("no reference expected")
        self.assertEqual(present_features(failing, Build(set()), []), [])


if __name__ == "__main__":
    unittest.main()
