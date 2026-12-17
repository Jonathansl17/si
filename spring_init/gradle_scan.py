"""Splits a Gradle build script (Groovy or Kotlin DSL) into nested statements.

Only what editing dependencies needs: where each statement starts and ends,
the text before its `{ ... }` block, and the statements inside that block.
Strings and comments are skipped so braces inside them do not count.
"""

from dataclasses import dataclass, field

OPENERS = "({["
CLOSERS = ")}]"
BLOCK_OPEN = "{"
BLOCK_CLOSE = "}"
NEWLINE = "\n"
SEPARATORS = " \t\r\n;"
LINE_COMMENT = "//"
BLOCK_COMMENT_OPEN = "/*"
BLOCK_COMMENT_CLOSE = "*/"
QUOTES = ("'''", '"""', "'", '"')
ESCAPE = "\\"
TEMPLATE_OPEN = "${"
INTERPOLATING = ('"""', '"')


@dataclass(frozen=True)
class Statement:
    start: int
    end: int
    text: str
    head: str
    body: tuple[int, int] | None = None
    children: list["Statement"] = field(default_factory=list)


def parse(source: str) -> list[Statement]:
    return parse_range(source, 0, len(source))


def parse_range(source: str, low: int, high: int) -> list[Statement]:
    statements, position = [], _skip_blank(source, low, high)
    while position < high:
        end, body = _statement_end(source, position, high)
        statements.append(_statement(source, position, end, body))
        position = _skip_blank(source, end, high)
    return statements


def _statement(source: str, start: int, end: int, body) -> Statement:
    text = source[start:end].rstrip()
    end = start + len(text)
    if body is None:
        return Statement(start, end, text, " ".join(text.split()))
    head = " ".join(source[start:body[0] - 1].split())
    return Statement(start, end, text, head, body, parse_range(source, *body))


def _skip_blank(source: str, position: int, high: int) -> int:
    while position < high:
        if source[position] in SEPARATORS:
            position += 1
        elif source.startswith((LINE_COMMENT, BLOCK_COMMENT_OPEN), position):
            position = _skip_comment(source, position)
        else:
            break
    return min(position, high)


def _statement_end(source: str, position: int, high: int):
    """(end of the statement starting at `position`, inner span of its block or None)."""
    depth, opened, body = 0, None, None
    while position < high:
        skipped = _skip_literal(source, position)
        if skipped != position:
            position = skipped
            continue
        char = source[position]
        if char == NEWLINE and depth == 0:
            break
        if char in OPENERS:
            if char == BLOCK_OPEN and depth == 0 and opened is None:
                opened = position
            depth += 1
        elif char in CLOSERS:
            depth -= 1
            if char == BLOCK_CLOSE and depth == 0 and opened is not None and body is None:
                body = (opened + 1, position)
        position += 1
    return min(position, high), body


def _skip_literal(source: str, position: int) -> int:
    """Position after the string or block comment at `position`; unchanged if none.

    A line comment is skipped up to, not past, its line break.
    """
    if source.startswith((LINE_COMMENT, BLOCK_COMMENT_OPEN), position):
        return _skip_comment(source, position)
    quote = next((q for q in QUOTES if source.startswith(q, position)), None)
    return position if quote is None else _skip_string(source, position, quote)


def _skip_comment(source: str, position: int) -> int:
    if source.startswith(LINE_COMMENT, position):
        end = source.find(NEWLINE, position)
        return len(source) if end == -1 else end
    end = source.find(BLOCK_COMMENT_CLOSE, position + len(BLOCK_COMMENT_OPEN))
    return len(source) if end == -1 else end + len(BLOCK_COMMENT_CLOSE)


def _skip_string(source: str, position: int, quote: str) -> int:
    position += len(quote)
    while position < len(source):
        if source[position] == ESCAPE:
            position += 2
        elif source.startswith(quote, position):
            return position + len(quote)
        elif quote in INTERPOLATING and source.startswith(TEMPLATE_OPEN, position):
            position = _skip_template(source, position + len(TEMPLATE_OPEN))
        else:
            position += 1
    return len(source)


def _skip_template(source: str, position: int) -> int:
    """Position after the `}` closing a `${` template, whose code may hold strings."""
    depth = 1
    while position < len(source) and depth:
        skipped = _skip_literal(source, position)
        if skipped != position:
            position = skipped
            continue
        depth += {BLOCK_OPEN: 1, BLOCK_CLOSE: -1}.get(source[position], 0)
        position += 1
    return position
