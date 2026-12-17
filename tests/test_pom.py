import unittest

from spring_init.errors import ValidationError
from spring_init.pom import BOM_SECTION, DEPENDENCY_SECTION, PROPERTY_SECTION, read_pom
from tests.poms import CLOUD_BOM, CLOUD_PROPERTY, PROJECT, reference


class PomTest(unittest.TestCase):
    def setUp(self):
        self.pom = read_pom(PROJECT, "pom.xml")

    def test_dependencies_are_keyed_by_coordinate_skipping_comments(self):
        self.assertEqual(list(self.pom.entries(DEPENDENCY_SECTION)), [
            ("org.springframework.boot", "spring-boot-starter-webmvc"),
            ("org.springdoc", "springdoc-openapi-starter-webmvc-ui"),
        ])

    def test_boms_and_properties(self):
        ref = read_pom(reference(boms=CLOUD_BOM, properties=CLOUD_PROPERTY), "ref")
        self.assertEqual(list(ref.entries(BOM_SECTION)),
                         [("org.springframework.cloud", "spring-cloud-dependencies")])
        self.assertEqual(list(ref.entries(PROPERTY_SECTION)),
                         ["java.version", "spring-cloud.version"])

    def test_missing_section_has_no_entries(self):
        self.assertEqual(self.pom.entries(BOM_SECTION), {})

    def test_boot_version_comes_from_the_starter_parent(self):
        self.assertEqual(self.pom.boot_version(), "4.2.0")
        other = PROJECT.replace("spring-boot-starter-parent", "company-parent")
        self.assertEqual(read_pom(other, "pom.xml").boot_version(), "")

    def test_language_and_build_artifacts(self):
        self.assertEqual(self.pom.language(), "java")
        self.assertEqual(self.pom.build_artifacts(), {"spring-boot-maven-plugin"})
        kotlin = PROJECT.replace("spring-boot-maven-plugin", "kotlin-maven-plugin")
        self.assertEqual(read_pom(kotlin, "pom.xml").language(), "kotlin")

    def test_non_pom_is_rejected(self):
        with self.assertRaises(ValidationError):
            read_pom("<html></html>", "index.html")


if __name__ == "__main__":
    unittest.main()
