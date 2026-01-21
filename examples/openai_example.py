#!/usr/bin/env python3
"""
TOON Converter - OpenAI Integration Example

Demonstrates how to use TOON with OpenAI's GPT models to reduce token costs.

Prerequisites:
    pip install toon-token-optimizer openai

Set your API key:
    export OPENAI_API_KEY="your-key-here"
"""

import os
import json

# Check for OpenAI availability
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI not installed. Run: pip install openai")
    print("    Showing example without API call.\n")

from toon_converter import json_to_toon


def analyze_customers_with_toon():
    """Analyze customer data using TOON format for reduced token usage."""
    
    # Sample customer data (imagine this is 1000s of records from your database)
    customers = [
        {
            "customerId": "C001",
            "name": "Acme Corporation",
            "industry": "Technology",
            "annualRevenue": 5000000,
            "employeeCount": 150,
            "status": "active",
            "tier": "enterprise",
            "lastContact": "2024-01-15"
        },
        {
            "customerId": "C002",
            "name": "TechStart Inc",
            "industry": "Software",
            "annualRevenue": 500000,
            "employeeCount": 25,
            "status": "active",
            "tier": "growth",
            "lastContact": "2024-01-10"
        },
        {
            "customerId": "C003",
            "name": "Global Retail Co",
            "industry": "Retail",
            "annualRevenue": 15000000,
            "employeeCount": 500,
            "status": "active",
            "tier": "enterprise",
            "lastContact": "2024-01-18"
        },
        {
            "customerId": "C004",
            "name": "Local Services LLC",
            "industry": "Services",
            "annualRevenue": 250000,
            "employeeCount": 10,
            "status": "inactive",
            "tier": "basic",
            "lastContact": "2023-11-05"
        },
        {
            "customerId": "C005",
            "name": "MegaBank Financial",
            "industry": "Finance",
            "annualRevenue": 50000000,
            "employeeCount": 2000,
            "status": "active",
            "tier": "enterprise",
            "lastContact": "2024-01-20"
        },
    ]
    
    # Convert to TOON format
    toon_data = json_to_toon(customers)
    
    # Compare sizes
    json_size = len(json.dumps(customers))
    toon_size = len(toon_data)
    savings_pct = (1 - toon_size / json_size) * 100
    
    print("📊 Token Savings Analysis")
    print("=" * 50)
    print(f"JSON size:  {json_size:,} characters")
    print(f"TOON size:  {toon_size:,} characters")
    print(f"Savings:    {savings_pct:.1f}%")
    print()
    
    # Create the prompt with TOON data
    prompt = f"""Analyze the following customer data and provide strategic insights.

Data format: TOON (Token Optimized Object Notation)
- First line: comma-separated field names (schema)
- Subsequent lines: pipe-delimited values

{toon_data}

Please provide:
1. Customer segmentation analysis
2. Revenue concentration risk assessment
3. Churn risk identification (inactive customers)
4. Upsell opportunities
5. Key recommendations for the sales team"""

    print("📝 Generated Prompt")
    print("=" * 50)
    print(prompt)
    print("=" * 50)
    print()
    
    # Make API call if OpenAI is available
    if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
        print("🤖 Calling OpenAI API...")
        print()
        
        client = OpenAI()
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Cost-effective model
            messages=[
                {
                    "role": "system",
                    "content": "You are a business analyst. Analyze customer data and provide actionable insights."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            max_tokens=1000
        )
        
        print("📈 Analysis Results")
        print("=" * 50)
        print(response.choices[0].message.content)
        print()
        
        # Show token usage
        usage = response.usage
        print("💰 Token Usage")
        print("=" * 50)
        print(f"Prompt tokens:     {usage.prompt_tokens:,}")
        print(f"Completion tokens: {usage.completion_tokens:,}")
        print(f"Total tokens:      {usage.total_tokens:,}")
        
    else:
        print("💡 To run with OpenAI:")
        print("   1. pip install openai")
        print("   2. export OPENAI_API_KEY='your-key'")
        print("   3. python openai_example.py")


if __name__ == "__main__":
    analyze_customers_with_toon()
