"""Shared test infrastructure constants for lethimcook functional tests."""
import os

REPO_DIR = "/l2l/workspace/lethimcook-onboarding"
PYTHON = "python3.13"

# Ensure /l2l/.local/bin is on PATH so the installed lethimcook package is found
_env = dict(os.environ)
_env["PATH"] = "/l2l/.local/bin:" + _env.get("PATH", "/usr/local/bin:/usr/bin:/bin")
