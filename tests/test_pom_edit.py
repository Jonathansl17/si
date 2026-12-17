import unittest

from spring_init.dependency_plan import plan
from spring_init.pom import read_pom
from spring_init.pom_edit import apply
from tests.poms import (CLOUD_BOM, CLOUD_CONFIG, CLOUD_PROPERTY, PROJECT, SECURITY, WEB,
                        reference)


def edit(project, before, after):
    project, before, after = (read_pom(t, "test") for t in (project, before, after))
    return apply(project, after, plan(before, after, project), "test")


class ApplyTest(unittest.TestCase):
    def test_new_dependency_uses_the_project_indentation(self):
        edited = edit(PROJECT, reference(WEB), reference(WEB, SECURITY))
        expected = ("        <dependency>\n"
                    "            <groupId>org.springframework.boot</groupId>\n"
                    "            <artifactId>spring-boot-starter-security</artifactId>\n"
                    "        </dependency>\n"
                    "    </dependencies>\n")
        self.assertIn(expected, edited)

    def test_everything_else_is_kept_verbatim(self):
        edited = edit(PROJECT, reference(WEB), reference(WEB, SECURITY))
        self.assertIn("<!--        <dependency>", edited)
        self.assertTrue(edited.startswith(PROJECT.split("    </dependencies>")[0]))

    def test_removing_a_dependency_leaves_no_blank_line(self):
        edited = edit(PROJECT, reference(WEB), reference())
        self.assertNotIn("spring-boot-starter-webmvc</artifactId>", edited)
        self.assertIn("    <dependencies>\n<!--", edited)

    def test_bom_creates_dependency_management_before_build(self):
        edited = edit(PROJECT, reference(WEB),
                      reference(WEB, CLOUD_CONFIG, boms=CLOUD_BOM, properties=CLOUD_PROPERTY))
        management = edited.index("    <dependencyManagement>\n        <dependencies>\n"
                                  "            <dependency>\n")
        self.assertLess(edited.index("    </dependencies>"), management)
        self.assertLess(management, edited.index("    <build>"))
        self.assertIn("        <spring-cloud.version>2026.0.0</spring-cloud.version>\n"
                      "    </properties>", edited)

    def test_add_then_remove_round_trips_exactly(self):
        cloud = reference(WEB, CLOUD_CONFIG, boms=CLOUD_BOM, properties=CLOUD_PROPERTY)
        added = edit(PROJECT, reference(WEB), cloud)
        self.assertEqual(edit(added, cloud, reference(WEB)), PROJECT)


if __name__ == "__main__":
    unittest.main()
