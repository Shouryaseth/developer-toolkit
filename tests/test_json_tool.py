"""Tests for JSON transformations and safe file handling."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from devtoolkit.cli import main
from devtoolkit.json_tool import run_json, transform_json


class TransformJsonTests(unittest.TestCase):
    def test_pretty_prints_with_configured_indentation(self) -> None:
        self.assertEqual(transform_json('{"a":1}', indent=4), '{\n    "a": 1\n}')

    def test_minifies_json_and_escapes_non_ascii_text(self) -> None:
        self.assertEqual(
            transform_json('{"name": "café", "n": 2}', minify=True),
            '{"name":"caf\\u00e9","n":2}',
        )

    def test_rejects_invalid_json(self) -> None:
        with self.assertRaises(json.JSONDecodeError):
            transform_json('{\n"a": }')

    def test_rejects_nonstandard_nan_constant(self) -> None:
        with self.assertRaises(json.JSONDecodeError) as context:
            transform_json('{\n  "value": NaN}')
        self.assertEqual(context.exception.lineno, 2)


class RunJsonTests(unittest.TestCase):
    def test_cli_json_command_reads_standard_input(self) -> None:
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO('[1, 2]')), patch("sys.stdout", output):
            status = main(["json", "--minify"])
        self.assertEqual(status, 0)
        self.assertEqual(output.getvalue(), "[1,2]\n")

    def test_reads_stdin_and_formats(self) -> None:
        output = io.StringIO()
        status = run_json(None, stdin=io.StringIO('{"x":1}'), stdout=output)
        self.assertEqual(status, 0)
        self.assertEqual(output.getvalue(), '{\n  "x": 1\n}\n')

    def test_validate_only_reports_success(self) -> None:
        output = io.StringIO()
        status = run_json(None, validate_only=True, stdin=io.StringIO('true'), stdout=output)
        self.assertEqual(status, 0)
        self.assertIn("Valid JSON from stdin", output.getvalue())

    def test_invalid_json_reports_line_and_column(self) -> None:
        stderr = io.StringIO()
        with patch("sys.stderr", stderr):
            status = run_json(None, stdin=io.StringIO('{\n  "x": }'))
        self.assertEqual(status, 2)
        self.assertRegex(stderr.getvalue(), r"line 2, column \d+")

    def test_does_not_overwrite_input_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "data.json"
            source.write_text('{"a":1}', encoding="utf-8")
            status = run_json(str(source), stdout=io.StringIO())
            self.assertEqual(status, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), '{"a":1}')

    def test_output_file_does_not_change_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "data.json"
            target = Path(directory) / "pretty.json"
            source.write_text('{"a":1}', encoding="utf-8")
            status = run_json(str(source), output=str(target))
            self.assertEqual(status, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), '{"a":1}')
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"a": 1})

    def test_in_place_requires_explicit_flag(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "data.json"
            source.write_text('{"a":1}', encoding="utf-8")
            status = run_json(str(source), in_place=True)
            self.assertEqual(status, 0)
            self.assertIn("\n", source.read_text(encoding="utf-8"))

    def test_rejects_output_path_equal_to_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "data.json"
            source.write_text('{"a":1}', encoding="utf-8")
            stderr = io.StringIO()
            with patch("sys.stderr", stderr):
                status = run_json(str(source), output=str(source), stdout=io.StringIO())
            self.assertEqual(status, 2)
            self.assertEqual(source.read_text(encoding="utf-8"), '{"a":1}')

    def test_rejects_negative_indent(self) -> None:
        stderr = io.StringIO()
        with patch("sys.stderr", stderr):
            status = run_json(None, indent=-1)
        self.assertEqual(status, 2)


if __name__ == "__main__":
    unittest.main()
