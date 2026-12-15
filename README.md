# Developer Toolkit

Developer Toolkit is a small, dependency-free Python command-line application for two everyday tasks: working with JSON and inspecting repository contents. It runs on Python 3.10 or newer.

## Install

Install from a checkout:

```console
python -m pip install .
```

The installed command is `devtoolkit`. The same CLI is available through Python's module runner:

```console
python -m devtoolkit --help
```

## JSON

Pretty-print a file to the terminal (the input file is left unchanged):

```console
devtoolkit json data.json
```

Validate without producing formatted output:

```console
devtoolkit json --validate data.json
```

Read JSON from standard input and choose the indentation width:

```console
devtoolkit json --indent 4 < data.json
```

Minify to standard output, or write the result to a different file:

```console
devtoolkit json --minify data.json
devtoolkit json data.json --output compact.json
```

Input files are never overwritten by default. To explicitly replace a file with its formatted version, use:

```console
devtoolkit json data.json --in-place
```

Malformed input reports its line and column. The JSON command exits with status 2 for invalid input or file errors.

## Repository tree

Show the current directory or specify a directory:

```console
devtoolkit tree
devtoolkit tree ./src --max-depth 2
```

The tree skips `.git`, Python environments and bytecode, `node_modules`, and common tool cache directories. Depth zero shows only the selected root; depth one includes its immediate children.

## Development

The project uses only the Python standard library at runtime. To install it in editable mode and run the test suite:

```console
python -m pip install -e .
python -m unittest discover -s tests -v
```

GitHub Actions runs the same tests on Python 3.10 through 3.13 for pushes and pull requests.
