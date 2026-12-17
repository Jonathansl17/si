"""Decides which build file entries change when the dependency selection changes.

Initializr renders two reference builds (pom.xml or build.gradle[.kts]), one
for the dependencies the project had and one for the new selection. What
only the new one has is added, what only the old one has is removed, so
companions (test starters, BOM imports, their version properties) follow the
dependency that brought them. Entries
the project already lacks or already has are left alone, and anything the
user added by hand never appears in a reference build, so it is never touched.
"""

from dataclasses import dataclass



@dataclass(frozen=True)
class SectionChange:
    """Entry keys of one pom section, in file order.

    `add` keys come from the `after` reference pom, `remove` keys from the project.
    """
    path: tuple[str, ...]
    add: list
    remove: list


@dataclass(frozen=True)
class BuildNote:
    """Build pieces the user must edit by hand: <build> artifacts, or Gradle blocks."""
    add: list[str]
    remove: list[str]


def plan(before, after, project) -> list[SectionChange]:
    """Changes per section; the three builds are all Pom or all GradleBuild."""
    changes = []
    for path in project.sections():
        old, new, current = before.entries(path), after.entries(path), project.entries(path)
        add_keys, remove_keys = diff(old.keys(), new.keys(), current.keys())
        changes.append(SectionChange(path, [k for k in new if k in add_keys],
                                     [k for k in current if k in remove_keys]))
    return changes


def build_note(before, after, project) -> BuildNote:
    add, remove = diff(before.build_artifacts(), after.build_artifacts(),
                       project.build_artifacts())
    return BuildNote(sorted(add), sorted(remove))


def diff(old, new, current) -> tuple[set, set]:
    """(keys to add, keys to remove) given reference key sets and the project's."""
    old, new, current = set(old), set(new), set(current)
    return (new - old) - current, (old - new) & current
