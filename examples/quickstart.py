#!/usr/bin/env python3
"""
TOON Converter - Quickstart Example

The simplest possible example to get started with TOON.

Install: pip install toon-token-optimizer
"""

from toon_converter import json_to_toon, toon_to_json

# Sample data - typical customer records
customers = [
    {"id": "C001", "name": "John Doe", "email": "john@example.com", "status": "active"},
    {"id": "C002", "name": "Jane Smith", "email": "jane@example.com", "status": "active"},
    {"id": "C003", "name": "Bob Wilson", "email": "bob@example.com", "status": "inactive"},
]

# Convert JSON to TOON
toon_data = json_to_toon(customers)

print("=== TOON Output ===")
print(toon_data)
print()

# Output:
# @schema:id,name,email,status
# C001|John Doe|john@example.com|active
# C002|Jane Smith|jane@example.com|active
# C003|Bob Wilson|bob@example.com|inactive

# Convert back to JSON
restored = toon_to_json(toon_data)

print("=== Restored JSON ===")
for record in restored:
    print(record)
