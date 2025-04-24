"""
Test script for EPorner API routes.

This script simulates HTTP requests to the EPorner API endpoints to verify functionality.
"""
import json
import sys
import requests
import random

# API endpoint base URL
# Change this to your actual server URL if different
BASE_URL = "http://localhost:5000/api/eporner"

def print_json(data):
    """Print JSON data in a readable format"""
    print(json.dumps(data, indent=2))
    print("=" * 80)

def test_search_videos():
    """Test the search endpoint"""
    print("\n📌 Testing search endpoint...")
    
    # Test with a simple query
    query = "nature"
    url = f"{BASE_URL}/search?q={query}&per_page=5"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Search for '{query}' successful")
        print(f"Found {len(data.get('videos', []))} videos")
        if data.get('videos'):
            print("First video:")
            print_json(data['videos'][0])
        else:
            print("No videos found")
        
        return data
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in search request: {e}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def test_trending_videos():
    """Test the trending videos endpoint"""
    print("\n📌 Testing trending videos endpoint...")
    
    url = f"{BASE_URL}/trending?per_page=5"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        print("✅ Trending videos request successful")
        print(f"Found {len(data.get('videos', []))} videos")
        if data.get('videos'):
            print("First trending video:")
            print_json(data['videos'][0])
        else:
            print("No trending videos found")
        
        return data
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in trending videos request: {e}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def test_categories():
    """Test the categories endpoint"""
    print("\n📌 Testing categories endpoint...")
    
    url = f"{BASE_URL}/categories"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        print("✅ Categories request successful")
        print(f"Found {len(data.get('categories', []))} categories")
        if data.get('categories'):
            # Print first 5 categories
            print("First 5 categories:")
            for category in data['categories'][:5]:
                print(f"- {category['name']} ({category['id']}): {category.get('videos', 'N/A')} videos")
            
            # Return a random category for further testing
            return random.choice(data['categories'])
        else:
            print("No categories found")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in categories request: {e}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def test_videos_by_category(category=None):
    """Test the videos by category endpoint"""
    print("\n📌 Testing videos by category endpoint...")
    
    if not category:
        category_data = test_categories()
        if not category_data:
            print("❌ Cannot test videos by category without category data")
            return None
        category = category_data.get('id')
    
    url = f"{BASE_URL}/categories/{category}?per_page=5"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Videos for category '{category}' request successful")
        print(f"Found {len(data.get('videos', []))} videos")
        if data.get('videos'):
            print("First video in category:")
            print_json(data['videos'][0])
            # Return a random video for further testing
            return random.choice(data['videos'])
        else:
            print("No videos found in this category")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in videos by category request: {e}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def test_video_details(video_id=None):
    """Test the video details endpoint"""
    print("\n📌 Testing video details endpoint...")
    
    if not video_id:
        # Try to get a video ID from trending videos
        trending_data = test_trending_videos()
        if trending_data and trending_data.get('videos'):
            video_id = trending_data['videos'][0].get('id')
        
        if not video_id:
            print("❌ Cannot test video details without a video ID")
            return None
    
    url = f"{BASE_URL}/video/{video_id}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Video details for ID '{video_id}' request successful")
        print("Video details:")
        print_json(data)
        
        return data
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in video details request: {e}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def test_import_video(video_id=None):
    """Test the import video endpoint"""
    print("\n📌 Testing import video endpoint...")
    
    if not video_id:
        # Try to get a video ID from trending videos
        trending_data = test_trending_videos()
        if trending_data and trending_data.get('videos'):
            video_id = trending_data['videos'][0].get('id')
        
        if not video_id:
            print("❌ Cannot test video import without a video ID")
            return None
    
    url = f"{BASE_URL}/import"
    data = {
        "video_id": video_id,
        "providers": ["streamtape", "doodstream"]
    }
    
    try:
        response = requests.post(url, json=data)
        response.raise_for_status()
        result = response.json()
        
        print(f"✅ Import of video ID '{video_id}' request successful")
        print("Import result:")
        print_json(result)
        
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ Error in import video request: {e}")
        if hasattr(e, 'response') and e.response:
            try:
                error_data = e.response.json()
                print(f"Error details: {error_data}")
            except json.JSONDecodeError:
                print(f"Response text: {e.response.text}")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON response from {url}")
        print(f"Response text: {response.text}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def main():
    """Run all API tests"""
    print("=" * 80)
    print("EPorner API Test Script")
    print("=" * 80)
    
    # Check command line arguments for specific tests
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()
        
        if test_name == "search":
            test_search_videos()
        elif test_name == "trending":
            test_trending_videos()
        elif test_name == "categories":
            test_categories()
        elif test_name == "category":
            category = sys.argv[2] if len(sys.argv) > 2 else None
            test_videos_by_category(category)
        elif test_name == "video":
            video_id = sys.argv[2] if len(sys.argv) > 2 else None
            test_video_details(video_id)
        elif test_name == "import":
            video_id = sys.argv[2] if len(sys.argv) > 2 else None
            test_import_video(video_id)
        else:
            print(f"Unknown test: {test_name}")
            print("Available tests: search, trending, categories, category, video, import")
    else:
        # Run all tests
        test_search_videos()
        test_trending_videos()
        test_categories()
        test_videos_by_category()
        test_video_details()
        test_import_video()
    
    print("\n" + "=" * 80)
    print("EPorner API tests completed")
    print("=" * 80)

if __name__ == "__main__":
    main()