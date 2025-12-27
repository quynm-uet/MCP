"""Code cleanup steps applied before running pre-commit."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class StripResult:
    """Summary of stripping operation."""

    files_scanned: int
    files_modified: int
    lines_removed: int


class StripError(RuntimeError):
    """Raised when stripping fails."""


@dataclass(frozen=True)
class RewriteResult:
    """Summary of rewrite operation."""

    files_scanned: int
    files_modified: int
    mcp_core_import_lines_removed: int
    mcp_tools_library_from_rewritten: int
    toloka_tool_import_injected: int


_TOLOKA_TOOL_IMPORT_LINE = (
    "from ms_toloka_servers.utils.sandbox_tools_system import InMemoryDatabase, Tool, "
    "get_schema_without_refs, get_typesense",
    "from ms_toloka_servers.utils.typesense_helpers import TypesenseIndex"
)


def _compute_insertion_index(lines: list[str]) -> int:
    """
    Compute where to inject an import:
    - after shebang/encoding header
    - after module docstring (if present)
    - after any `from __future__ import ...` lines
    """
    i = 0
    n = len(lines)

    # Shebang
    if i < n and lines[i].startswith("#!"):
        i += 1

    # Encoding header (PEP 263) usually in first or second line
    if i < n and re.match(r"^#.*coding[:=]\s*[-\w.]+", lines[i]):
        i += 1
    elif i + 1 < n and re.match(r"^#.*coding[:=]\s*[-\w.]+", lines[i + 1]):
        i += 2

    # Skip blank/comment lines before possible docstring
    j = i
    while j < n and (lines[j].strip() == "" or lines[j].lstrip().startswith("#")):
        j += 1

    # Module docstring
    if j < n:
        stripped = lines[j].lstrip()
        if stripped.startswith('"""') or stripped.startswith("'''"):
            quote = '"""' if stripped.startswith('"""') else "'''"
            # Single-line docstring
            if stripped.count(quote) >= 2 and stripped.strip().endswith(quote):
                j += 1
            else:
                j += 1
                while j < n and quote not in lines[j]:
                    j += 1
                if j < n:
                    j += 1
            i = j

    # __future__ imports
    while i < n and lines[i].lstrip().startswith("from __future__ import"):
        i += 1

    return i


def rewrite_destination_python_files(root: Path) -> RewriteResult:
    """
    Apply pre-pre-commit rewrites to `*.py` files under `root`.

    - Remove lines starting with `from mcp_core import`
    - Rewrite `from mcp_tools_library...` -> `from ms_toloka_servers.toolslib...`
    - Inject `from ms_toloka_servers.utils.sandbox_tools_system import InMemoryDatabase, Tool`
      into tool modules (under a `tools/` directory) if they reference Tool/InMemoryDatabase
      and don't already have that import.
    """
    if not root.exists():
        raise StripError(f"Destination folder not found: {root}")
    if not root.is_dir():
        raise StripError(f"Destination is not a directory: {root}")

    files_scanned = 0
    files_modified = 0
    removed_total = 0
    rewritten_total = 0
    injected_total = 0

    tool_token_re = re.compile(r"\b(Tool|InMemoryDatabase)\b")
    mcp_core_from_re = re.compile(r"^from\s+mcp_core(\.|(\s))")

    for path in root.rglob("*.py"):
        if not path.is_file():
            continue

        files_scanned += 1
        try:
            original = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            raise StripError(f"Failed to read {path} as utf-8") from e

        lines = original.splitlines(keepends=True)
        new_lines: list[str] = []

        removed_here = 0
        rewritten_here = 0

        for line in lines:
            lstripped = line.lstrip()

            if mcp_core_from_re.match(lstripped) is not None:
                removed_here += 1
                continue

            if lstripped.startswith("from mcp_tools_library"):
                leading_ws = line[: len(line) - len(lstripped)]
                rest = lstripped[len("from mcp_tools_library"):]
                new_lines.append(f"{leading_ws}from ms_toloka_servers.toolslib{rest}")
                rewritten_here += 1
                continue

            new_lines.append(line)

        updated_text = "".join(new_lines)

        injected_here = 0
        is_tool_module = "tools" in path.parts
        already_has_toloka_import = any(
            ln.lstrip().startswith(_TOLOKA_TOOL_IMPORT_LINE) for ln in new_lines
        )
        needs_tool_import = bool(tool_token_re.search(updated_text))

        if is_tool_module and needs_tool_import and not already_has_toloka_import:
            insert_at = _compute_insertion_index(new_lines)
            line_ending = "\n"
            # Preserve line ending style where possible
            for ln in new_lines:
                if ln.endswith("\r\n"):
                    line_ending = "\r\n"
                    break
                if ln.endswith("\n"):
                    line_ending = "\n"
            # Insert in stable order at the same index (reverse insert so final order matches tuple).
            for import_line in reversed(_TOLOKA_TOOL_IMPORT_LINE):
                new_lines.insert(insert_at, import_line + line_ending)
            updated_text = "".join(new_lines)
            injected_here = len(_TOLOKA_TOOL_IMPORT_LINE)

        if removed_here == 0 and rewritten_here == 0 and injected_here == 0:
            continue

        path.write_text(updated_text, encoding="utf-8")

        files_modified += 1
        removed_total += removed_here
        rewritten_total += rewritten_here
        injected_total += injected_here

    return RewriteResult(
        files_scanned=files_scanned,
        files_modified=files_modified,
        mcp_core_import_lines_removed=removed_total,
        mcp_tools_library_from_rewritten=rewritten_total,
        toloka_tool_import_injected=injected_total,
    )


def strip_mcp_core_import_lines(root: Path) -> StripResult:
    """
    Remove all import lines starting with `from mcp_core` from `*.py` files under `root`.

    "Starting with" is interpreted as `re.match(r"^from\\s+mcp_core(\\.|\\s)", line.lstrip())`.
    """
    if not root.exists():
        raise StripError(f"Destination folder not found: {root}")
    if not root.is_dir():
        raise StripError(f"Destination is not a directory: {root}")

    files_scanned = 0
    files_modified = 0
    lines_removed = 0

    for path in root.rglob("*.py"):
        if not path.is_file():
            continue
        files_scanned += 1

        try:
            original = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            raise StripError(f"Failed to read {path} as utf-8") from e

        kept_lines: list[str] = []
        removed_here = 0

        # Keep line endings stable.
        mcp_core_from_re = re.compile(r"^from\s+mcp_core(\.|(\s))")
        for line in original.splitlines(keepends=True):
            if mcp_core_from_re.match(line.lstrip()) is not None:
                removed_here += 1
                continue
            kept_lines.append(line)

        if removed_here == 0:
            continue

        updated = "".join(kept_lines)
        path.write_text(updated, encoding="utf-8")

        files_modified += 1
        lines_removed += removed_here

    return StripResult(
        files_scanned=files_scanned,
        files_modified=files_modified,
        lines_removed=lines_removed,
    )
