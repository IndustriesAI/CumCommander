
#!/usr/bin/env python3
"""
Test script for HClips feed integration
"""
import requests
import json
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crux.collectors.hclips_collector import create_hclips_collector

def test_hclips_collector():
    """Test the HClips collector directly"""
    print("Testing HClips Collector...")
    
    # Create collector
    collector = create_hclips_collector({
        'rate_limit_delay': 1.0  # Faster for testing
    })
    
    # Test with a few categories
    test_categories = ["Amateur", "Asian", "Blonde", "MILF"]
    
    print(f"Fetching feed for categories: {', '.join(test_categories)}")
    results = collector.get_promo_feed(
        categories=test_categories,
        limit=10  # Small limit for testing
    )
    
    if results.get('success'):
        print(f"✅ Successfully fetched {results['count']} videos")
        
        # Show first few videos
        for i, video in enumerate(results['videos'][:3]):
            print(f"\nVideo {i+1}:")
            print(f"  ID: {video['id']}")
            print(f"  Title: {video['title']}")
            print(f"  URL: {video['video_url']}")
            print(f"  Embed: {video['embed_url']}")
    else:
        print(f"❌ Failed to fetch feed: {results.get('error')}")
        return False
    
    return True

def test_api_endpoints():
    """Test the API endpoints (requires running server)"""
    print("\nTesting API Endpoints...")
    
    base_url = "http://localhost:5000"
    
    # Test categories endpoint
    try:
        response = requests.get(f"{base_url}/api/hclips/categories")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Categories endpoint: {data['count']} categories available")
        else:
            print(f"❌ Categories endpoint failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Could not test API endpoints (server not running?): {e}")
        return False
    
    return True

def main():
    """Main test function"""
    print("HClips Feed Integration Test")
    print("=" * 40)
    
    # Test collector
    collector_success = test_hclips_collector()
    
    # Test API endpoints
    api_success = test_api_endpoints()
    
    print("\n" + "=" * 40)
    print("Test Results:")
    print(f"Collector: {'✅ PASS' if collector_success else '❌ FAIL'}")
    print(f"API:       {'✅ PASS' if api_success else '⚠️  SKIP (server not running)'}")
    
    if collector_success:
        print("\n🎉 HClips feed integration is working!")
        print("\nUsage examples:")
        print("1. GET /api/hclips/categories - List all available categories")
        print("2. GET /api/hclips/feed/promo?categories=Amateur,Asian&limit=100")
        print("3. GET /api/hclips/feed/all-categories?limit=500")
    else:
        print("\n❌ Integration test failed!")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
