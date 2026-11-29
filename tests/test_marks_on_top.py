import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from spring_init import marks_on_top
from spring_init.fzf import Row, on_top

ROWS = ["-\t(none)", "web\tSpring Web", "jpa\tSpring Data JPA", "lombok\tLombok"]


def run_script(script: str, *args: Path, selected: int | None = None) -> str:
    env = dict(os.environ)
    if selected is not None:
        env["FZF_SELECT_COUNT"] = str(selected)
    result = subprocess.run(["sh", "-c", script, "sh", *map(str, args)], env=env,
                            stdout=subprocess.PIPE, text=True, check=True)
    return result.stdout


class ReorderTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.dir)], check=True))
        self.rows, self.order = self.dir / "rows", self.dir / "order"
        self.picked, self.count = self.dir / "picked", self.dir / "count"
        self.placeholder = self.dir / "placeholder"
        marks_on_top.write_lines(self.rows, ROWS)
        marks_on_top.write_lines(self.placeholder, [])

    def reorder(self, picked: list[str], selected: int) -> str:
        marks_on_top.write_lines(self.picked, picked)
        return run_script(marks_on_top.REORDER, self.rows, self.order, self.picked,
                          self.count, self.placeholder, selected=selected)

    def test_marked_rows_move_to_top_in_marking_order(self):
        action = self.reorder([ROWS[3], ROWS[1]], selected=2)
        self.assertEqual(self.order.read_text().splitlines(),
                         [ROWS[3], ROWS[1], ROWS[0], ROWS[2]])
        self.assertEqual(self.count.read_text().strip(), "2")
        self.assertEqual(action, f"reload(cat '{self.order}')")

    def test_placeholder_hidden_while_something_is_marked(self):
        marks_on_top.write_lines(self.placeholder, [ROWS[0]])
        self.reorder([ROWS[2]], selected=1)
        self.assertEqual(self.order.read_text().splitlines(), [ROWS[2], ROWS[1], ROWS[3]])

    def test_placeholder_back_when_nothing_is_marked(self):
        marks_on_top.write_lines(self.placeholder, [ROWS[0]])
        self.reorder([ROWS[2]], selected=0)
        self.assertEqual(self.order.read_text().splitlines(), ROWS)

    def test_unmarking_everything_restores_natural_order(self):
        # With no marks fzf passes the row under the cursor, which must not move up.
        self.reorder([ROWS[2]], selected=0)
        self.assertEqual(self.order.read_text().splitlines(), ROWS)
        self.assertEqual(self.count.read_text().strip(), "0")

    def test_remark_marks_first_rows_then_goes_to_top(self):
        self.count.write_text("2\n")
        self.assertEqual(run_script(marks_on_top.REMARK, self.count),
                         "pos(1)+toggle+pos(2)+toggle+first")

    def test_remark_with_no_marks_only_goes_to_top(self):
        self.count.write_text("0\n")
        self.assertEqual(run_script(marks_on_top.REMARK, self.count), "first")


class OnTopTest(unittest.TestCase):
    def test_marked_rows_first_in_given_order(self):
        rows = [Row(key, ()) for key in ("-", "web", "jpa", "lombok")]
        self.assertEqual([r.key for r in on_top(rows, (3, 1))], ["lombok", "web", "-", "jpa"])

    def test_placeholder_dropped_only_when_something_is_marked(self):
        rows = [Row(key, ()) for key in ("-", "web", "jpa")]
        self.assertEqual([r.key for r in on_top(rows, (2,), "-")], ["jpa", "web"])
        self.assertEqual([r.key for r in on_top(rows, (), "-")], ["-", "web", "jpa"])

    def test_no_marks_keeps_order(self):
        rows = [Row(key, ()) for key in ("-", "web")]
        self.assertEqual(on_top(rows, ()), rows)


if __name__ == "__main__":
    unittest.main()
