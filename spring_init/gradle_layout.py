"""Indentation and block placement shared by the Gradle editing steps."""

from . import config
from .gradle_build import EXT, PROPERTIES, GradleBuild
from .gradle_scan import Statement
from .text_layout import NEWLINE, indent_at, line_span


def unit(build: GradleBuild) -> str:
    """One indentation level, taken from the first statement nested in a block."""
    first = next((s.children[0] for s in build.statements if s.children), None)
    found = indent_at(build.source, first.start) if first else ""
    return found or config.DEFAULT_INDENT


def container_path(build: GradleBuild, path: tuple[str, ...]) -> tuple[str, ...]:
    """Block path the section's statements live in; () means the top level."""
    if path != (PROPERTIES,):
        return path
    return () if build.kotlin_dsl and build.block((EXT,)) is None else (EXT,)


def child_indent(build: GradleBuild, block: Statement) -> str:
    if block.children:
        return indent_at(build.source, block.children[0].start)
    return indent_at(build.source, block.start) + unit(build)


def removal_span(source: str, statement: Statement) -> tuple[int, int]:
    """Its whole lines, plus one blank line when it sat between two blank lines."""
    start, end = line_span(source, statement.start, statement.end)
    if source[end:end + 1] == NEWLINE and source[max(start - 2, 0):start] == NEWLINE * 2:
        end += 1
    return start, end
