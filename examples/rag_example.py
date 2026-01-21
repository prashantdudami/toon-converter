#!/usr/bin/env python3
"""
TOON Converter - RAG (Retrieval-Augmented Generation) Example

Demonstrates how to use TOON for injecting structured data into RAG prompts.
This is one of the most impactful use cases - reducing context token usage
when retrieving and injecting database records into LLM prompts.

Install: pip install toon-token-optimizer
"""

import json
from toon_converter import json_to_toon


def simulate_rag_with_toon():
    """Simulate a RAG system using TOON for context injection."""
    
    print("=" * 60)
    print("RAG EXAMPLE: Structured Data Context Injection")
    print("=" * 60)
    
    # Simulate retrieved documents from a vector database
    # In real RAG, these would come from your retriever
    retrieved_products = [
        {
            "productId": "PROD-001",
            "name": "Pro Wireless Headphones",
            "category": "Electronics",
            "price": 299.99,
            "rating": 4.8,
            "reviews": 1250,
            "stock": 45,
            "features": "noise-cancelling,bluetooth,40hr-battery"
        },
        {
            "productId": "PROD-002", 
            "name": "Ultra HD Monitor 27\"",
            "category": "Electronics",
            "price": 549.99,
            "rating": 4.6,
            "reviews": 890,
            "stock": 12,
            "features": "4k,144hz,hdr"
        },
        {
            "productId": "PROD-003",
            "name": "Ergonomic Keyboard",
            "category": "Accessories",
            "price": 149.99,
            "rating": 4.5,
            "reviews": 2100,
            "stock": 78,
            "features": "mechanical,rgb,wireless"
        },
        {
            "productId": "PROD-004",
            "name": "USB-C Hub 10-in-1",
            "category": "Accessories",
            "price": 79.99,
            "rating": 4.3,
            "reviews": 3400,
            "stock": 150,
            "features": "hdmi,usb3,sd-card,ethernet"
        },
        {
            "productId": "PROD-005",
            "name": "Laptop Stand Adjustable",
            "category": "Accessories",
            "price": 59.99,
            "rating": 4.7,
            "reviews": 890,
            "stock": 200,
            "features": "aluminum,adjustable,foldable"
        },
    ]
    
    # User's query
    user_query = "I need headphones with good battery life for my home office"
    
    print(f"\n🔍 User Query: \"{user_query}\"")
    print(f"\n📦 Retrieved {len(retrieved_products)} relevant products")
    
    # Convert retrieved products to TOON
    toon_context = json_to_toon(retrieved_products)
    
    # Compare context sizes
    json_context = json.dumps(retrieved_products)
    json_size = len(json_context)
    toon_size = len(toon_context)
    savings_pct = (1 - toon_size / json_size) * 100
    
    print(f"\n📊 Context Size Comparison:")
    print(f"   JSON context: {json_size:,} characters")
    print(f"   TOON context: {toon_size:,} characters")
    print(f"   Savings:      {savings_pct:.1f}%")
    
    # Build the RAG prompt with TOON context
    rag_prompt = f"""You are a helpful shopping assistant. Based on the user's query and the available products, 
provide a personalized recommendation.

USER QUERY: {user_query}

AVAILABLE PRODUCTS (TOON format - schema on first line, pipe-delimited values):
{toon_context}

Please:
1. Recommend the best matching product(s)
2. Explain why they match the user's needs
3. Mention any alternatives
4. Note any concerns (stock levels, price, etc.)"""

    print("\n📝 RAG Prompt with TOON Context:")
    print("-" * 60)
    print(rag_prompt)
    print("-" * 60)
    
    # Show what the JSON version would look like
    json_prompt_size = len(f"...{json_context}...")
    toon_prompt_size = len(f"...{toon_context}...")
    
    print(f"\n💰 Token Cost Implications:")
    print(f"   At 1000 queries/day with 10 products each:")
    json_daily = 1000 * json_size
    toon_daily = 1000 * toon_size
    print(f"   - JSON: {json_daily:,} chars/day")
    print(f"   - TOON: {toon_daily:,} chars/day")
    print(f"   - Daily savings: {json_daily - toon_daily:,} chars ({savings_pct:.0f}%)")


def batch_rag_example():
    """Example of batch RAG processing with TOON."""
    
    print("\n" + "=" * 60)
    print("BATCH RAG: Processing Multiple Queries Efficiently")
    print("=" * 60)
    
    # Simulate a batch of user queries with their retrieved contexts
    queries_with_context = [
        {
            "query": "affordable laptop for students",
            "products": [
                {"id": "L001", "name": "Student Chromebook", "price": 299, "ram": "4GB"},
                {"id": "L002", "name": "Budget Windows Laptop", "price": 449, "ram": "8GB"},
            ]
        },
        {
            "query": "gaming mouse with extra buttons",
            "products": [
                {"id": "M001", "name": "Pro Gaming Mouse", "price": 79, "buttons": 12},
                {"id": "M002", "name": "MMO Gaming Mouse", "price": 99, "buttons": 20},
                {"id": "M003", "name": "Wireless Gaming Mouse", "price": 129, "buttons": 8},
            ]
        },
        {
            "query": "quiet mechanical keyboard",
            "products": [
                {"id": "K001", "name": "Silent Mechanical", "price": 159, "switch": "silent-red"},
                {"id": "K002", "name": "Office Mechanical", "price": 129, "switch": "brown"},
            ]
        },
    ]
    
    total_json_size = 0
    total_toon_size = 0
    
    print("\n📊 Batch Processing Results:\n")
    print(f"{'Query':<35} {'JSON':<12} {'TOON':<12} {'Savings':<10}")
    print("-" * 70)
    
    for item in queries_with_context:
        query = item["query"][:32] + "..." if len(item["query"]) > 32 else item["query"]
        products = item["products"]
        
        json_size = len(json.dumps(products))
        toon_size = len(json_to_toon(products))
        savings = (1 - toon_size / json_size) * 100
        
        total_json_size += json_size
        total_toon_size += toon_size
        
        print(f"{query:<35} {json_size:<12,} {toon_size:<12,} {savings:.1f}%")
    
    print("-" * 70)
    total_savings = (1 - total_toon_size / total_json_size) * 100
    print(f"{'TOTAL':<35} {total_json_size:<12,} {total_toon_size:<12,} {total_savings:.1f}%")
    
    print(f"\n✨ Total batch savings: {total_json_size - total_toon_size:,} characters")


if __name__ == "__main__":
    simulate_rag_with_toon()
    batch_rag_example()
    
    print("\n" + "=" * 60)
    print("💡 Key Takeaways:")
    print("   - TOON is ideal for RAG context injection")
    print("   - Savings compound with larger datasets")
    print("   - LLMs parse TOON just as accurately as JSON")
    print("   - Lower token costs = lower API bills")
    print("=" * 60)
