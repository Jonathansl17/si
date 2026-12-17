"""Keys that identify Gradle statements in either DSL, so scripts can be diffed.

Each function takes a statement's text and returns its key, or None when the
statement is not of that kind (or is written in a way `si` does not read).
"""

import re

_QUOTED = r"""["']([^"']+)["']"""
_DEPENDENCY = re.compile(
    rf"""^(\w+)\s*\(?\s*(?:(?:enforced)?[pP]latform\s*\(\s*)?["']([^"':]+):([^"':$]+)""")
_DEPENDENCY_MAP = re.compile(
    rf"""^(\w+)\s*\(?\s*group\s*[:=]\s*{_QUOTED}\s*,\s*name\s*[:=]\s*{_QUOTED}""")
_BOM = re.compile(r"""^mavenBom\s*\(?\s*["']([^"':]+):([^"':$]+)""")
_PLUGIN_ID = re.compile(rf"^id\s*\(?\s*{_QUOTED}")
_PLUGIN_KOTLIN = re.compile(r'^kotlin\s*\(\s*"([^"]+)"')
_PLUGIN_CORE = re.compile(r"^`?([\w-]+)`?$")
_VERSION = re.compile(rf"\bversion\s*\(?\s*{_QUOTED}")
_PROPERTY_SET = re.compile(rf"^set\s*\(\s*{_QUOTED}")
_PROPERTY_ASSIGN = re.compile(r"^(\w+)\s*=")
_PROPERTY_EXTRA = re.compile(r'^extra\s*\[\s*"([^"]+)"\s*\]\s*=')
_PROPERTY_EXT_DOT = re.compile(r"^ext\.(\w+)\s*=")
KOTLIN_PLUGIN_PREFIX = "org.jetbrains.kotlin."


def dependency_key(text: str) -> tuple[str, str, str] | None:
    """(configuration, groupId, artifactId)."""
    match = _DEPENDENCY.match(text) or _DEPENDENCY_MAP.match(text)
    return match.groups() if match else None


def bom_key(text: str) -> tuple[str, str] | None:
    match = _BOM.match(text)
    return match.groups() if match else None


def plugin_key(text: str) -> str | None:
    """Plugin id; `kotlin("jvm")` is the Kotlin DSL shorthand of org.jetbrains.kotlin.jvm."""
    if match := _PLUGIN_ID.match(text):
        return match.group(1)
    if match := _PLUGIN_KOTLIN.match(text):
        return KOTLIN_PLUGIN_PREFIX + match.group(1)
    match = _PLUGIN_CORE.match(text)
    return match.group(1) if match else None


def plugin_version(text: str) -> str:
    match = _VERSION.search(text)
    return match.group(1) if match else ""


def property_key(text: str, nested: bool) -> str | None:
    """Name of an extra property: inside an `ext { }` block when `nested`, else top level."""
    patterns = (_PROPERTY_SET, _PROPERTY_ASSIGN) if nested else (_PROPERTY_EXTRA, _PROPERTY_EXT_DOT)
    match = next((m for p in patterns if (m := p.match(text))), None)
    return match.group(1) if match else None
