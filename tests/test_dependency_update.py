import tempfile
import unittest
from pathlib import Path

from spring_init.dependency_update import DependencyUpdater
from spring_init.errors import AbortedError, GoBack, ValidationError
from spring_init.project_detect import BuildFile
from tests.gradle_scripts import GROOVY_PROJECT, GROOVY_WEB, GROOVY_WEB_CLOUD
from tests.poms import PROJECT, SECURITY, SECURITY_TEST, WEB, reference
from tests.support import load_metadata

IDS = {"web": WEB, "security": SECURITY}


class FakeCatalog:
    def coordinates(self, boot_version):
        return {dep_id: tuple(c.split(":")) for dep_id, c in IDS.items()}

    def reference_build(self, tool, boot_version, language, dependencies):
        coordinates = [IDS[d] for d in dependencies]
        if "security" in dependencies:
            coordinates.append(SECURITY_TEST)
        return reference(*coordinates)


class FakePrompter:
    def __init__(self, answer):
        self.answer = answer
        self.chosen = None

    def dependencies(self, available, chosen, header):
        self.chosen = chosen
        if isinstance(self.answer, BaseException):
            raise self.answer
        return self.answer


class UpdaterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pom = Path(self.tmp.name) / "pom.xml"
        self.pom.write_text(PROJECT)

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, prompter):
        return DependencyUpdater(FakeCatalog(), load_metadata(), prompter).run(
            BuildFile(self.pom, "maven"))

    def test_current_dependencies_start_marked(self):
        prompter = FakePrompter(["web"])
        self._run(prompter)
        self.assertEqual(prompter.chosen, ["web"])

    def test_unchanged_selection_leaves_the_file_alone(self):
        result = self._run(FakePrompter(["web"]))
        self.assertEqual((result.added, result.removed), ([], []))
        self.assertEqual(self.pom.read_text(), PROJECT)

    def test_added_dependency_is_written_with_companions(self):
        result = self._run(FakePrompter(["web", "security"]))
        self.assertEqual(result.added, ["security"])
        self.assertIn("spring-boot-starter-security-test", self.pom.read_text())

    def test_back_cancels_because_there_is_no_previous_question(self):
        with self.assertRaises(AbortedError):
            self._run(FakePrompter(GoBack(["web"])))
        self.assertEqual(self.pom.read_text(), PROJECT)

    def test_pom_without_boot_version_is_rejected(self):
        self.pom.write_text(PROJECT.replace("spring-boot-starter-parent", "company-parent"))
        with self.assertRaises(ValidationError):
            self._run(FakePrompter([]))


class GradleCatalog:
    """'modulith' stands in for any dependency that brings a BOM and a property."""

    def coordinates(self, boot_version):
        return {"web": ("org.springframework.boot", "spring-boot-starter-webmvc"),
                "modulith": ("org.springframework.cloud", "spring-cloud-starter-config")}

    def reference_build(self, tool, boot_version, language, dependencies):
        return GROOVY_WEB_CLOUD if "modulith" in dependencies else GROOVY_WEB


class GradleUpdaterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.script = Path(self.tmp.name) / "build.gradle"
        self.script.write_text(GROOVY_PROJECT)

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, answer):
        prompter = FakePrompter(answer)
        result = DependencyUpdater(GradleCatalog(), load_metadata(), prompter).run(
            BuildFile(self.script, "gradle"))
        return prompter, result

    def test_add_then_remove_round_trips(self):
        prompter, result = self._run(["web", "modulith"])
        self.assertEqual((prompter.chosen, result.added), (["web"], ["modulith"]))
        self.assertIn("dependencyManagement {", self.script.read_text())
        _, result = self._run(["web"])
        self.assertEqual(result.removed, ["modulith"])
        self.assertEqual(self.script.read_text(), GROOVY_PROJECT)


if __name__ == "__main__":
    unittest.main()
