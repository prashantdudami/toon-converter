#!/usr/bin/env python3
"""
Example usage of the TOON Converter library.

This script demonstrates how to convert JSON data to TOON format
for token-efficient LLM communication.

Run this from the toon_converter directory:
    python examples/example_usage.py

Or install the package first:
    pip install -e .
    python examples/example_usage.py
"""

import json
import os
import sys

# Add parent directory to path for development usage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from toon_converter.converter import json_to_toon, toon_to_json, TOONConverter


def basic_example():
    """Basic conversion example."""
    print("=" * 60)
    print("BASIC EXAMPLE: Simple JSON to TOON conversion")
    print("=" * 60)
    
    # Sample customer data
    customers = [
        {"customerId": "C12345", "firstName": "John", "lastName": "Smith", "status": "active"},
        {"customerId": "C12346", "firstName": "Jane", "lastName": "Doe", "status": "active"},
        {"customerId": "C12347", "firstName": "Bob", "lastName": "Wilson", "status": "inactive"},
    ]
    
    print("\nOriginal JSON:")
    print(json.dumps(customers, indent=2))
    
    # Convert to TOON
    toon = json_to_toon(customers)
    
    print("\nTOON format:")
    print(toon)
    
    # Calculate savings
    json_len = len(json.dumps(customers))
    toon_len = len(toon)
    savings = (1 - toon_len / json_len) * 100
    
    print(f"\n📊 Size comparison:")
    print(f"   JSON: {json_len} characters")
    print(f"   TOON: {toon_len} characters")
    print(f"   Savings: {savings:.1f}%")


def nested_object_example():
    """Example with nested objects."""
    print("\n" + "=" * 60)
    print("NESTED OBJECTS: Flattening with dot notation")
    print("=" * 60)
    
    orders = [
        {
            "orderId": "ORD-001",
            "customer": {
                "name": "John Smith",
                "email": "john@example.com"
            },
            "shipping": {
                "address": {
                    "city": "New York",
                    "zip": "10001"
                }
            },
            "total": 299.99
        },
        {
            "orderId": "ORD-002",
            "customer": {
                "name": "Jane Doe",
                "email": "jane@example.com"
            },
            "shipping": {
                "address": {
                    "city": "Los Angeles",
                    "zip": "90001"
                }
            },
            "total": 149.50
        }
    ]
    
    print("\nOriginal JSON (with nested objects):")
    print(json.dumps(orders[0], indent=2))
    print("...")
    
    toon = json_to_toon(orders)
    
    print("\nTOON format (flattened):")
    print(toon)


def array_example():
    """Example with arrays."""
    print("\n" + "=" * 60)
    print("ARRAYS: Serialized as comma-separated values")
    print("=" * 60)
    
    products = [
        {"sku": "SKU-001", "name": "Widget", "tags": ["electronics", "sale", "featured"]},
        {"sku": "SKU-002", "name": "Gadget", "tags": ["electronics", "new"]},
        {"sku": "SKU-003", "name": "Gizmo", "tags": ["accessories"]},
    ]
    
    print("\nOriginal JSON:")
    print(json.dumps(products, indent=2))
    
    toon = json_to_toon(products)
    
    print("\nTOON format:")
    print(toon)


def roundtrip_example():
    """Example showing roundtrip conversion."""
    print("\n" + "=" * 60)
    print("ROUNDTRIP: JSON → TOON → JSON")
    print("=" * 60)
    
    original = [
        {"id": "1", "value": "has|pipe", "note": "special chars"},
        {"id": "2", "value": "normal", "note": "regular text"},
    ]
    
    print("\nOriginal data:")
    for item in original:
        print(f"  {item}")
    
    # Convert to TOON
    toon = json_to_toon(original)
    print("\nTOON format:")
    print(toon)
    
    # Convert back to JSON
    restored = toon_to_json(toon)
    print("\nRestored data:")
    for item in restored:
        print(f"  {item}")
    
    # Verify roundtrip
    print("\n✅ Roundtrip successful!" if original[0]["value"] == restored[0]["value"] else "❌ Mismatch!")


def llm_prompt_example():
    """Example showing how to use TOON in an LLM prompt."""
    print("\n" + "=" * 60)
    print("LLM PROMPT: Using TOON in a prompt template")
    print("=" * 60)
    
    # Sample data for analysis
    sales_data = [
        {"region": "North", "q1": 150000, "q2": 180000, "q3": 165000, "q4": 210000},
        {"region": "South", "q1": 120000, "q2": 135000, "q3": 142000, "q4": 158000},
        {"region": "East", "q1": 98000, "q2": 112000, "q3": 125000, "q4": 145000},
        {"region": "West", "q1": 175000, "q2": 168000, "q3": 192000, "q4": 225000},
    ]
    
    toon_data = json_to_toon(sales_data)
    
    prompt = f"""Analyze the following quarterly sales data and identify trends.

Data format: TOON (Token Optimized Object Notation)
- First line is the schema with comma-separated field names
- Subsequent lines are pipe-delimited values

{toon_data}

Please provide:
1. Which region had the highest growth?
2. Which quarter was strongest overall?
3. Any concerning trends?"""
    
    print("\nGenerated prompt:")
    print("-" * 40)
    print(prompt)
    print("-" * 40)
    
    # Compare to JSON prompt
    json_data = json.dumps(sales_data)
    json_prompt = f"""Analyze the following quarterly sales data and identify trends.

{json_data}

Please provide:
1. Which region had the highest growth?
2. Which quarter was strongest overall?
3. Any concerning trends?"""
    
    print(f"\n📊 Prompt size comparison:")
    print(f"   With JSON: {len(json_prompt)} characters")
    print(f"   With TOON: {len(prompt)} characters")
    print(f"   Savings: {(1 - len(prompt) / len(json_prompt)) * 100:.1f}%")


def scale_demonstration():
    """Demonstrate savings at scale."""
    print("\n" + "=" * 60)
    print("SCALE: Token savings at enterprise volumes")
    print("=" * 60)
    
    # Generate sample data at different scales
    def generate_records(n):
        return [
            {
                "customerId": f"C{10000 + i}",
                "firstName": f"User{i}",
                "lastName": f"Name{i}",
                "email": f"user{i}@example.com",
                "status": "active" if i % 3 != 0 else "inactive",
                "tier": ["basic", "premium", "enterprise"][i % 3],
                "createdAt": f"2024-01-{(i % 28) + 1:02d}",
            }
            for i in range(n)
        ]
    
    print("\n📈 Scaling analysis:\n")
    print(f"{'Records':<10} {'JSON chars':<15} {'TOON chars':<15} {'Savings':<10}")
    print("-" * 50)
    
    for n in [10, 50, 100, 500, 1000]:
        records = generate_records(n)
        json_size = len(json.dumps(records))
        toon_size = len(json_to_toon(records))
        savings = (1 - toon_size / json_size) * 100
        print(f"{n:<10} {json_size:<15,} {toon_size:<15,} {savings:.1f}%")
    
    print("\n💡 Note: Savings increase with more records because the schema")
    print("   overhead is amortized across all data rows.")


if __name__ == "__main__":
    basic_example()
    nested_object_example()
    array_example()
    roundtrip_example()
    llm_prompt_example()
    scale_demonstration()
    
    print("\n" + "=" * 60)
    print("✨ Examples complete!")
    print("=" * 60)
