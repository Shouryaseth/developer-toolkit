"""Command-line interface for developer-toolkit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from devtoolkit.json_tool import run_json
from devtoolkit.tree import render_tree


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="devtoolkit", description="Small, useful tools for developers."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    json_parser = commands.add_parser("json", help="validate, format, or minify JSON")
    json_parser.add_argument(
        "file", nargs="?", help="JSON file, or - for standard input (default)"
    )
    mode = json_parser.add_mutually_exclusive_group()
    mode.add_argument("--minify", action="store_true", help="emit compact JSON")
    mode.add_argument("--validate", action="store_true", help="validate only; do not emit JSON")
    json_parser.add_argument(
        "--indent", type=int, default=2, help="spaces per indentation level (default: 2)"
    )
    json_parser.add_argument("-o", "--output", help="write formatted JSON to this file")
    json_parser.add_argument(
        "--in-place", action="store_true", help="explicitly overwrite the input file"
    )

    tree_parser = commands.add_parser("tree", help="display a directory tree")
    tree_parser.add_argument(
        "path", nargs="?", default=".", help="directory to display (default: current directory)"
    )
    tree_parser.add_argument(
        "--max-depth", type=int, help="maximum child depth; zero shows only the root"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, dispatch a command, and return its exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "json":
        return run_json(
            args.file,
            minify=args.minify,
            indent=args.indent,
            validate_only=args.validate,
            output=args.output,
            in_place=args.in_place,
        )

    try:
        if args.max_depth is not None and args.max_depth < 0:
            parser.error("--max-depth must be zero or greater")
        print(render_tree(Path(args.path), args.max_depth))
    except (OSError, ValueError) as error:
        print(f"devtoolkit: {error}", file=sys.stderr)
        return 2
    return 0
