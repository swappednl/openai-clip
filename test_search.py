#!/usr/bin/env python3
"""Test the search functionality with sample queries."""

from search import ImageSearchEngine

def test_queries():
    """Test the search engine with various queries."""
    # Initialize search engine
    print("Initializing search engine...")
    engine = ImageSearchEngine()

    # Test queries
    queries = [
        "comfortable office chair",
        "modern dining table",
        "outdoor garden furniture",
        "bed for bedroom",
        "elegant sofa"
    ]

    print("\n" + "="*80)
    print("Testing Image Search Engine")
    print("="*80)

    for query in queries:
        print(f"\nQuery: '{query}'")
        print("-" * 80)

        results = engine.search(query, top_k=3)

        for i, result in enumerate(results, 1):
            print(f"{i}. {result['image_path']}")
            print(f"   Category: {result['category']}, Similarity: {result['similarity']:.4f}")
        print()

if __name__ == "__main__":
    test_queries()
