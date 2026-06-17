"""Minimal utility helpers for biokg-signmapper."""

import sys
from pathlib import Path


def ensure_project_root() -> Path:
    """Return the absolute path to the project root directory.

    Heuristic: walk up from this file until pyproject.toml is found.
    Falls back to the package's parent-of-parent.
    """
    current = Path(__file__).resolve().parent
    # Try walking up
    for _ in range(6):
        if (current / "pyproject.toml").exists():
            return current
        current = current.parent
    # Fallback
    return Path(__file__).resolve().parent.parent


def check_python_version(min_major: int = 3, min_minor: int = 10) -> None:
    """Emit a warning on stderr if the running Python is older than expected."""
    if sys.version_info < (min_major, min_minor):
        print(
            f"[WARNING] Python {min_major}.{min_minor}+ recommended; "
            f"running {sys.version_info.major}.{sys.version_info.minor}",
            file=sys.stderr,
        )


def resolve_output_path(path_str: str | None, default_name: str) -> Path:
    """Return a resolved Path, defaulting to current directory with given name."""
    if path_str is None:
        return Path.cwd() / default_name
    return Path(path_str).resolve()
