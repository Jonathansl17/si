import tempfile
import unittest
from pathlib import Path

from spring_init.project_detect import find_build_file, find_build_files_below


class FindBuildFileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_found_from_a_subdirectory(self):
        (self.root / "pom.xml").write_text("<project/>")
        nested = self.root / "src" / "main"
        nested.mkdir(parents=True)
        found = find_build_file(nested)
        self.assertEqual((found.path, found.tool), (self.root / "pom.xml", "maven"))

    def test_gradle_kotlin_dsl_is_recognised(self):
        (self.root / "build.gradle.kts").write_text("")
        self.assertEqual(find_build_file(self.root).tool, "gradle-kotlin")

    def test_nearest_project_wins(self):
        (self.root / "pom.xml").write_text("<project/>")
        inner = self.root / "module"
        inner.mkdir()
        (inner / "pom.xml").write_text("<project/>")
        self.assertEqual(find_build_file(inner).path, inner / "pom.xml")


class FindBuildFilesBelowTest(unittest.TestCase):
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

    def paths(self, **kwargs):
        return [found.path for found in find_build_files_below(self.root, **kwargs)]

    def test_projects_in_nested_folders_are_found_sorted(self):
        second, first = self.pom("b", "api"), self.pom("a")
        self.assertEqual(self.paths(), [first, second])

    def test_modules_of_a_project_are_not_listed(self):
        parent = self.pom("app")
        self.pom("app", "module")
        self.assertEqual(self.paths(), [parent])

    def test_hidden_and_build_output_folders_are_skipped(self):
        self.pom(".git", "x")
        self.pom("target", "classes")
        self.assertEqual(self.paths(), [])

    def test_search_stops_at_max_depth(self):
        self.pom("a", "b", "c")
        self.assertEqual(self.paths(max_depth=2), [])
        self.assertEqual(len(self.paths(max_depth=3)), 1)

    def test_start_directory_itself_is_not_listed(self):
        (self.root / "pom.xml").write_text("<project/>")
        self.assertEqual(self.paths(), [])


if __name__ == "__main__":
    unittest.main()
