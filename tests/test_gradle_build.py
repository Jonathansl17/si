import unittest

from spring_init.gradle_build import BOMS, DEPENDENCIES, PLUGINS, PROPERTIES, read_gradle
from tests.gradle_scripts import GROOVY_PROJECT, GROOVY_WEB_CLOUD, KOTLIN_WEB_CLOUD


class GradleBuildTest(unittest.TestCase):
    def test_boot_version_from_the_plugin(self):
        self.assertEqual(read_gradle(GROOVY_PROJECT, False).boot_version(), "4.2.0")
        self.assertEqual(read_gradle("plugins {\n  java\n}\n", False).boot_version(), "")

    def test_language_from_plugins(self):
        self.assertEqual(read_gradle(GROOVY_PROJECT, False).language(), "java")
        self.assertEqual(read_gradle(KOTLIN_WEB_CLOUD, True).language(), "kotlin")
        self.assertEqual(read_gradle("plugins {\n  id 'groovy'\n}\n", False).language(), "groovy")

    def test_declared_skips_unreadable_and_repeated_entries(self):
        source = GROOVY_PROJECT.replace(
            "testRuntimeOnly", "testImplementation 'org.springdoc:springdoc-openapi-starter-"
                               "webmvc-ui'\n    testRuntimeOnly")
        declared = read_gradle(source, False).declared()
        self.assertEqual(declared[:2], [("org.springframework.boot", "spring-boot-starter-webmvc"),
                                        ("org.springdoc", "springdoc-openapi-starter-webmvc-ui")])
        self.assertEqual(len(declared), len(set(declared)))

    def test_sections_in_both_dialects(self):
        for source, kotlin in ((GROOVY_WEB_CLOUD, False), (KOTLIN_WEB_CLOUD, True)):
            build = read_gradle(source, kotlin)
            self.assertEqual(list(build.entries((PROPERTIES,))), ["springCloudVersion"])
            self.assertEqual(list(build.entries(BOMS)),
                             [("org.springframework.cloud", "spring-cloud-dependencies")])
            self.assertIn(("implementation", "org.springframework.cloud",
                           "spring-cloud-starter-config"), build.entries((DEPENDENCIES,)))

    def test_markers_and_build_artifacts(self):
        build = read_gradle(KOTLIN_WEB_CLOUD + "\nhibernate {\n}\n", True)
        self.assertEqual(build.build_artifacts(), {"hibernate"})
        self.assertIn("org.graalvm.buildtools.native", build.markers())
        self.assertIn("org.graalvm.buildtools.native", build.entries((PLUGINS,)))


if __name__ == "__main__":
    unittest.main()
