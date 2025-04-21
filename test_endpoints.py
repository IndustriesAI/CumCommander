"""
VibeStream - Test API Endpoints
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"

def test_root_endpoint():
    """Test root endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        data = response.json()
        
        print("\n✅ Root Endpoint Test")
        print(f"Status Code: {response.status_code}")
        print(f"Message: {data['message']}")
        
        assert response.status_code == 200
        assert data["status"] == "ok"
        assert "VibeStream API is running" in data["message"]
        
        return True
    except Exception as e:
        print(f"\n❌ Root Endpoint Test Failed: {str(e)}")
        return False

def test_categories_endpoint():
    """Test categories endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/categories")
        data = response.json()
        
        print("\n✅ Categories Endpoint Test")
        print(f"Status Code: {response.status_code}")
        print(f"Total Categories: {len(data['data'])}")
        print(f"First Category: {data['data'][0]['name']}")
        
        assert response.status_code == 200
        assert data["status"] == "ok"
        assert isinstance(data["data"], list)
        assert len(data["data"]) > 0
        
        return True
    except Exception as e:
        print(f"\n❌ Categories Endpoint Test Failed: {str(e)}")
        return False

def test_videos_endpoint():
    """Test videos endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/videos")
        data = response.json()
        
        print("\n✅ Videos Endpoint Test")
        print(f"Status Code: {response.status_code}")
        print(f"Total Videos: {data['data']['total']}")
        print(f"First Video: {data['data']['items'][0]['title']}")
        
        assert response.status_code == 200
        assert data["status"] == "ok"
        assert isinstance(data["data"]["items"], list)
        assert len(data["data"]["items"]) > 0
        
        return True
    except Exception as e:
        print(f"\n❌ Videos Endpoint Test Failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("\n🚀 Starting API Tests...\n")
    
    tests = [
        test_root_endpoint,
        test_categories_endpoint,
        test_videos_endpoint
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n📊 Test Results:")
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {results.count(True)}")
    print(f"Failed: {results.count(False)}")
    
    if all(results):
        print("\n✅ All tests passed!\n")
        return 0
    else:
        print("\n❌ Some tests failed!\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())