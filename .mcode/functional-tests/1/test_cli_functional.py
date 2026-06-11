"""Functional tests for the lethimcook CLI entry point (cli.py).

Three execution branches are tested:
  1. No args  -> prints help, exits 1
  2. Valid query -> prints conversion result, exits 0
  3. Invalid query -> prints error to stderr, exits 1

All three existed in the origin (main branch) cli.py and are origin_and_target.
"""

import os
import subprocess

import pytest

REPO_DIR = "/l2l/workspace/lethimcook-onboarding"
PYTHON = "python3.13"

# Ensure /l2l/.local/bin is on PATH so the installed lethimcook package is found
_env = dict(os.environ)
_env["PATH"] = "/l2l/.local/bin:" + _env.get("PATH", "/usr/local/bin:/usr/bin:/bin")


def run_cli(*args) -> subprocess.CompletedProcess:
    """Invoke cli.py via python3.13 and capture output."""
    return subprocess.run(
        [PYTHON, "cli.py", *args],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
        timeout=30,
        env=_env,
    )


class TestCliNoArgs:
    """CLI invoked with no arguments — prints help text, exits 1."""

    def test_no_args_exits_1(self):
        result = run_cli()
        assert result.returncode == 1

    def test_no_args_prints_help_text(self):
        result = run_cli()
        combined = result.stdout + result.stderr
        assert "LetHimCook" in combined or "Usage" in combined


class TestCliValidQuery:
    """CLI with a valid natural-language conversion query."""

    def test_cups_to_ml_exits_0(self):
        result = run_cli("2 cups to ml")
        assert result.returncode == 0

    def test_cups_to_ml_output_contains_473(self):
        result = run_cli("2 cups to ml")
        assert "473" in result.stdout

    def test_pounds_to_grams_output(self):
        result = run_cli("1 pound to grams")
        assert result.returncode == 0
        assert "453" in result.stdout

    def test_temperature_conversion_output(self):
        result = run_cli("32 fahrenheit to celsius")
        assert result.returncode == 0
        assert "0.00" in result.stdout or "0" in result.stdout


class TestCliInvalidQuery:
    """CLI with an invalid / unparseable query — prints error, exits 1."""

    def test_gibberish_exits_1(self):
        result = run_cli("gibberish")
        assert result.returncode == 1

    def test_gibberish_prints_error_to_stderr(self):
        result = run_cli("gibberish")
        assert "Error" in result.stderr or "error" in result.stderr.lower()
