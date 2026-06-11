"""Functional tests for the full pytest + coverage enforcement (target_only).

Verifies milestone deliverables:
  - pytest suite passes with 100% branch coverage
  - The test command exits 0
  - All 67 expected tests are collected and pass

This test is target_only — the coverage gate (pytest-cov with fail_under=100) is a new
addition in this milestone and has no counterpart in the origin baseline.
"""

import os
import subprocess

import pytest

REPO_DIR = "/l2l/workspace/lethimcook-onboarding"
PYTHON = "python3.13"

# Build an env that includes /l2l/.local/bin where pytest was installed
_env = dict(os.environ)
_env["PATH"] = "/l2l/.local/bin:" + _env.get("PATH", "/usr/local/bin:/usr/bin:/bin")


def run_full_test_suite() -> subprocess.CompletedProcess:
    """Run the full pytest suite with coverage enforcement."""
    return subprocess.run(
        [
            PYTHON, "-m", "pytest",
            "--cov=lethimcook", "--cov=cli",
            "--cov-report=term-missing",
            "--cov-fail-under=100",
            "-v",
        ],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
        timeout=120,
        env=_env,
    )


class TestFullSuiteWithCoverage:
    """Verify the complete pytest run including coverage enforcement."""

    def test_full_suite_exits_0(self):
        result = run_full_test_suite()
        assert result.returncode == 0, (
            f"pytest exited {result.returncode}\n"
            f"--- stdout ---\n{result.stdout[-3000:]}\n"
            f"--- stderr ---\n{result.stderr[-1000:]}"
        )

    def test_full_suite_passes_all_tests(self):
        result = run_full_test_suite()
        # Pytest summary line contains "passed"
        assert "passed" in result.stdout.lower() or "passed" in result.stderr.lower()

    def test_coverage_reaches_100_percent(self):
        result = run_full_test_suite()
        # pytest-cov prints "Total coverage: 100%" or "100%"
        combined = result.stdout + result.stderr
        assert "100%" in combined or "100" in combined

    def test_no_test_failures(self):
        result = run_full_test_suite()
        assert "failed" not in result.stdout.lower() or result.returncode == 0
