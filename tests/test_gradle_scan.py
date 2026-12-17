import unittest

from spring_init.gradle_scan import parse
from tests.gradle_scripts import KOTLIN_WEB_CLOUD


class ParseTest(unittest.TestCase):
    def test_top_level_blocks_and_statements(self):
        heads = [s.head for s in parse(KOTLIN_WEB_CLOUD)]
        self.assertEqual(heads, ["plugins", 'extra["springCloudVersion"] = "2026.0.0"',
                                 "dependencies", "dependencyManagement"])

    def test_nested_blocks_hold_their_statements(self):
        management = parse(KOTLIN_WEB_CLOUD)[-1]
        imports = management.children[0]
        self.assertEqual(imports.head, "imports")
        self.assertTrue(imports.children[0].text.startswith("mavenBom("))

    def test_braces_in_strings_templates_and_comments_do_not_count(self):
        source = ('a {\n  x "}${y("}")}"\n  // }\n  /* { */ z \'{\'\n}\nb\n')
        top = parse(source)
        self.assertEqual([s.head for s in top], ["a", "b"])
        self.assertEqual([c.text for c in top[0].children], ['x "}${y("}")}"', "z '{'"])

    def test_statement_with_block_spans_its_lines(self):
        source = "dependencies {\n  implementation('a:b') {\n    exclude group: 'c'\n  }\n}\n"
        statement = parse(source)[0].children[0]
        self.assertEqual(statement.head, "implementation('a:b')")
        self.assertTrue(statement.text.endswith("}"))

    def test_empty_script(self):
        self.assertEqual(parse("\n// nothing\n"), [])


if __name__ == "__main__":
    unittest.main()
