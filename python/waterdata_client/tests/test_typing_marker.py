"""Checks for the installed WaterData client's typing metadata."""

from importlib.resources import files


def test_waterdata_client_has_inline_typing_marker():
    """Type checkers need the PEP 561 marker in the installed package."""
    marker = files("hydrotools.waterdata_client").joinpath("py.typed")
    assert marker.is_file()
