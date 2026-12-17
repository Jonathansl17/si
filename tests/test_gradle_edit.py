import unittest

from spring_init.dependency_plan import plan
from spring_init.gradle_build import read_gradle
from spring_init.gradle_edit import apply
from tests.gradle_scripts import (GROOVY_PROJECT, GROOVY_WEB, GROOVY_WEB_CLOUD, KOTLIN_PROJECT,
                                  KOTLIN_WEB, KOTLIN_WEB_CLOUD)


def edit(project, old, new, kotlin=False):
    builds = [read_gradle(source, kotlin) for source in (project, old, new)]
    return apply(builds[0], builds[2], plan(builds[1], builds[2], builds[0]))


class GroovyEditTest(unittest.TestCase):
    def test_adding_brings_property_bom_and_matches_indentation(self):
        edited = edit(GROOVY_PROJECT, GROOVY_WEB, GROOVY_WEB_CLOUD)
        self.assertIn("ext {\n    set('springCloudVersion', \"2026.0.0\")\n}\n\ndependencies {",
                      edited)
        self.assertIn("    implementation 'org.springframework.cloud:spring-cloud-starter-config'"
                      "\n    testImplementation", edited)
        self.assertIn("dependencyManagement {\n    imports {\n        mavenBom", edited)
        self.assertIn("springdoc-openapi-starter-webmvc-ui:3.2.1", edited)

    def test_removing_restores_the_original_text(self):
        added = edit(GROOVY_PROJECT, GROOVY_WEB, GROOVY_WEB_CLOUD)
        self.assertEqual(edit(added, GROOVY_WEB_CLOUD, GROOVY_WEB), GROOVY_PROJECT)

    def test_entries_the_user_removed_are_not_readded(self):
        project = GROOVY_PROJECT.replace(
            "    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'\n", "")
        edited = edit(project, GROOVY_WEB, GROOVY_WEB_CLOUD)
        self.assertNotIn("junit-platform-launcher", edited)


class KotlinEditTest(unittest.TestCase):
    def test_adding_uses_top_level_extra_and_plugins(self):
        edited = edit(KOTLIN_PROJECT, KOTLIN_WEB, KOTLIN_WEB_CLOUD, kotlin=True)
        self.assertIn('}\n\nextra["springCloudVersion"] = "2026.0.0"\n\ndependencies {', edited)
        self.assertIn('\tid("org.graalvm.buildtools.native") version "1.1.18"\n}', edited)
        self.assertIn('${property("springCloudVersion")}', edited)

    def test_round_trip(self):
        added = edit(KOTLIN_PROJECT, KOTLIN_WEB, KOTLIN_WEB_CLOUD, kotlin=True)
        self.assertEqual(edit(added, KOTLIN_WEB_CLOUD, KOTLIN_WEB, kotlin=True), KOTLIN_PROJECT)


if __name__ == "__main__":
    unittest.main()
