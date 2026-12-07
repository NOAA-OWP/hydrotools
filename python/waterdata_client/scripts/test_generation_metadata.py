"""Generated modules should change only when their contents change."""

from datetime import datetime, UTC
from pathlib import Path

import pytest
from click.testing import CliRunner

import build_clients
import build_constants
import build_request_models

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


@pytest.mark.parametrize(
    ("module", "command", "output_name", "generated_names"),
    [
        (
            build_clients, build_clients.write_clients_module, "clients",
            ("__init__.py", "daily.py"),
        ),
        (
            build_request_models, build_request_models.write_request_models_module,
            "request_models", ("__init__.py", "daily.py"),
        ),
        (
            build_constants, build_constants.write_constants_module, "constants.py",
            ("",),
        ),
    ],
)
def test_metadata_only_changes_preserve_files(
    monkeypatch, tmp_path, module, command, output_name, generated_names,
):
    output = tmp_path / output_name
    schema = {
        "info": {"version": "1"},
        "paths": {"/collections/daily/items": {"get": {}}},
    }

    class Clock:
        day = 1

        @classmethod
        def now(cls, tz):
            assert tz is UTC
            return datetime(2026, 1, cls.day, tzinfo=tz)

    monkeypatch.setattr(module, "datetime", Clock)
    monkeypatch.setattr(module, "get_schema", lambda: schema)

    runner = CliRunner()
    args = [str(TEMPLATES), "--output", str(output)]
    result = runner.invoke(command, args)
    assert result.exit_code == 0, result.exception

    paths = [output / name for name in generated_names]
    snapshots = [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths]

    Clock.day = 2
    schema["info"]["version"] = "2"
    result = runner.invoke(command, [*args, "--overwrite"])
    assert result.exit_code == 0, result.exception
    assert [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths] == snapshots

    schema["paths"]["/collections/peaks/items"] = {"get": {}}
    result = runner.invoke(command, [*args, "--overwrite"])
    assert result.exit_code == 0, result.exception
    if output.is_dir():
        assert (output / "peaks.py").exists()
        if module is build_clients:
            assert "PeaksClient" in (output / "__init__.py").read_text()
    else:
        assert "PEAKS" in output.read_text()
