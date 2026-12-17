"""Applies a dependency plan to a Gradle build script, leaving everything else as written."""

from .dependency_plan import SectionChange
from .gradle_blocks import ensure_block, prune
from .gradle_build import BOMS, DEPENDENCIES, PROPERTIES, GradleBuild, read_gradle
from .gradle_layout import child_indent, container_path, removal_span, unit
from .gradle_scan import Statement
from .text_layout import NEWLINE, Indent, indent_at, insert_lines, line_span, reindent

# Sections whose block is dropped once a removal leaves it empty.
PRUNED = (BOMS, (PROPERTIES,))


def apply(project: GradleBuild, after: GradleBuild, changes: list[SectionChange]) -> str:
    """Return the edited script text. `after` supplies the statements being added."""
    source = project.source
    for change in changes:
        if change.add:
            source = ensure_block(_reread(project, source), change.path)
    build = _reread(project, source)
    splices = []
    for change in changes:
        splices += _splices(build, after, change)
    for start, end, text in sorted(splices, key=lambda s: s[0], reverse=True):
        source = source[:start] + text + source[end:]
    for change in changes:
        if change.remove and change.path in PRUNED:
            source = prune(_reread(project, source), change.path)
    return source


def _reread(project: GradleBuild, source: str) -> GradleBuild:
    return read_gradle(source, project.kotlin_dsl)


def _splices(build: GradleBuild, after: GradleBuild, change: SectionChange) -> list:
    current, wanted = build.entries(change.path), after.entries(change.path)
    splices = [(*removal_span(build.source, current[key]), "") for key in change.remove]
    if not change.add:
        return splices
    default = _insertion(build, change.path, list(current.values()))
    kept = {key: s for key, s in current.items() if key not in change.remove}
    groups: dict[tuple[int, str], list[str]] = {}
    for key in change.add:
        position, indent = _neighbour(build, kept, list(wanted), key) or default
        groups.setdefault((position, indent), []).append(
            reindent(after.source, (wanted[key].start, wanted[key].end),
                     unit(after), Indent(indent, unit(build))))
    for (position, indent), texts in groups.items():
        text = "".join(texts) + (NEWLINE if not indent and not current else "")
        splices.append(insert_lines(build.source, position, text))
    return splices


def _neighbour(build: GradleBuild, kept: dict, order: list, key):
    """Insert above the first statement that follows `key` in the reference, if the
    project has it, so new lines sit with their configuration as Initializr orders them."""
    following = order[order.index(key) + 1:]
    statement = next((kept[k] for k in following if k in kept), None)
    if statement is None:
        return None
    return statement.start, indent_at(build.source, statement.start)


def _insertion(build: GradleBuild, path: tuple[str, ...], current: list[Statement]):
    """(position to insert lines above, their indentation) for new section statements."""
    container = container_path(build, path)
    if container:
        block = build.block(container)
        return block.body[1], child_indent(build, block)
    if current:
        last = current[-1]
        return line_span(build.source, last.start, last.end)[1], ""
    anchor = build.block((DEPENDENCIES,))
    return (anchor.start if anchor else len(build.source)), ""
