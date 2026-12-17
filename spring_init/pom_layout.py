"""Whitespace helpers so spliced elements match the pom's own indentation."""

from . import config
from .pom import Pom
from .text_layout import NEWLINE, before_line, indent_at, line_span
from .text_layout import Indent
from .text_layout import reindent as reindent_text
from .xml_scan import Element

__all__ = ["NEWLINE", "before_line", "child_indent", "element_span", "reindent", "unit"]


def unit(pom: Pom) -> str:
    """One indentation level, taken from the first child of <project>."""
    first = pom.root.children[0] if pom.root.children else None
    found = indent_at(pom.source, first.start) if first else ""
    return found[len(indent_at(pom.source, pom.root.start)):] or config.DEFAULT_INDENT


def child_indent(pom: Pom, parent: Element) -> str:
    if parent.children:
        return indent_at(pom.source, parent.children[0].start)
    return indent_at(pom.source, parent.start) + unit(pom)


def element_span(source: str, element: Element) -> tuple[int, int]:
    """The element with its indentation and line break, so removing it leaves no gap."""
    return line_span(source, element.start, element.end)


def reindent(pom: Pom, element: Element, indent: str, level: str) -> str:
    """Element text from `pom`, re-indented to start at `indent` with `level` per depth."""
    return reindent_text(pom.source, (element.start, element.end), unit(pom), Indent(indent, level))
