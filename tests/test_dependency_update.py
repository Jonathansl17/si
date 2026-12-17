import tempfile
import unittest
from pathlib import Path

from spring_init.dependency_update import DependencyUpdater
from spring_init.errors import AbortedError, GoBack, ValidationError
from spring_init.pom import read_pom
from tests.poms import PROJECT, SECURITY, SECURITY_TEST, WEB, reference
from tests.support import load_metadata

IDS = {"web": WEB, "security": SECURITY}


class FakeCatalog:
    def coordinates(self, boot_version):
        return {dep_id: tuple(c.split(":")) for dep_id, c in IDS.items()}

    def reference_pom(self, boot_version, language, dependencies):
        coordinates = [IDS[d] for d in dependencies]
        if "security" in dependencies:
            coordinates.append(SECURITY_TEST)
        return read_pom(reference(*coordinates), "ref")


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
        return DependencyUpdater(FakeCatalog(), load_metadata(), prompter).run(self.pom)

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

    def test_pom_without_boot_parent_is_rejected(self):
        self.pom.write_text(PROJECT.replace("spring-boot-starter-parent", "company-parent"))
        with self.assertRaises(ValidationError):
            self._run(FakePrompter([]))


if __name__ == "__main__":
    unittest.main()
