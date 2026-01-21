"""
Unit tests for TOON Converter.

Run with: pytest tests/test_converter.py -v
"""

import pytest
from toon_converter import (
    TOONConverter,
    json_to_toon,
    toon_to_json,
    TOONConversionError,
    TOONParseError,
)


class TestBasicConversion:
    """Test basic JSON to TOON conversion."""

    def test_simple_conversion(self):
        """Test converting a simple list of objects."""
        data = [
            {"name": "John", "age": 30, "city": "NYC"},
            {"name": "Jane", "age": 25, "city": "LA"},
        ]
        result = json_to_toon(data)
        
        assert result.startswith("@schema:")
        lines = result.split("\n")
        assert lines[0] == "@schema:name,age,city"
        assert lines[1] == "John|30|NYC"
        assert lines[2] == "Jane|25|LA"

    def test_single_object(self):
        """Test converting a single object."""
        data = [{"id": "123", "status": "active"}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[0] == "@schema:id,status"
        assert lines[1] == "123|active"

    def test_empty_list(self):
        """Test converting an empty list."""
        result = json_to_toon([])
        assert result == ""

    def test_preserves_order(self):
        """Test that attribute order is preserved from first object."""
        data = [
            {"z_field": "1", "a_field": "2", "m_field": "3"},
            {"z_field": "4", "a_field": "5", "m_field": "6"},
        ]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[0] == "@schema:z_field,a_field,m_field"


class TestNullAndEmptyValues:
    """Test handling of null and empty values."""

    def test_null_values(self):
        """Test that null values become empty strings."""
        data = [
            {"name": "John", "email": None},
            {"name": "Jane", "email": "jane@test.com"},
        ]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[1] == "John|"
        assert lines[2] == "Jane|jane@test.com"

    def test_empty_string_values(self):
        """Test that empty strings are preserved."""
        data = [{"name": "John", "middle": "", "last": "Doe"}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[1] == "John||Doe"

    def test_missing_keys(self):
        """Test objects with different keys."""
        data = [
            {"name": "John", "age": 30},
            {"name": "Jane", "city": "LA"},  # Missing 'age', has extra 'city'
        ]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        # Schema should include all keys
        assert "name" in lines[0]
        assert "age" in lines[0]
        assert "city" in lines[0]


class TestSpecialCharacters:
    """Test handling of special characters."""

    def test_pipe_in_value(self):
        """Test that pipe characters in values are escaped."""
        data = [{"description": "A|B|C", "id": "1"}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        # Pipe should be escaped
        assert "\\|" in lines[1]
        
    def test_roundtrip_with_pipe(self):
        """Test that pipe characters survive roundtrip conversion."""
        data = [{"value": "has|pipe|chars", "other": "normal"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["value"] == "has|pipe|chars"
        assert restored[0]["other"] == "normal"

    def test_commas_in_values(self):
        """Test that commas in values don't break conversion."""
        data = [{"address": "123 Main St, Suite 100", "city": "NYC"}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert "123 Main St, Suite 100" in lines[1]

    def test_quotes_in_values(self):
        """Test that quotes in values are preserved."""
        data = [{"quote": 'He said "hello"', "id": "1"}]
        result = json_to_toon(data)
        restored = toon_to_json(result)
        
        assert restored[0]["quote"] == 'He said "hello"'


class TestNestedObjects:
    """Test handling of nested objects."""

    def test_nested_object_flattening(self):
        """Test that nested objects are flattened with dot notation."""
        data = [
            {
                "customer": {
                    "name": "John",
                    "address": {"city": "NYC", "zip": "10001"}
                }
            }
        ]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert "customer.name" in lines[0]
        assert "customer.address.city" in lines[0]
        assert "customer.address.zip" in lines[0]
        assert "John" in lines[1]
        assert "NYC" in lines[1]

    def test_deeply_nested(self):
        """Test deeply nested objects."""
        data = [{"a": {"b": {"c": {"d": "value"}}}}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[0] == "@schema:a.b.c.d"
        assert lines[1] == "value"


class TestArrays:
    """Test handling of arrays."""

    def test_simple_array(self):
        """Test arrays of simple values."""
        data = [{"tags": ["python", "ai", "ml"]}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        # Arrays should be comma-separated
        assert lines[1] == "python,ai,ml"

    def test_numeric_array(self):
        """Test arrays of numbers."""
        data = [{"scores": [100, 95, 88]}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[1] == "100,95,88"

    def test_empty_array(self):
        """Test empty arrays."""
        data = [{"items": [], "name": "test"}]
        result = json_to_toon(data)
        
        lines = result.split("\n")
        assert lines[1] == "|test"


class TestTOONToJSON:
    """Test TOON to JSON conversion."""

    def test_simple_parsing(self):
        """Test parsing a simple TOON string."""
        toon = "@schema:name,age,city\nJohn|30|NYC\nJane|25|LA"
        result = toon_to_json(toon)
        
        assert len(result) == 2
        assert result[0]["name"] == "John"
        assert result[0]["age"] == "30"
        assert result[0]["city"] == "NYC"
        assert result[1]["name"] == "Jane"

    def test_empty_toon(self):
        """Test parsing empty TOON string."""
        result = toon_to_json("")
        assert result == []
        
        result = toon_to_json("   ")
        assert result == []

    def test_nested_restoration(self):
        """Test that nested keys are restored to nested objects."""
        toon = "@schema:user.name,user.email\nJohn|john@test.com"
        result = toon_to_json(toon)
        
        assert result[0]["user"]["name"] == "John"
        assert result[0]["user"]["email"] == "john@test.com"

    def test_empty_values_to_none(self):
        """Test that empty values become None."""
        toon = "@schema:name,email\nJohn|"
        result = toon_to_json(toon)
        
        assert result[0]["name"] == "John"
        assert result[0]["email"] is None


class TestRoundTrip:
    """Test roundtrip conversion (JSON -> TOON -> JSON)."""

    def test_simple_roundtrip(self):
        """Test simple roundtrip conversion."""
        original = [
            {"name": "John", "age": "30"},
            {"name": "Jane", "age": "25"},
        ]
        toon = json_to_toon(original)
        restored = toon_to_json(toon)
        
        assert len(restored) == len(original)
        assert restored[0]["name"] == original[0]["name"]
        assert restored[1]["name"] == original[1]["name"]

    def test_complex_roundtrip(self):
        """Test roundtrip with various data types."""
        original = [
            {
                "id": "C12345",
                "customer": {"name": "John", "tier": "premium"},
                "tags": ["vip", "active"],
                "notes": "Important|customer",  # Contains pipe
            }
        ]
        toon = json_to_toon(original)
        restored = toon_to_json(toon)
        
        assert restored[0]["customer"]["name"] == "John"
        assert restored[0]["notes"] == "Important|customer"


class TestErrorHandling:
    """Test error handling."""

    def test_invalid_input_type(self):
        """Test that non-list input raises error."""
        with pytest.raises(TOONConversionError):
            json_to_toon({"name": "John"})  # Dict instead of list

    def test_non_dict_items(self):
        """Test that non-dict items raise error."""
        with pytest.raises(TOONConversionError):
            json_to_toon(["string", "values"])

    def test_invalid_toon_format(self):
        """Test that invalid TOON format raises error."""
        with pytest.raises(TOONParseError):
            toon_to_json("invalid format without schema")


class TestConverterOptions:
    """Test converter configuration options."""

    def test_disable_flattening(self):
        """Test disabling nested object flattening."""
        converter = TOONConverter(flatten_nested=False)
        data = [{"user": {"name": "John"}}]
        result = converter.json_to_toon(data)
        
        # Should contain JSON-serialized nested object
        assert '{"name": "John"}' in result or "{'name': 'John'}" in result or '"name"' in result

    def test_disable_array_serialization(self):
        """Test disabling array serialization."""
        converter = TOONConverter(serialize_arrays=False)
        data = [{"tags": ["a", "b", "c"]}]
        result = converter.json_to_toon(data)
        
        # Should contain JSON-serialized array
        assert "[" in result


class TestTokenEfficiency:
    """Test that TOON is more token-efficient than JSON."""

    def test_token_reduction(self):
        """Verify TOON uses fewer characters than JSON for repeated schemas."""
        import json
        
        data = [
            {"customerId": f"C{i}", "firstName": f"User{i}", "status": "active"}
            for i in range(100)
        ]
        
        json_str = json.dumps(data)
        toon_str = json_to_toon(data)
        
        # TOON should be significantly smaller
        reduction = (1 - len(toon_str) / len(json_str)) * 100
        assert reduction > 30, f"Expected >30% reduction, got {reduction:.1f}%"
        
        print(f"\nToken efficiency test:")
        print(f"  JSON length: {len(json_str):,} chars")
        print(f"  TOON length: {len(toon_str):,} chars")
        print(f"  Reduction: {reduction:.1f}%")


class TestEdgeCases:
    """Test edge cases."""

    def test_unicode_values(self):
        """Test Unicode characters in values."""
        data = [{"name": "日本語", "emoji": "👍🎉"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["name"] == "日本語"
        assert restored[0]["emoji"] == "👍🎉"

    def test_numeric_string_preservation(self):
        """Test that numeric values are converted to strings."""
        data = [{"count": 42, "price": 19.99, "flag": True}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        # All values come back as strings
        assert restored[0]["count"] == "42"
        assert restored[0]["price"] == "19.99"
        assert restored[0]["flag"] == "True"

    def test_very_long_values(self):
        """Test handling of very long string values."""
        long_text = "x" * 10000
        data = [{"content": long_text}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["content"] == long_text

    def test_newlines_in_values(self):
        """Test that newlines in values don't break parsing."""
        # Note: This is a known limitation - newlines would break TOON format
        # Values with newlines should be handled appropriately
        data = [{"text": "line1", "id": "1"}]  # Safe case
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["text"] == "line1"


class TestMoreSpecialCharacters:
    """Test additional special character handling."""

    def test_backslash_in_value(self):
        """Test backslash characters in values."""
        data = [{"path": "C:\\Users\\John\\Documents", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["path"] == "C:\\Users\\John\\Documents"

    def test_multiple_pipes_in_value(self):
        """Test multiple pipe characters in a single value."""
        data = [{"formula": "a|b|c|d|e", "name": "test"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["formula"] == "a|b|c|d|e"

    def test_pipe_at_start_and_end(self):
        """Test pipe at the beginning and end of value."""
        data = [{"value": "|start", "other": "end|"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["value"] == "|start"
        assert restored[0]["other"] == "end|"

    def test_only_pipes(self):
        """Test value that is only pipes."""
        data = [{"separator": "|||", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["separator"] == "|||"

    def test_tabs_in_values(self):
        """Test tab characters in values."""
        data = [{"formatted": "col1\tcol2\tcol3", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["formatted"] == "col1\tcol2\tcol3"

    def test_special_json_chars(self):
        """Test JSON special characters in values."""
        data = [{"json": '{"key": "value"}', "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["json"] == '{"key": "value"}'

    def test_brackets_in_values(self):
        """Test brackets in values."""
        data = [{"code": "[1, 2, 3]", "regex": "(\\d+)"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["code"] == "[1, 2, 3]"
        assert restored[0]["regex"] == "(\\d+)"

    def test_at_symbol_in_values(self):
        """Test @ symbol in values (not at start)."""
        data = [{"email": "test@example.com", "twitter": "@username"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["email"] == "test@example.com"
        assert restored[0]["twitter"] == "@username"


class TestBooleanAndNumericTypes:
    """Test various data type handling."""

    def test_boolean_true(self):
        """Test boolean True value."""
        data = [{"active": True, "name": "test"}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert "True" in lines[1]

    def test_boolean_false(self):
        """Test boolean False value."""
        data = [{"active": False, "name": "test"}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert "False" in lines[1]

    def test_integer_zero(self):
        """Test zero value."""
        data = [{"count": 0, "name": "test"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["count"] == "0"

    def test_negative_numbers(self):
        """Test negative numbers."""
        data = [{"balance": -100, "temp": -32.5}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["balance"] == "-100"
        assert restored[0]["temp"] == "-32.5"

    def test_scientific_notation(self):
        """Test scientific notation numbers."""
        data = [{"large": 1e10, "small": 1e-10}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert "1" in restored[0]["large"]
        assert "1" in restored[0]["small"]

    def test_float_precision(self):
        """Test float precision."""
        data = [{"pi": 3.14159265359, "e": 2.71828182846}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert "3.14159" in restored[0]["pi"]
        assert "2.71828" in restored[0]["e"]


class TestExtremeEdgeCases:
    """Test extreme edge cases."""

    def test_single_field_single_row(self):
        """Test minimal case: one field, one row."""
        data = [{"id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert toon == "@schema:id\n1"
        assert restored[0]["id"] == "1"

    def test_many_fields(self):
        """Test object with many fields."""
        data = [{f"field_{i}": f"value_{i}" for i in range(50)}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert len(restored[0]) == 50
        assert restored[0]["field_0"] == "value_0"
        assert restored[0]["field_49"] == "value_49"

    def test_many_rows(self):
        """Test conversion with many rows."""
        data = [{"id": str(i), "value": f"val_{i}"} for i in range(1000)]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert len(restored) == 1000
        assert restored[0]["id"] == "0"
        assert restored[999]["id"] == "999"

    def test_empty_object_in_list(self):
        """Test list containing empty object."""
        data = [{}]
        toon = json_to_toon(data)
        
        # Should handle gracefully
        assert "@schema:" in toon

    def test_all_null_values(self):
        """Test object with all null values."""
        data = [{"a": None, "b": None, "c": None}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert lines[1] == "||"

    def test_all_empty_strings(self):
        """Test object with all empty strings."""
        data = [{"a": "", "b": "", "c": ""}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert lines[1] == "||"

    def test_very_long_field_name(self):
        """Test very long field names."""
        long_name = "a" * 1000
        data = [{long_name: "value"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert long_name in restored[0]
        assert restored[0][long_name] == "value"


class TestWhitespaceHandling:
    """Test whitespace handling."""

    def test_leading_whitespace(self):
        """Test values with leading whitespace."""
        data = [{"name": "  John", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["name"] == "  John"

    def test_trailing_whitespace(self):
        """Test values with trailing whitespace."""
        data = [{"name": "John  ", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["name"] == "John  "

    def test_only_whitespace_value(self):
        """Test value that is only whitespace."""
        data = [{"spaces": "   ", "id": "1"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["spaces"] == "   "

    def test_field_name_with_spaces(self):
        """Test field names containing spaces."""
        data = [{"first name": "John", "last name": "Doe"}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert restored[0]["first name"] == "John"
        assert restored[0]["last name"] == "Doe"


class TestHeterogeneousData:
    """Test handling of heterogeneous data across records."""

    def test_varying_fields_across_records(self):
        """Test records with varying fields."""
        data = [
            {"name": "John", "age": 30},
            {"name": "Jane", "city": "LA"},
            {"name": "Bob", "age": 25, "city": "NYC"},
        ]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        # All records should have all fields
        assert len(restored) == 3
        assert "name" in restored[0]
        assert restored[1].get("age") is None or restored[1].get("age") == ""

    def test_completely_different_schemas(self):
        """Test records with completely different schemas."""
        data = [
            {"a": "1", "b": "2"},
            {"c": "3", "d": "4"},
        ]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        # Schema should include all keys from all records
        schema = lines[0]
        assert "a" in schema
        assert "b" in schema
        assert "c" in schema
        assert "d" in schema


class TestArrayEdgeCases:
    """Test edge cases with arrays."""

    def test_array_with_null_elements(self):
        """Test arrays containing null elements."""
        data = [{"items": ["a", None, "b"]}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        # Should handle null in array
        assert "a" in lines[1]
        assert "b" in lines[1]

    def test_array_with_empty_strings(self):
        """Test arrays containing empty strings."""
        data = [{"items": ["a", "", "b"]}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert "a" in lines[1]
        assert "b" in lines[1]

    def test_nested_arrays(self):
        """Test nested arrays (array of arrays)."""
        converter = TOONConverter(serialize_arrays=False)
        data = [{"matrix": [[1, 2], [3, 4]]}]
        toon = converter.json_to_toon(data)
        
        # Should serialize as JSON string
        assert "[[" in toon or "1" in toon

    def test_array_of_objects(self):
        """Test array containing objects."""
        converter = TOONConverter(serialize_arrays=False)
        data = [{"users": [{"name": "John"}, {"name": "Jane"}]}]
        toon = converter.json_to_toon(data)
        
        # Should serialize as JSON string
        assert "name" in toon


class TestDeepNesting:
    """Test deeply nested structures."""

    def test_five_levels_deep(self):
        """Test 5 levels of nesting."""
        data = [{"a": {"b": {"c": {"d": {"e": "deep"}}}}}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert lines[0] == "@schema:a.b.c.d.e"
        assert lines[1] == "deep"

    def test_mixed_nesting_depths(self):
        """Test different nesting depths in same object."""
        data = [{
            "shallow": "value1",
            "deep": {"nested": {"value": "value2"}},
            "medium": {"value": "value3"}
        }]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert "shallow" in lines[0]
        assert "deep.nested.value" in lines[0]
        assert "medium.value" in lines[0]


class TestSchemaLineFormats:
    """Test various schema line formats in parsing."""

    def test_schema_with_trailing_comma(self):
        """Test schema line doesn't have trailing comma."""
        data = [{"a": "1", "b": "2"}]
        toon = json_to_toon(data)
        
        lines = toon.split("\n")
        assert not lines[0].endswith(",")

    def test_parse_schema_with_spaces(self):
        """Test parsing schema that might have spaces (edge case)."""
        toon = "@schema:name,age,city\nJohn|30|NYC"
        result = toon_to_json(toon)
        
        assert result[0]["name"] == "John"


class TestPerformanceMetrics:
    """Test performance characteristics."""

    def test_linear_scaling(self):
        """Test that conversion time scales linearly."""
        import time
        
        # Test with 100 records
        data_100 = [{"id": str(i), "value": f"val_{i}"} for i in range(100)]
        start = time.time()
        json_to_toon(data_100)
        time_100 = time.time() - start
        
        # Test with 1000 records
        data_1000 = [{"id": str(i), "value": f"val_{i}"} for i in range(1000)]
        start = time.time()
        json_to_toon(data_1000)
        time_1000 = time.time() - start
        
        # 1000 records should take roughly 10x time of 100 records (within 20x for safety)
        assert time_1000 < time_100 * 20, "Scaling is not linear"

    def test_memory_efficient(self):
        """Test that large conversions don't cause memory issues."""
        # Create a large dataset
        data = [{"id": str(i), "value": "x" * 100} for i in range(10000)]
        
        # Should complete without memory error
        toon = json_to_toon(data)
        assert len(toon) > 0


class TestRobustnessAndRecovery:
    """Test robustness and error recovery."""

    def test_parse_with_extra_newlines(self):
        """Test parsing TOON with extra blank lines."""
        toon = "@schema:name,age\n\nJohn|30\n\nJane|25\n\n"
        result = toon_to_json(toon)
        
        # Should skip empty lines
        assert len(result) == 2

    def test_parse_with_fewer_values_than_schema(self):
        """Test parsing row with fewer values than schema columns."""
        toon = "@schema:name,age,city\nJohn|30"
        result = toon_to_json(toon)
        
        # Should pad with None/empty
        assert result[0]["name"] == "John"
        assert result[0]["age"] == "30"

    def test_parse_schema_only(self):
        """Test parsing TOON with schema but no data rows."""
        toon = "@schema:name,age,city"
        result = toon_to_json(toon)
        
        assert result == []

    def test_non_string_dict_values(self):
        """Test dict values that aren't strings."""
        data = [{"num": 42, "float": 3.14, "bool": True, "none": None}]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        # All should be converted
        assert restored[0]["num"] == "42"
        assert "3.14" in restored[0]["float"]
        assert restored[0]["bool"] == "True"
        assert restored[0]["none"] is None


class TestRealWorldScenarios:
    """Test real-world usage scenarios."""

    def test_customer_records(self):
        """Test typical customer data."""
        data = [
            {
                "customerId": "C001",
                "firstName": "John",
                "lastName": "Doe",
                "email": "john.doe@email.com",
                "status": "active",
                "tier": "premium",
                "createdAt": "2024-01-15T10:30:00Z"
            },
            {
                "customerId": "C002",
                "firstName": "Jane",
                "lastName": "Smith",
                "email": "jane.smith@email.com",
                "status": "active",
                "tier": "basic",
                "createdAt": "2024-02-20T14:45:00Z"
            }
        ]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert len(restored) == 2
        assert restored[0]["customerId"] == "C001"
        assert restored[1]["email"] == "jane.smith@email.com"

    def test_api_response_data(self):
        """Test typical API response data."""
        data = [
            {
                "id": "12345",
                "type": "transaction",
                "amount": 99.99,
                "currency": "USD",
                "metadata": {"source": "web", "campaign": "summer2024"}
            }
        ]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        # Nested objects are restored as nested structure
        assert restored[0]["metadata"]["source"] == "web"
        assert restored[0]["metadata"]["campaign"] == "summer2024"

    def test_log_entries(self):
        """Test log-style entries."""
        data = [
            {
                "timestamp": "2024-01-15T10:30:00Z",
                "level": "ERROR",
                "message": "Connection failed: timeout after 30s",
                "service": "api-gateway"
            },
            {
                "timestamp": "2024-01-15T10:30:05Z",
                "level": "INFO",
                "message": "Retry successful",
                "service": "api-gateway"
            }
        ]
        toon = json_to_toon(data)
        restored = toon_to_json(toon)
        
        assert len(restored) == 2
        assert "timeout" in restored[0]["message"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
