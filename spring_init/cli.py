"""Entry point: wires concrete collaborators and maps errors to exit codes."""

import sys
from functools import partial
from pathlib import Path

from . import arguments, config, messages, summary
from .catalog import Catalog
from .defaults import initial_request
from .dependency_update import DependencyUpdater, UpdateResult
from .errors import AbortedError, SiError
from .fzf import Fzf
from .generator import Generator
from .http_client import HttpClient
from .line_input import read_line
from .metadata import Metadata, MetadataSource
from .project_choice import choose_project
from .prompter import Prompter
from .request import validate
from .wizard import Wizard

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_ABORTED = 130
LIST_LINE = "{id:<{width}}  {name}  [{group}]"


def main(argv: list[str] | None = None) -> int:
    namespace = arguments.build_parser().parse_args(argv)
    try:
        return _run(namespace)
    except AbortedError as exc:
        print(exc, file=sys.stderr)
        return EXIT_ABORTED
    except SiError as exc:
        print(f"{config.APP_NAME}: {exc}", file=sys.stderr)
        return EXIT_ERROR


def _run(namespace) -> int:
    client = HttpClient(config.SERVICE_URL)
    print(messages.FETCHING.format(url=config.SERVICE_URL), file=sys.stderr)
    metadata = MetadataSource(client).load()
    overrides = arguments.overrides(namespace)
    request = initial_request(metadata, overrides)
    if namespace.list_deps:
        _list_dependencies(metadata, request.boot_version)
        return EXIT_OK
    prompter = Prompter(Fzf(), read_line)
    build_file = None if namespace.new or namespace.yes else choose_project(Path.cwd(), prompter)
    if build_file is not None:
        return _edit_project(build_file, client, metadata, prompter)
    if not namespace.yes:
        render = partial(summary.render, metadata=metadata)
        Wizard(prompter, metadata, render).run(request, fixed=set(overrides))
    validate(request, metadata)
    print(messages.DOWNLOADING, file=sys.stderr)
    created = Generator(client, metadata).generate(request, Path.cwd(), namespace.here)
    print(messages.CREATED.format(path=created))
    if created.is_dir() and not namespace.here:
        print(messages.DONE_HINT.format(path=created.name))
    return EXIT_OK


def _edit_project(build_file, client, metadata: Metadata, prompter: Prompter) -> int:
    if build_file.tool != config.MAVEN:
        raise SiError(messages.ERR_GRADLE.format(path=build_file.path))
    print(messages.EDITING.format(path=build_file.path), file=sys.stderr)
    updater = DependencyUpdater(Catalog(client, metadata), metadata, prompter)
    _report(updater.run(build_file.path), build_file.path)
    return EXIT_OK


def _report(result: UpdateResult, path: Path) -> None:
    if not result.added and not result.removed:
        print(messages.NO_CHANGES)
        return
    print(messages.UPDATED.format(path=path))
    for template, ids in ((messages.ADDED, result.added), (messages.REMOVED, result.removed)):
        if ids:
            print(template.format(ids=messages.LIST_JOINER.join(ids)))
    note = result.note
    if note.add or note.remove:
        print(messages.BUILD_NOTE)
    for template, names in ((messages.BUILD_ADD, note.add), (messages.BUILD_REMOVE, note.remove)):
        if names:
            print(template.format(artifacts=messages.LIST_JOINER.join(names)))


def _list_dependencies(metadata: Metadata, boot_version: str) -> None:
    deps = metadata.dependencies_for(boot_version)
    width = max((len(dep.id) for dep in deps), default=0)
    for dep in deps:
        print(LIST_LINE.format(id=dep.id, width=width, name=dep.name, group=dep.group))
