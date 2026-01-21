#!/usr/bin/env python3
"""
TOON Converter - Anthropic Claude Integration Example

Demonstrates how to use TOON with Anthropic's Claude models.

Prerequisites:
    pip install toon-token-optimizer anthropic

Set your API key:
    export ANTHROPIC_API_KEY="your-key-here"
"""

import os
import json

# Check for Anthropic availability
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    print("⚠️  Anthropic not installed. Run: pip install anthropic")
    print("    Showing example without API call.\n")

from toon_converter import json_to_toon


def analyze_transactions_with_claude():
    """Analyze transaction data using Claude with TOON format."""
    
    # Sample transaction data
    transactions = [
        {
            "txId": "TXN-001",
            "date": "2024-01-15",
            "customer": "C001",
            "amount": 1500.00,
            "type": "purchase",
            "category": "electronics",
            "status": "completed"
        },
        {
            "txId": "TXN-002",
            "date": "2024-01-15",
            "customer": "C002",
            "amount": 89.99,
            "type": "subscription",
            "category": "software",
            "status": "completed"
        },
        {
            "txId": "TXN-003",
            "date": "2024-01-16",
            "customer": "C001",
            "amount": 250.00,
            "type": "refund",
            "category": "electronics",
            "status": "completed"
        },
        {
            "txId": "TXN-004",
            "date": "2024-01-16",
            "customer": "C003",
            "amount": 5000.00,
            "type": "purchase",
            "category": "services",
            "status": "pending"
        },
        {
            "txId": "TXN-005",
            "date": "2024-01-17",
            "customer": "C002",
            "amount": 149.99,
            "type": "purchase",
            "category": "accessories",
            "status": "completed"
        },
        {
            "txId": "TXN-006",
            "date": "2024-01-17",
            "customer": "C004",
            "amount": 2500.00,
            "type": "purchase",
            "category": "equipment",
            "status": "failed"
        },
    ]
    
    # Convert to TOON
    toon_data = json_to_toon(transactions)
    
    # Compare sizes
    json_size = len(json.dumps(transactions))
    toon_size = len(toon_data)
    savings_pct = (1 - toon_size / json_size) * 100
    
    print("📊 Token Savings Analysis")
    print("=" * 50)
    print(f"JSON size:  {json_size:,} characters")
    print(f"TOON size:  {toon_size:,} characters")
    print(f"Savings:    {savings_pct:.1f}%")
    print()
    
    # Create prompt for Claude
    prompt = f"""Analyze the following transaction data and identify patterns.

The data is in TOON format (Token Optimized Object Notation):
- Line 1 contains the schema (comma-separated field names)
- Subsequent lines contain pipe-delimited values

{toon_data}

Please provide:
1. Summary statistics (total revenue, refunds, pending)
2. Transaction patterns by category
3. Customer behavior analysis
4. Risk flags (failed transactions, high refund rates)
5. Recommendations for improving transaction success rate"""

    print("📝 Generated Prompt")
    print("=" * 50)
    print(prompt)
    print("=" * 50)
    print()
    
    # Make API call if Anthropic is available
    if ANTHROPIC_AVAILABLE and os.getenv("ANTHROPIC_API_KEY"):
        print("🤖 Calling Claude API...")
        print()
        
        client = anthropic.Anthropic()
        
        message = client.messages.create(
            model="claude-3-haiku-20240307",  # Cost-effective model
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        print("📈 Analysis Results")
        print("=" * 50)
        print(message.content[0].text)
        print()
        
        # Show token usage
        print("💰 Token Usage")
        print("=" * 50)
        print(f"Input tokens:  {message.usage.input_tokens:,}")
        print(f"Output tokens: {message.usage.output_tokens:,}")
        
    else:
        print("💡 To run with Claude:")
        print("   1. pip install anthropic")
        print("   2. export ANTHROPIC_API_KEY='your-key'")
        print("   3. python anthropic_example.py")


if __name__ == "__main__":
    analyze_transactions_with_claude()
