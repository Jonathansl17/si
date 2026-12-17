import unittest

from spring_init.xml_scan import parse, text_of


class ParseTest(unittest.TestCase):
    def test_positions_point_into_the_original_text(self):
        source = "<a>\n  <b>x</b>\n</a>"
        b = parse(source).path("a", "b")
        self.assertEqual(source[b.start:b.end], "<b>x</b>")
        self.assertEqual(text_of(b, source), "x")

    def test_commented_out_elements_are_ignored(self):
        source = "<a><!-- <b>gone</b> --><c/></a>"
        self.assertEqual([c.tag for c in parse(source).path("a").children], ["c"])

    def test_self_closing_and_declaration_are_handled(self):
        source = '<?xml version="1.0"?>\n<a><b/><c>1</c></a>'
        a = parse(source).path("a")
        self.assertEqual([c.tag for c in a.children], ["b", "c"])
        self.assertEqual(text_of(a.child("b"), source), "")

    def test_descendants_search_the_whole_subtree(self):
        source = "<a><b><id>1</id></b><id>2</id></a>"
        ids = parse(source).path("a").descendants("id")
        self.assertEqual([text_of(i, source) for i in ids], ["1", "2"])


if __name__ == "__main__":
    unittest.main()
