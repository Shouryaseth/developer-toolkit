"""Read, validate, pretty-print, and minify JSON documents."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TextIO


def transform_json(
    text: str, *, minify: bool = False, indent: int = 2
) -> str:
    """Parse JSON text and return a normalized representation."""

    def reject_nonstandard_constant(constant: str) -> None:
        """Reject Python's non-standard NaN and Infinity JSON extensions."""
        in_string = False
        escaped = False
        position = 0
        while position < len(text):
            character = text[position]
            if in_string:
                if escaped:
                    escaped = False
                elif character == "\\":
                    escaped = True
                elif character == '"':
                    in_string = False
            elif character == '"':
                in_string = True
            elif text.startswith(constant, position):
                break
            position += 1
        raise json.JSONDecodeError(
            f"Invalid JSON constant {constant!r}", text, position
        )

    value = json.loads(text, parse_constant=reject_nonstandard_constant)
    if minify:
        return json.dumps(value, separators=(",", ":"))
    return json.dumps(value, indent=indent)


def run_json(
    source: str | None,
    *,
    minify: bool = False,
    indent: int = 2,
    validate_only: bool = False,
    output: str | None = None,
    in_place: bool = False,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> int:
    """Run the JSON command; return a process-style status code."""
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    source_path = Path(source) if source and source != "-" else None

    if indent < 0:
        print("devtoolkit: indentation must be zero or greater", file=sys.stderr)
        return 2
    if output and in_place:
        print("devtoolkit: --output and --in-place cannot be combined", file=sys.stderr)
        return 2
    if in_place and source_path is None:
        print("devtoolkit: --in-place requires a JSON file", file=sys.stderr)
        return 2
    if validate_only and (output or in_place):
        print("devtoolkit: --validate cannot be combined with output options", file=sys.stderr)
        return 2

    try:
        text = source_path.read_text(encoding="utf-8") if source_path else stdin.read()
        result = transform_json(text, minify=minify, indent=indent)
    except json.JSONDecodeError as error:
        location = f"line {error.lineno}, column {error.colno}"
        print(f"devtoolkit: invalid JSON at {location}: {error.msg}", file=sys.stderr)
        return 2
    except (OSError, UnicodeError) as error:
        print(f"devtoolkit: {error}", file=sys.stderr)
        return 2

    if validate_only:
        print(f"Valid JSON: {source_path}" if source_path else "Valid JSON from stdin", file=stdout)
        return 0

    destination: Path | None = Path(output) if output else source_path if in_place else None
    if destination is not None:
        if source_path is not None and not in_place:
            try:
                same_path = destination.resolve() == source_path.resolve()
                same_file = destination.exists() and source_path.exists() and destination.samefile(source_path)
            except (OSError, RuntimeError) as error:
                print(f"devtoolkit: cannot compare input and output paths: {error}", file=sys.stderr)
                return 2
            if same_path or same_file:
                print(
                    "devtoolkit: output matches input; use --in-place to overwrite explicitly",
                    file=sys.stderr,
                )
                return 2
        try:
            destination.write_text(result + "\n", encoding="utf-8")
        except OSError as error:
            print(f"devtoolkit: {error}", file=sys.stderr)
            return 2
    else:
        print(result, file=stdout)
    return 0
