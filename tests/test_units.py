"""Tests for unit definitions and utility functions."""

import pytest
from lethimcook.units import BASE_UNITS, UNIT_TYPES, UnitType, get_unit_type, normalize_unit


class TestUnitTypeEnum:
    """Test the UnitType StrEnum."""

    def test_volume_member(self):
        assert UnitType.VOLUME == "volume"

    def test_weight_member(self):
        assert UnitType.WEIGHT == "weight"

    def test_temperature_member(self):
        assert UnitType.TEMPERATURE == "temperature"

    def test_count_member(self):
        assert UnitType.COUNT == "count"


class TestBaseUnits:
    """Test the BASE_UNITS mapping."""

    def test_volume_base_unit(self):
        assert BASE_UNITS[UnitType.VOLUME] == "ml"

    def test_weight_base_unit(self):
        assert BASE_UNITS[UnitType.WEIGHT] == "g"

    def test_temperature_base_unit(self):
        assert BASE_UNITS[UnitType.TEMPERATURE] == "celsius"

    def test_count_base_unit(self):
        assert BASE_UNITS[UnitType.COUNT] == "count"


class TestUnitTypes:
    """Test the UNIT_TYPES mapping."""

    def test_volume_unit_type(self):
        assert UNIT_TYPES["cup"] == UnitType.VOLUME

    def test_weight_unit_type(self):
        assert UNIT_TYPES["grams"] == UnitType.WEIGHT

    def test_temperature_unit_type(self):
        assert UNIT_TYPES["celsius"] == UnitType.TEMPERATURE

    def test_count_unit_type(self):
        assert UNIT_TYPES["count"] == UnitType.COUNT

    def test_all_unit_types_are_unit_type_instances(self):
        for key, value in UNIT_TYPES.items():
            assert isinstance(value, UnitType), f"{key!r} maps to {value!r}, not a UnitType"


class TestNormalizeUnit:
    """Test the normalize_unit() function."""

    def test_lowercase_conversion(self):
        assert normalize_unit("CUP") == "cup"

    def test_whitespace_stripping(self):
        assert normalize_unit("  ml  ") == "ml"

    def test_already_lowercase(self):
        assert normalize_unit("grams") == "grams"

    def test_mixed_case_with_whitespace(self):
        assert normalize_unit("  Fahrenheit  ") == "fahrenheit"


class TestGetUnitType:
    """Test the get_unit_type() function."""

    def test_volume_unit(self):
        assert get_unit_type("cup") == UnitType.VOLUME

    def test_weight_unit(self):
        assert get_unit_type("grams") == UnitType.WEIGHT

    def test_temperature_unit(self):
        assert get_unit_type("celsius") == UnitType.TEMPERATURE

    def test_count_unit(self):
        assert get_unit_type("count") == UnitType.COUNT

    def test_unknown_unit_raises_value_error(self):
        with pytest.raises(ValueError, match="Unknown unit"):
            get_unit_type("blorg")
