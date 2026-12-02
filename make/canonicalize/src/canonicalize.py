from __future__ import annotations

__all__: list[str] = ["main", "parse_args", "run"]

import argparse
import logging
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

import tomli_w
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

if TYPE_CHECKING:
    import io
    from collections import abc


SELECT: Final[tuple[str, ...]] = (
    "ANN001",
    "ANN002",
    "ANN003",
    "F",
    "I",
    "PLE0604",
    "PLE0605",
    "RUF022",
    "RUF068",
    "TC",
    "UP035",
)


def file_project(data: dict[str, Any], /) -> dict[str, Any]:
    name: str
    name = canonicalize_name(data["name"])
    data.setdefault("dependencies", [])
    data["dependencies"] = list(
        map(file_project_dependency, data["dependencies"])
    )
    data["name"] = name
    data["urls"]["Download"] = f"https://pypi.org/project/{name}/#files"
    data["urls"]["Index"] = f"https://pypi.org/project/{name}/"
    data["urls"]["Source"] = f"https://github.com/johannes-programming/{name}/"
    data["urls"]["Website"] = f"https://{name}.johannes-programming.online/"
    if not isinstance(data["readme"], dict):
        data["readme"] = dict(file=data["readme"])
    if "file" not in data["readme"]:
        data["readme"]["file"] = "README.rst"
    if "content-type" not in data["readme"]:
        data["readme"]["content-type"] = "text/x-rst"
    return data


def file_project_dependency(dependency: str) -> str:
    req: Requirement
    req = Requirement(dependency)
    req.name = canonicalize_name(req.name)
    return str(req)


def file_tool_ruff(data: dict[str, Any], /) -> dict[str, Any]:
    data["line-length"] = 79
    data["indent-width"] = 4
    data.setdefault("format", dict())
    data["format"]["indent-style"] = "space"
    data.setdefault("lint", dict())
    data["lint"].setdefault("select", list())
    data["lint"]["select"] = list(
        sorted(set(data["lint"]["select"]) | set(SELECT))
    )
    return data


def main(args: abc.Iterable[str] | None = None) -> int:
    space: argparse.Namespace
    try:
        space = parse_args(args)
        run(*space.targets)
    except SystemExit as exit:
        if isinstance(exit.code, int):
            return int(exit.code)
        else:
            return int(bool(exit.code))
    except BaseException as exc:
        logging.exception(exc)
        return 1
    else:
        return 0


def parse_args(args: abc.Iterable[str] | None = None) -> argparse.Namespace:
    parser: argparse.ArgumentParser
    parser = argparse.ArgumentParser(
        description="Canonicalize project.",
        fromfile_prefix_chars="@",
        prog="canonicalize",
    )
    parser.add_argument("targets", nargs="*", type=Path)
    return parser.parse_args(args)


def run(*targets: Path) -> None:
    target: Path
    for target in targets:
        run_target(target)


def run_target(pyproject: Path, /) -> None:
    data: dict[str, Any]
    instream: io.BufferedReader
    outstream: io.BufferedWriter
    with open(pyproject, "rb") as instream:
        data = tomllib.load(instream)
    data["project"] = file_project(data["project"])
    data["tool"]["ruff"] = file_tool_ruff(data["tool"]["ruff"])
    with open(pyproject, "wb") as outstream:
        tomli_w.dump(data, outstream)


if __name__ == "__main__":
    sys.exit(main())
