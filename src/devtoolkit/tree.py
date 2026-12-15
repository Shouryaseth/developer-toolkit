"""Render readable directory trees while skipping generated directories."""

from __future__ import annotations

from pathlib import Path

IGNORED_DIRECTORIES = {
    ".git",
    ".hg",
    ".svn",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".nox",
    ".cache",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
}


def render_tree(root: Path, max_depth: int | None = None) -> str:
    """Return a tree view rooted at *root*; root children are depth one."""
    if max_depth is not None and max_depth < 0:
        raise ValueError("maximum depth must be zero or greater")
    if not root.exists():
        raise FileNotFoundError(root)
    if not root.is_dir():
        raise NotADirectoryError(root)

    lines = [root.name or str(root)]

    def visit(directory: Path, prefix: str, depth: int) -> None:
        if max_depth is not None and depth >= max_depth:
            return
        entries = sorted(
            (
                item
                for item in directory.iterdir()
                if not (item.is_dir() and item.name in IGNORED_DIRECTORIES)
            ),
            key=lambda item: (not item.is_dir(), item.name.casefold()),
        )
        for index, item in enumerate(entries):
            last = index == len(entries) - 1
            connector = "\\--" if last else "|--"
            lines.append(f"{prefix}{connector} {item.name}")
            if item.is_dir() and not item.is_symlink():
                visit(item, prefix + ("    " if last else "|   "), depth + 1)

    visit(root, "", 0)
    return "\n".join(lines)
