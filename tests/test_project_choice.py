import tempfile
import unittest
from pathlib import Path

from spring_init.project_choice import choose_project


class FakePrompter:
    def __init__(self, answer):
        self.answer = answer
        self.labels = None

    def project(self, labels):
        self.labels = labels
        return self.answer


class ChooseProjectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def pom(self, *parts):
        directory = self.root.joinpath(*parts)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "pom.xml").write_text("<project/>")
        return directory / "pom.xml"

    def test_enclosing_project_wins_without_asking(self):
        pom = self.pom()
        self.pom("other")
        prompter = FakePrompter(0)
        self.assertEqual(choose_project(self.root, prompter).path, pom)
        self.assertIsNone(prompter.labels)

    def test_nothing_found_means_new_project(self):
        self.assertIsNone(choose_project(self.root, FakePrompter(0)))

    def test_single_project_below_is_used_without_asking(self):
        pom = self.pom("app")
        prompter = FakePrompter(None)
        self.assertEqual(choose_project(self.root, prompter).path, pom)
        self.assertIsNone(prompter.labels)

    def test_several_projects_below_are_offered(self):
        self.pom("a")
        second = self.pom("b", "api")
        prompter = FakePrompter(1)
        self.assertEqual(choose_project(self.root, prompter).path, second)
        self.assertEqual(prompter.labels, [("a", "maven"), ("b/api", "maven")])

    def test_picking_new_project_returns_none(self):
        self.pom("a")
        self.pom("b")
        self.assertIsNone(choose_project(self.root, FakePrompter(None)))


if __name__ == "__main__":
    unittest.main()
