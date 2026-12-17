"""Line and indentation helpers shared by the pom and Gradle editors."""

from dataclasses import dataclass

NEWLINE = "\n"


@dataclass(frozen=True)
class Indent:
    """Where text starts (`at`) and how much each nesting level adds (`step`)."""
    at: str
    step: str


def line_start(source: str, position: int) -> int:
    return source.rfind(NEWLINE, 0, position) + 1


def indent_at(source: str, position: int) -> str:
    """Whitespace before `position` on its line; empty if other text precedes it."""
    prefix = source[line_start(source, position):position]
    return prefix if not prefix.strip() else ""


def before_line(source: str, position: int) -> int:
    """Where to insert whole lines so they land just above the text at `position`."""
    start = line_start(source, position)
    return start if not source[start:position].strip() else position


def line_span(source: str, start: int, end: int) -> tuple[int, int]:
    """The text with its indentation and line break, so removing it leaves no gap."""
    start = before_line(source, start)
    line_end = source.find(NEWLINE, end)
    if line_end != -1 and not source[end:line_end].strip():
        end = line_end + 1
    return start, end


def reindent(source: str, span: tuple[int, int], step: str, target: Indent) -> str:
    """Text at `span`, re-indented to `target`; `step` is one level as written in `source`."""
    start, end = span
    base = indent_at(source, start)
    lines = source[start:end].split(NEWLINE)
    indent, level = target.at, target.step
    out = [indent + lines[0]]
    for line in lines[1:]:
        leading = line[:len(line) - len(line.lstrip())]
        depth = len(leading[len(base):]) // max(len(step), 1)
        out.append(indent + level * depth + line.lstrip())
    return NEWLINE.join(out) + NEWLINE


def insert_lines(source: str, position: int, text: str) -> tuple[int, int, str]:
    """Splice whole lines just above the text at `position`."""
    at = before_line(source, position)
    if at == position and source[at - 1:at] != NEWLINE:
        text = NEWLINE + text
    return at, at, text
