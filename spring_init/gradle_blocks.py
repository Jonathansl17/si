"""Creates the blocks a section needs and drops the ones a removal left empty."""

from .gradle_build import BOMS, DEPENDENCIES, EXT, GradleBuild
from .gradle_layout import child_indent, container_path, removal_span, unit
from .gradle_scan import BLOCK_CLOSE, BLOCK_OPEN, Statement
from .text_layout import NEWLINE, insert_lines, line_span

# Where a missing top-level block goes, as Initializr lays it out: (neighbour, goes after it).
PLACEMENT = {EXT: (DEPENDENCIES, False), BOMS[0]: (DEPENDENCIES, True)}


def ensure_block(build: GradleBuild, path: tuple[str, ...]) -> str:
    container = container_path(build, path)
    present = 0
    while present < len(container) and build.block(container[:present + 1]) is not None:
        present += 1
    missing = list(container[present:])
    if not missing:
        return build.source
    if present:
        parent = build.block(container[:present])
        text = _skeleton(missing, child_indent(build, parent), unit(build))
        start, end, text = insert_lines(build.source, parent.body[1], text)
        return build.source[:start] + text + build.source[end:]
    return _add_top_level(build, _skeleton(missing, "", unit(build)), missing[0])


def _add_top_level(build: GradleBuild, text: str, name: str) -> str:
    neighbour_name, goes_after = PLACEMENT.get(name, (None, False))
    neighbour = build.block((neighbour_name,)) if neighbour_name else None
    source = build.source
    if neighbour is None:
        return source.rstrip(NEWLINE) + NEWLINE + NEWLINE + text
    if not goes_after:
        start, end, text = insert_lines(source, neighbour.start, text + NEWLINE)
        return source[:start] + text + source[end:]
    position = line_span(source, neighbour.start, neighbour.end)[1]
    return source[:position] + NEWLINE + text + source[position:]


def _skeleton(names: list[str], indent: str, level: str) -> str:
    opening = [f"{indent}{level * depth}{name} {BLOCK_OPEN}" for depth, name in enumerate(names)]
    closing = [f"{indent}{level * depth}{BLOCK_CLOSE}" for depth, _ in enumerate(names)]
    return NEWLINE.join(opening + closing[::-1]) + NEWLINE


def prune(build: GradleBuild, path: tuple[str, ...]) -> str:
    """Drop a block a removal left empty, such as dependencyManagement { imports { } }."""
    container = container_path(build, path)
    outer = build.block(container[:1]) if container else None
    if outer is None or not _hollow(build.source, outer):
        return build.source
    start, end = removal_span(build.source, outer)
    return build.source[:start] + build.source[end:]


def _hollow(source: str, block: Statement) -> bool:
    """True when the block holds only whitespace and equally hollow blocks."""
    position = block.body[0]
    for child in block.children:
        if source[position:child.start].strip() or child.body is None:
            return False
        if not _hollow(source, child):
            return False
        position = child.end
    return not source[position:block.body[1]].strip()
