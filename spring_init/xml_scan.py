"""Position-aware XML element scanner.

ElementTree drops comments and formatting, so editing a pom with it would
rewrite the whole file. This scanner only records where each element starts
and ends, so edits can splice the original text. Comments are blanked out
first (same length), which keeps commented-out elements from being matched.
"""

import re
from dataclasses import dataclass, field

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_TAG = re.compile(r"<(/?)([A-Za-z_][\w.\-:]*)[^<>]*?(/?)>")
_BLANK = " "


@dataclass
class Element:
    tag: str
    start: int
    inner_start: int
    inner_end: int = -1
    end: int = -1
    children: list["Element"] = field(default_factory=list)

    def child(self, tag: str) -> "Element | None":
        return next((c for c in self.children if c.tag == tag), None)

    def all_children(self, tag: str) -> list["Element"]:
        return [c for c in self.children if c.tag == tag]

    def path(self, *tags: str) -> "Element | None":
        node = self
        for tag in tags:
            node = node.child(tag) if node else None
        return node

    def descendants(self, tag: str) -> list["Element"]:
        found = []
        for child in self.children:
            if child.tag == tag:
                found.append(child)
            found.extend(child.descendants(tag))
        return found


def text_of(element: "Element | None", source: str) -> str:
    if element is None:
        return ""
    return source[element.inner_start:element.inner_end].strip()


def parse(source: str) -> Element:
    """Return a synthetic document node whose children are the top-level elements."""
    masked = _COMMENT.sub(lambda m: _BLANK * len(m.group()), source)
    document = Element("", 0, 0, len(source), len(source))
    stack = [document]
    for match in _TAG.finditer(masked):
        closing, tag, self_closing = match.groups()
        if closing:
            _close(stack, tag, match)
        elif self_closing:
            stack[-1].children.append(
                Element(tag, match.start(), match.end(), match.end(), match.end()))
        else:
            element = Element(tag, match.start(), match.end())
            stack[-1].children.append(element)
            stack.append(element)
    return document


def _close(stack: list[Element], tag: str, match: re.Match) -> None:
    # Unbalanced closers are ignored rather than corrupting the open elements.
    if len(stack) > 1 and stack[-1].tag == tag:
        element = stack.pop()
        element.inner_end, element.end = match.start(), match.end()
