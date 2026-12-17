"""Interactive prompts. Every prompt accepts 'q' to return to the previous one."""

from . import config, messages
from .errors import AbortedError, GoBack
from .fzf import Fzf, Row
from .metadata import Dependency, SelectField

NONE_KEY = "-"
NEW_KEY = "+"


class Prompter:
    def __init__(self, fzf: Fzf, read_line):
        self._fzf = fzf
        self._read_line = read_line

    def choose(self, label: str, field: SelectField, current: str | None) -> str:
        """Single choice; the current value is listed first so ENTER keeps it."""
        ordered = sorted(field.choices, key=lambda c: c.id != current)
        rows = [Row(c.id, (c.name, messages.DEFAULT_MARK if c.id == current else ""))
                for c in ordered]
        return self._fzf.menu(label, rows, messages.MENU_HEADER)

    def text(self, label: str, default: str) -> str:
        """Free text, pre-filled with the default; clearing it also keeps the default."""
        value = self._ask(messages.TEXT_PROMPT.format(label=label), default).strip()
        return value or default

    def dependencies(self, available: list[Dependency], chosen: list[str],
                     header: str = messages.DEPS_HEADER) -> list[str]:
        """Fuzzy multi-select. Already chosen ids start marked, listed first."""
        width = max((len(d.id) for d in available), default=0)
        rows = [Row(NONE_KEY, (" " * width, messages.DEPS_NONE, ""), "")]
        rows += [Row(d.id, (d.id.ljust(width), d.name, f"[{d.group}]"), d.description)
                 for d in available]
        index = {row.key: i for i, row in enumerate(rows)}
        marked = tuple(index[key] for key in chosen if key in index)
        try:
            picked = self._fzf.search(messages.LABEL_DEPENDENCIES, rows, header, marked, NONE_KEY)
        except GoBack as back:
            raise GoBack(_real(back.kept or [])) from back
        return _real(picked)

    def project(self, labels: list[tuple[str, str]]) -> int | None:
        """Pick one of the (directory, build tool) rows; None means create a new project."""
        rows = [Row(str(index), (directory, tool)) for index, (directory, tool) in enumerate(labels)]
        rows.append(Row(NEW_KEY, (messages.PICK_NEW, "")))
        try:
            key = self._fzf.menu(messages.LABEL_PICK_PROJECT, rows, messages.PICK_HEADER)
        except GoBack as back:
            # There is no previous question to go back to.
            raise AbortedError(messages.ABORTED) from back
        return None if key == NEW_KEY else int(key)

    def confirm(self, summary: str) -> bool:
        print(summary)
        answer = self._ask(messages.CONFIRM_GENERATE).strip().lower()
        return answer in messages.CONFIRM_YES

    def _ask(self, prompt: str, prefill: str = "") -> str:
        try:
            answer = self._read_line(prompt, prefill)
        except (EOFError, KeyboardInterrupt) as exc:
            raise AbortedError(messages.ABORTED) from exc
        if answer.strip() == config.BACK_KEY:
            raise GoBack()
        return answer


def _real(keys: list[str]) -> list[str]:
    return [key for key in keys if key != NONE_KEY]
