"""Write generated modules without changing unchanged output."""

from pathlib import Path


_HEADER_START = '# AUTO-GENERATED FILE. DO NOT EDIT MANUALLY.\n"""'
_METADATA_PREFIXES = (
    "Package version: ",
    "Generation script: ",
    "Generated: ",
    "JSON Schema source: ",
    "JSON Schema version: ",
    "OpenAPI version: ",
)


def _without_generation_metadata(content: str) -> str:
    """Ignore only the provenance lines in the generated module docstring."""
    if not content.startswith(_HEADER_START):
        return content

    docstring, closing, body = content[len(_HEADER_START):].partition('"""')
    if not closing:
        return content

    docstring = "".join(
        line
        for line in docstring.splitlines(keepends=True)
        if not line.startswith(_METADATA_PREFIXES)
    )
    return _HEADER_START + docstring + closing + body


def write_if_changed(path: Path, content: str) -> None:
    """Leave existing bytes and modification time alone for metadata-only changes."""
    try:
        previous = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        pass
    else:
        if _without_generation_metadata(previous) == _without_generation_metadata(
            content
        ):
            return

    path.write_text(content, encoding="utf-8")
