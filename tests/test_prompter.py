import unittest

from spring_init.errors import AbortedError, GoBack
from spring_init.metadata import Dependency
from spring_init.prompter import NEW_KEY, NONE_KEY, Prompter


class FakeFzf:
    def __init__(self, picked):
        self.picked = picked
        self.marked = None
        self.rows = None

    def search(self, prompt, rows, header, marked=(), placeholder=None):
        self.rows, self.marked = rows, marked
        return self.picked

    def menu(self, prompt, rows, header):
        self.rows = rows
        if isinstance(self.picked, BaseException):
            raise self.picked
        return self.picked


def reader(*answers):
    queue = list(answers)

    def read_line(prompt, prefill=""):
        answer = queue.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer
    return read_line


def dep(dep_id):
    return Dependency(dep_id, dep_id.title(), "", "Web", None)


class TextTest(unittest.TestCase):
    def test_default_is_prefilled_for_editing(self):
        seen = []

        def read_line(prompt, prefill=""):
            seen.append(prefill)
            return prefill.replace("example", "acme")
        self.assertEqual(Prompter(None, read_line).text("Group", "com.example"), "com.acme")
        self.assertEqual(seen, ["com.example"])

    def test_empty_answer_keeps_default(self):
        self.assertEqual(Prompter(None, reader("")).text("Group", "com.example"), "com.example")

    def test_answer_replaces_default(self):
        self.assertEqual(Prompter(None, reader(" io.acme ")).text("Group", "x"), "io.acme")

    def test_q_goes_back(self):
        with self.assertRaises(GoBack):
            Prompter(None, reader("q")).text("Group", "com.example")

    def test_ctrl_d_aborts(self):
        with self.assertRaises(AbortedError):
            Prompter(None, reader(EOFError())).text("Group", "com.example")


class ConfirmTest(unittest.TestCase):
    def test_enter_confirms_and_n_declines(self):
        self.assertTrue(Prompter(None, reader("")).confirm(""))
        self.assertFalse(Prompter(None, reader("n")).confirm(""))

    def test_q_goes_back(self):
        with self.assertRaises(GoBack):
            Prompter(None, reader("q")).confirm("")


class DependenciesTest(unittest.TestCase):
    def test_none_row_is_dropped_from_result(self):
        fzf = FakeFzf([NONE_KEY])
        self.assertEqual(Prompter(fzf, None).dependencies([dep("web")], []), [])

    def test_back_drops_none_row_from_kept_marks(self):
        class BackFzf(FakeFzf):
            def search(self, prompt, rows, header, marked=(), placeholder=None):
                raise GoBack([NONE_KEY, "web"])

        with self.assertRaises(GoBack) as raised:
            Prompter(BackFzf([]), None).dependencies([dep("web")], [])
        self.assertEqual(raised.exception.kept, ["web"])

    def test_previous_choices_start_marked(self):
        fzf = FakeFzf(["web"])
        Prompter(fzf, None).dependencies([dep("lombok"), dep("web")], ["web"])
        self.assertEqual([fzf.rows[i].key for i in fzf.marked], ["web"])

    def test_previous_choices_keep_their_marking_order(self):
        fzf = FakeFzf([])
        Prompter(fzf, None).dependencies([dep("lombok"), dep("web")], ["web", "lombok"])
        self.assertEqual([fzf.rows[i].key for i in fzf.marked], ["web", "lombok"])


class ProjectTest(unittest.TestCase):
    LABELS = [("a", "maven"), ("b/api", "gradle")]

    def test_picked_row_returns_its_index(self):
        fzf = FakeFzf("1")
        self.assertEqual(Prompter(fzf, reader()).project(self.LABELS), 1)
        self.assertEqual(fzf.rows[1].columns, ("b/api", "gradle"))

    def test_new_project_row_is_last_and_returns_none(self):
        fzf = FakeFzf(NEW_KEY)
        self.assertIsNone(Prompter(fzf, reader()).project(self.LABELS))
        self.assertEqual(fzf.rows[-1].key, NEW_KEY)

    def test_going_back_cancels(self):
        with self.assertRaises(AbortedError):
            Prompter(FakeFzf(GoBack()), reader()).project(self.LABELS)


if __name__ == "__main__":
    unittest.main()
