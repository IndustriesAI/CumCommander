"""
VibeStream - EPorner Integration Example

This example demonstrates the integration of EPorner API with the VibeStream platform,
showing how to search, browse, and import videos from EPorner.
"""
import json
import sys
import time
import random
import os

# Import Crux components
sys.path.append('.') # Make sure we can import from the project root
from crux.collectors.eporner_collector import create_eporner_collector
from crux.collectors.streamtape_service import StreamtapeService
from crux.collectors.doodstream_service import DoodStreamService

def print_json(data):
    """Print JSON data in a readable format"""
    print(json.dumps(data, indent=2))
    print("=" * 80)

def demo_search():
    """Demonstrate searching for videos using EPorner"""
    print("\n===== DEMO: Searching for Videos =====")
    
    # Create the EPorner collector
    eporner = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Perform a search
    query = "nature"
    print(f"Searching for '{query}'...")
    
    results = eporner.search_videos(query=query, per_page=5)
    
    # Display results
    print(f"Found {len(results.get('videos', []))} videos")
    
    if results.get('videos'):
        print("\nSample video metadata:")
        video = results['videos'][0]
        print(f"Title: {video.get('title', 'No title')}")
        print(f"Duration: {video.get('length', 'Unknown')}")
        print(f"Thumbnail: {video.get('thumbnail', 'No thumbnail')}")
        print(f"ID: {video.get('id', 'No ID')}")
        print(f"URL: {video.get('url', 'No URL')}")
        
        # Return the first video ID for later examples
        return video.get('id')
    else:
        print("No videos found for the search query.")
        return None

def demo_categories():
    """Demonstrate browsing categories using EPorner"""
    print("\n===== DEMO: Browsing Categories =====")
    
    # Create the EPorner collector
    eporner = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Get available categories
    print("Fetching available categories...")
    
    results = eporner.get_available_categories()
    
    # Display results
    categories = results.get('categories', [])
    print(f"Found {len(categories)} categories")
    
    if categories:
        print("\nSample categories:")
        for i, category in enumerate(random.sample(categories, min(5, len(categories)))):
            print(f"{i+1}. {category.get('name', 'Unknown')}: {category.get('videos', 'Unknown')} videos")
        
        # Pick a random category to explore
        selected_category = random.choice(categories)
        print(f"\nExploring category: {selected_category.get('name', 'Unknown')}")
        
        videos = eporner.get_videos_by_category(
            category=selected_category.get('id'), 
            per_page=5
        )
        
        if videos.get('videos'):
            print(f"Found {len(videos.get('videos', []))} videos in this category")
            print("\nSample video from category:")
            video = videos['videos'][0]
            print(f"Title: {video.get('title', 'No title')}")
            print(f"Duration: {video.get('length', 'Unknown')}")
            print(f"Thumbnail: {video.get('thumbnail', 'No thumbnail')}")
            
            # Return the category ID for later examples
            return selected_category.get('id')
        else:
            print(f"No videos found in category {selected_category.get('name', 'Unknown')}")
            return None
    else:
        print("No categories found.")
        return None

def demo_video_details(video_id=None):
    """Demonstrate getting video details using EPorner"""
    print("\n===== DEMO: Getting Video Details =====")
    
    # Create the EPorner collector
    eporner = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    if not video_id:
        # Get trending videos instead
        print("No video ID provided, fetching from trending videos...")
        trending = eporner.get_trending_videos(per_page=5)
        
        if trending.get('videos'):
            video_id = trending['videos'][0].get('id')
            print(f"Selected trending video with ID: {video_id}")
        else:
            print("No trending videos found. Cannot continue demo.")
            return None
    
    # Get video details
    print(f"Fetching details for video ID: {video_id}")
    
    video = eporner.get_video_by_id(video_id)
    
    # Display results
    if video:
        print("\nVideo Details:")
        print(f"Title: {video.get('title', 'No title')}")
        print(f"Duration: {video.get('length', 'Unknown')}")
        print(f"Views: {video.get('views', 'Unknown')}")
        print(f"Rating: {video.get('rating', 'Unknown')}")
        print(f"Added: {video.get('added', 'Unknown')}")
        
        # Display available streaming options
        if 'streams' in video:
            print("\nAvailable Streaming Options:")
            for quality, url in video.get('streams', {}).items():
                print(f"- {quality}: {url[:50]}...")
        
        return video
    else:
        print(f"No details found for video ID: {video_id}")
        return None

def demo_import(video_id=None):
    """Demonstrate importing a video from EPorner to hosting providers"""
    print("\n===== DEMO: Importing Video to Hosting Providers =====")
    
    # Check if API credentials are available
    streamtape_login = os.environ.get('STREAMTAPE_LOGIN')
    streamtape_key = os.environ.get('STREAMTAPE_KEY')
    doodstream_key = os.environ.get('DOODSTREAM_API_KEY')
    
    if not (streamtape_login and streamtape_key and doodstream_key):
        print("API credentials not found in environment variables.")
        print("Skipping import demo - this would fail without proper credentials.")
        return None
    
    # Create the EPorner collector
    eporner = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Create hosting provider services
    streamtape = StreamtapeService(streamtape_login, streamtape_key)
    doodstream = DoodStreamService(doodstream_key)
    
    if not video_id:
        # Get trending videos instead
        print("No video ID provided, fetching from trending videos...")
        trending = eporner.get_trending_videos(per_page=5)
        
        if trending.get('videos'):
            video_id = trending['videos'][0].get('id')
            print(f"Selected trending video with ID: {video_id}")
        else:
            print("No trending videos found. Cannot continue demo.")
            return None
    
    # Get video details including streams
    print(f"Fetching details for video ID: {video_id}")
    video = eporner.get_video_by_id(video_id)
    
    if not video or 'streams' not in video:
        print("No video or streaming details found. Cannot continue demo.")
        return None
    
    # Select the highest quality stream
    stream_url = None
    for quality in ['1080', '720', '480', '360', '240']:
        if quality in video.get('streams', {}):
            stream_url = video['streams'][quality]
            print(f"Selected {quality}p stream.")
            break
    
    if not stream_url:
        print("No suitable stream found. Cannot continue demo.")
        return None
    
    # Import to StreamTape
    print("\nImporting to StreamTape...")
    try:
        streamtape_result = streamtape.remote_upload(
            url=stream_url,
            folder=None,
            name=f"{video.get('title', 'EPorner Video')} - {video_id}"
        )
        print("StreamTape import initiated:")
        print(f"- Upload ID: {streamtape_result.get('id', 'Unknown')}")
        print(f"- Status: {streamtape_result.get('status', 'Unknown')}")
    except Exception as e:
        print(f"Error importing to StreamTape: {e}")
        streamtape_result = None
    
    # Import to DoodStream
    print("\nImporting to DoodStream...")
    try:
        doodstream_result = doodstream.remote_upload(
            url=stream_url,
            return_type="json"
        )
        print("DoodStream import initiated:")
        print(f"- File Code: {doodstream_result.get('file_code', 'Unknown')}")
        print(f"- Status: {doodstream_result.get('status', 'Unknown')}")
    except Exception as e:
        print(f"Error importing to DoodStream: {e}")
        doodstream_result = None
    
    # Return combined results
    return {
        'video': video,
        'uploads': {
            'streamtape': streamtape_result,
            'doodstream': doodstream_result
        }
    }

def main():
    """Run all demonstration examples"""
    print("=" * 80)
    print("EPorner Integration Example")
    print("=" * 80)
    
    # Handle specific command line arguments
    if len(sys.argv) > 1:
        example = sys.argv[1].lower()
        video_id = sys.argv[2] if len(sys.argv) > 2 else None
        
        if example == "search":
            demo_search()
        elif example == "categories":
            demo_categories()
        elif example == "video":
            demo_video_details(video_id)
        elif example == "import":
            demo_import(video_id)
        else:
            print(f"Unknown example: {example}")
            print("Available examples: search, categories, video, import")
    else:
        # Run the full sequence of examples
        print("Running full demo sequence...")
        
        # Run search demo and get a video ID
        video_id = demo_search()
        
        # Short delay between API calls
        time.sleep(1)
        
        # Run categories demo
        category_id = demo_categories()
        
        # Short delay between API calls
        time.sleep(1)
        
        # Run video details demo with the video ID from search
        if video_id:
            demo_video_details(video_id)
        else:
            demo_video_details()
        
        # Short delay between API calls
        time.sleep(1)
        
        # Run import demo with the video ID from search
        if video_id:
            demo_import(video_id)
        else:
            demo_import()
    
    print("\n" + "=" * 80)
    print("EPorner integration examples completed")
    print("=" * 80)

if __name__ == "__main__":
    main()