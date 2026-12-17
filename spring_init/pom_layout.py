"""Whitespace helpers so spliced elements match the pom's own indentation."""

from . import config
from .pom import Pom
from .xml_scan import Element

NEWLINE = "\n"


def line_start(source: str, position: int) -> int:
    return source.rfind(NEWLINE, 0, position) + 1


def indent_at(source: str, position: int) -> str:
    """Whitespace before `position` on its line; empty if other text precedes it."""
    prefix = source[line_start(source, position):position]
    return prefix if not prefix.strip() else ""


def unit(pom: Pom) -> str:
    """One indentation level, taken from the first child of <project>."""
    first = pom.root.children[0] if pom.root.children else None
    found = indent_at(pom.source, first.start) if first else ""
    return found[len(indent_at(pom.source, pom.root.start)):] or config.DEFAULT_INDENT


def child_indent(pom: Pom, parent: Element) -> str:
    if parent.children:
        return indent_at(pom.source, parent.children[0].start)
    return indent_at(pom.source, parent.start) + unit(pom)


def before_line(source: str, position: int) -> int:
    """Where to insert whole lines so they land just above the tag at `position`."""
    start = line_start(source, position)
    return start if not source[start:position].strip() else position


def element_span(source: str, element: Element) -> tuple[int, int]:
    """The element with its indentation and line break, so removing it leaves no gap."""
    start = before_line(source, element.start)
    end = element.end
    line_end = source.find(NEWLINE, end)
    if line_end != -1 and not source[end:line_end].strip():
        end = line_end + 1
    return start, end


def reindent(pom: Pom, element: Element, indent: str, level: str) -> str:
    """Element text from `pom`, re-indented to start at `indent` with `level` per depth."""
    base, step = indent_at(pom.source, element.start), unit(pom)
    lines = pom.source[element.start:element.end].split(NEWLINE)
    out = [indent + lines[0]]
    for line in lines[1:]:
        leading = line[:len(line) - len(line.lstrip())]
        depth = len(leading[len(base):]) // len(step)
        out.append(indent + level * depth + line.lstrip())
    return NEWLINE.join(out) + NEWLINE
