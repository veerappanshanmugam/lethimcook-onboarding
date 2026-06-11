"""Functional tests for the lethimcook library API.

Tests the public interface:  convert(), convert_natural(), scale_recipe(), Recipe, Ingredient.
These are all origin_and_target behaviors — they existed on the `main` branch and must be
preserved in the modernized milestone branch.
"""

import os
import subprocess
import sys

import pytest

REPO_DIR = "/l2l/workspace/lethimcook-onboarding"
PYTHON = "python3.13"

# Ensure /l2l/.local/bin is on PATH so the installed lethimcook package is found
_env = dict(os.environ)
_env["PATH"] = "/l2l/.local/bin:" + _env.get("PATH", "/usr/local/bin:/usr/bin:/bin")


def run_python(code: str) -> subprocess.CompletedProcess:
    """Run a Python snippet and capture stdout/stderr."""
    return subprocess.run(
        [PYTHON, "-c", code],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
        timeout=30,
        env=_env,
    )


class TestLibraryImports:
    """Verify all public symbols are importable from lethimcook."""

    def test_import_all_public_symbols(self):
        result = run_python(
            "from lethimcook import convert, convert_natural, scale_recipe, Recipe, Ingredient; "
            "print('ok')"
        )
        assert result.returncode == 0
        assert "ok" in result.stdout


class TestConvert:
    """Test the convert() function — happy path and error cases."""

    def test_cups_to_ml(self):
        result = run_python(
            "from lethimcook import convert; "
            "v = convert(2, 'cups', 'ml'); "
            "assert abs(v - 473.176) < 0.01, f'got {v}'; "
            "print(v)"
        )
        assert result.returncode == 0, result.stderr
        value = float(result.stdout.strip())
        assert abs(value - 473.176) < 0.01

    def test_pounds_to_grams(self):
        result = run_python(
            "from lethimcook import convert; "
            "v = convert(1, 'pound', 'g'); "
            "assert abs(v - 453.592) < 0.01, f'got {v}'; "
            "print(v)"
        )
        assert result.returncode == 0, result.stderr
        value = float(result.stdout.strip())
        assert abs(value - 453.592) < 0.01

    def test_fahrenheit_to_celsius(self):
        result = run_python(
            "from lethimcook import convert; "
            "v = convert(32, 'fahrenheit', 'celsius'); "
            "assert abs(v - 0) < 0.01, f'got {v}'; "
            "print(v)"
        )
        assert result.returncode == 0, result.stderr
        value = float(result.stdout.strip())
        assert abs(value - 0) < 0.01

    def test_incompatible_units_raises_value_error(self):
        result = run_python(
            "from lethimcook import convert\n"
            "try:\n"
            "    convert(1, 'cups', 'grams')\n"
            "    print('no_error')\n"
            "except ValueError as e:\n"
            "    print('ValueError:' + str(e))\n"
        )
        assert result.returncode == 0
        assert "ValueError" in result.stdout
        assert "no_error" not in result.stdout

    def test_unknown_unit_raises_value_error(self):
        result = run_python(
            "from lethimcook import convert\n"
            "try:\n"
            "    convert(1, 'blorg', 'ml')\n"
            "    print('no_error')\n"
            "except ValueError as e:\n"
            "    print('ValueError:' + str(e))\n"
        )
        assert result.returncode == 0
        assert "ValueError" in result.stdout
        assert "no_error" not in result.stdout


class TestConvertNatural:
    """Test the convert_natural() function."""

    def test_basic_to_pattern(self):
        result = run_python(
            "from lethimcook import convert_natural; "
            "r = convert_natural('2 cups to ml'); "
            "print(r)"
        )
        assert result.returncode == 0, result.stderr
        output = result.stdout.strip()
        assert "473" in output
        assert "ml" in output.lower()

    def test_convert_pattern(self):
        result = run_python(
            "from lethimcook import convert_natural; "
            "r = convert_natural('convert 1 pound to grams'); "
            "print(r)"
        )
        assert result.returncode == 0, result.stderr
        output = result.stdout.strip()
        assert "453" in output
        assert "gram" in output.lower()

    def test_how_many_pattern(self):
        result = run_python(
            "from lethimcook import convert_natural; "
            "r = convert_natural('how many ml in 3 teaspoons'); "
            "print(r)"
        )
        assert result.returncode == 0, result.stderr
        output = result.stdout.strip()
        assert "ml" in output.lower()
        assert "teaspoon" in output.lower()

    def test_invalid_input_raises_value_error(self):
        result = run_python(
            "from lethimcook import convert_natural\n"
            "try:\n"
            "    convert_natural('this is gibberish')\n"
            "    print('no_error')\n"
            "except ValueError as e:\n"
            "    print('ValueError:' + str(e))\n"
        )
        assert result.returncode == 0
        assert "ValueError" in result.stdout
        assert "no_error" not in result.stdout


class TestScaleRecipe:
    """Test the scale_recipe() function with Recipe and Ingredient models."""

    def test_scale_up_doubles_amounts(self):
        result = run_python(
            "from lethimcook import scale_recipe, Recipe, Ingredient; "
            "r = Recipe(servings=4, ingredients=["
            "  Ingredient(amount=2, unit='cups', name='flour'),"
            "  Ingredient(amount=1, unit='tsp', name='salt'),"
            "]); "
            "scaled = scale_recipe(r, 8); "
            "flour = scaled.ingredients[0]; "
            "salt = scaled.ingredients[1]; "
            "print(f'{flour.amount} {salt.amount}')"
        )
        assert result.returncode == 0, result.stderr
        parts = result.stdout.strip().split()
        assert abs(float(parts[0]) - 4.0) < 0.001
        assert abs(float(parts[1]) - 2.0) < 0.001

    def test_scale_down_halves_amounts(self):
        result = run_python(
            "from lethimcook import scale_recipe, Recipe, Ingredient; "
            "r = Recipe(servings=4, ingredients=["
            "  Ingredient(amount=2, unit='cups', name='flour'),"
            "]); "
            "scaled = scale_recipe(r, 2); "
            "print(scaled.ingredients[0].amount)"
        )
        assert result.returncode == 0, result.stderr
        value = float(result.stdout.strip())
        assert abs(value - 1.0) < 0.001

    def test_ingredient_with_no_amount_unchanged(self):
        result = run_python(
            "from lethimcook import scale_recipe, Recipe, Ingredient; "
            "r = Recipe(servings=2, ingredients=["
            "  Ingredient(amount=None, unit='item', name='egg'),"
            "]); "
            "scaled = scale_recipe(r, 4); "
            "print(repr(scaled.ingredients[0].amount))"
        )
        assert result.returncode == 0, result.stderr
        assert "None" in result.stdout

    def test_invalid_new_servings_raises_value_error(self):
        result = run_python(
            "from lethimcook import scale_recipe, Recipe, Ingredient\n"
            "r = Recipe(servings=4, ingredients=["
            "  Ingredient(amount=1, unit='cup', name='sugar')])\n"
            "try:\n"
            "    scale_recipe(r, 0)\n"
            "    print('no_error')\n"
            "except ValueError as e:\n"
            "    print('ValueError:' + str(e))\n"
        )
        assert result.returncode == 0
        assert "ValueError" in result.stdout
        assert "no_error" not in result.stdout

    def test_recipe_servings_field(self):
        result = run_python(
            "from lethimcook import scale_recipe, Recipe, Ingredient; "
            "r = Recipe(servings=4, ingredients=["
            "  Ingredient(amount=1, unit='cup', name='rice'),"
            "]); "
            "scaled = scale_recipe(r, 6); "
            "print(scaled.servings)"
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "6"
