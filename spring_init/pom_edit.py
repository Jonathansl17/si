"""Applies a dependency plan to the pom text, leaving everything else as written."""

from .dependency_plan import SectionChange
from .pom import Pom, read_pom
from .pom_layout import NEWLINE, before_line, child_indent, element_span, reindent, unit
from .xml_scan import Element

# Top-level order Initializr uses; a missing section goes before the first later one present.
SECTION_ORDER = ("properties", "dependencies", "dependencyManagement", "build")


def apply(project: Pom, after: Pom, changes: list[SectionChange], origin: str) -> str:
    """Return the edited pom text. `after` supplies the elements being added."""
    source = project.source
    for change in changes:
        if change.add:
            source = _ensure_section(read_pom(source, origin), change.path)
    pom = read_pom(source, origin)
    splices = []
    for change in changes:
        splices += _section_splices(pom, after, change)
    for start, end, text in sorted(splices, key=lambda s: s[0], reverse=True):
        source = source[:start] + text + source[end:]
    for change in changes:
        if change.remove:
            source = _prune(read_pom(source, origin), change.path)
    return source


def _prune(pom: Pom, path: tuple[str, ...]) -> str:
    """Drop a section left with nothing in it, such as an emptied <dependencyManagement>."""
    outer = pom.section(path[:1])
    if outer is None or not _hollow(pom.source, outer):
        return pom.source
    start, end = element_span(pom.source, outer)
    return pom.source[:start] + pom.source[end:]


def _hollow(source: str, element: Element) -> bool:
    """True when the element holds only whitespace and equally hollow children."""
    position = element.inner_start
    for child in element.children:
        self_closing = child.inner_start == child.end
        if source[position:child.start].strip() or self_closing or not _hollow(source, child):
            return False
        position = child.end
    return not source[position:element.inner_end].strip()


def _section_splices(pom: Pom, after: Pom, change: SectionChange) -> list:
    current, wanted = pom.entries(change.path), after.entries(change.path)
    splices = [(*element_span(pom.source, current[key]), "") for key in change.remove]
    if change.add:
        section = pom.section(change.path)
        indent, level = child_indent(pom, section), unit(pom)
        text = "".join(reindent(after, wanted[key], indent, level) for key in change.add)
        splices.append(_insert_lines(pom.source, section.inner_end, text))
    return splices


def _insert_lines(source: str, tag_start: int, text: str) -> tuple[int, int, str]:
    """Splice whole lines just above the tag starting at `tag_start`."""
    position = before_line(source, tag_start)
    if position == tag_start and source[position - 1:position] != NEWLINE:
        text = NEWLINE + text
    return position, position, text


def _ensure_section(pom: Pom, path: tuple[str, ...]) -> str:
    parent, missing = pom.root, list(path)
    while missing and parent.child(missing[0]) is not None:
        parent = parent.child(missing.pop(0))
    if not missing:
        return pom.source
    indent, level = child_indent(pom, parent), unit(pom)
    text = _skeleton(missing, indent, level)
    anchor = _anchor(parent, missing[0]) if parent is pom.root else None
    tag_start = anchor.start if anchor else parent.inner_end
    start, end, text = _insert_lines(pom.source, tag_start, text)
    return pom.source[:start] + text + pom.source[end:]


def _anchor(root: Element, tag: str) -> Element | None:
    later = SECTION_ORDER[SECTION_ORDER.index(tag) + 1:]
    return next((c for c in root.children if c.tag in later), None)


def _skeleton(tags: list[str], indent: str, level: str) -> str:
    opening = [f"{indent}{level * depth}<{tag}>" for depth, tag in enumerate(tags)]
    closing = [f"{indent}{level * depth}</{tag}>" for depth, tag in enumerate(tags)]
    return NEWLINE.join(opening + closing[::-1]) + NEWLINE
