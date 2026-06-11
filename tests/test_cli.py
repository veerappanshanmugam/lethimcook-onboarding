"""Tests for the CLI entry point."""

import sys

import pytest

from cli import main


class TestCliNoArgs:
    """Test the CLI when no arguments are provided."""

    def test_no_args_prints_help_and_exits(self, capsys, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["cli"])
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "LetHimCook" in captured.out or "Usage" in captured.out


class TestCliValidQuery:
    """Test the CLI with a valid conversion query."""

    def test_valid_query_prints_result(self, capsys, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["cli", "2 cups to ml"])
        main()
        captured = capsys.readouterr()
        assert "473" in captured.out


class TestCliInvalidQuery:
    """Test the CLI with an invalid/unparseable query."""

    def test_invalid_query_prints_error_and_exits(self, capsys, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["cli", "gibberish"])
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Error" in captured.err or len(captured.err) > 0
