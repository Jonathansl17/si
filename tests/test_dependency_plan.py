import unittest

from spring_init.dependency_plan import diff, plan
from spring_init.pom import BOM_SECTION, DEPENDENCY_SECTION, PROPERTY_SECTION, read_pom
from tests.poms import (CLOUD_BOM, CLOUD_CONFIG, CLOUD_PROPERTY, PROJECT, SECURITY,
                        SECURITY_TEST, WEB, WEB_TEST, reference)


def pom(text):
    return read_pom(text, "test")


def by_path(changes):
    return {change.path: change for change in changes}


class PlanTest(unittest.TestCase):
    def test_added_dependency_brings_its_companions(self):
        before = pom(reference(WEB, WEB_TEST))
        after = pom(reference(WEB, SECURITY, SECURITY_TEST, WEB_TEST))
        change = by_path(plan(before, after, pom(PROJECT)))[DEPENDENCY_SECTION]
        self.assertEqual([a for _, a in change.add],
                         ["spring-boot-starter-security", "spring-boot-starter-security-test"])
        self.assertEqual(change.remove, [])

    def test_companion_the_user_already_dropped_is_not_readded(self):
        before = pom(reference(WEB, WEB_TEST))
        after = pom(reference(WEB, SECURITY, WEB_TEST))
        change = by_path(plan(before, after, pom(PROJECT)))[DEPENDENCY_SECTION]
        self.assertNotIn(("org.springframework.boot", "spring-boot-starter-webmvc-test"),
                         change.add)

    def test_removed_dependency_takes_bom_and_property_with_it(self):
        with_cloud = reference(WEB, CLOUD_CONFIG, boms=CLOUD_BOM, properties=CLOUD_PROPERTY)
        project = pom(with_cloud)
        changes = by_path(plan(project, pom(reference(WEB)), project))
        self.assertEqual([a for _, a in changes[DEPENDENCY_SECTION].remove],
                         ["spring-cloud-starter-config"])
        self.assertEqual(len(changes[BOM_SECTION].remove), 1)
        self.assertEqual(changes[PROPERTY_SECTION].remove, ["spring-cloud.version"])

    def test_hand_added_dependencies_are_never_touched(self):
        changes = plan(pom(reference(WEB)), pom(reference()), pom(PROJECT))
        removed = by_path(changes)[DEPENDENCY_SECTION].remove
        self.assertNotIn(("org.springdoc", "springdoc-openapi-starter-webmvc-ui"), removed)

    def test_diff_set_algebra(self):
        self.assertEqual(diff({"a", "b"}, {"b", "c", "d"}, {"a", "d"}), ({"c"}, {"a"}))


if __name__ == "__main__":
    unittest.main()
