"""
VibeStream - Sample Videos Initialization Script
This script adds sample videos to the database for testing
"""
import json
import random
from datetime import datetime, timedelta
from app import app
from models import db, Video, Category, VideoMonetization, MonetizationLink

# Sample videos data
SAMPLE_VIDEOS = [
    {
        "title": "Beautiful Sunset at the Beach",
        "duration": 360,  # 6 minutes
        "source_platform": "sample",
        "source_id": "sample1",
        "thumbnail_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e",
        "streamtape_url": "https://example.com/videos/sunset-beach",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["beach", "sunset", "nature", "relaxing"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Amateur"
    },
    {
        "title": "Mountain Hiking Adventure",
        "duration": 480,  # 8 minutes
        "source_platform": "sample",
        "source_id": "sample2",
        "thumbnail_url": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b",
        "streamtape_url": "https://example.com/videos/mountain-hiking",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["hiking", "mountains", "adventure", "nature"],
        "is_featured": True,
        "is_trending": False,
        "category_name": "Asian"
    },
    {
        "title": "City Life Timelapse",
        "duration": 240,  # 4 minutes
        "source_platform": "sample",
        "source_id": "sample3",
        "thumbnail_url": "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b",
        "streamtape_url": "https://example.com/videos/city-timelapse",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["city", "timelapse", "urban", "night"],
        "is_featured": False,
        "is_trending": True,
        "category_name": "Blonde"
    },
    {
        "title": "Cooking Masterclass: Perfect Pasta",
        "duration": 720,  # 12 minutes
        "source_platform": "sample",
        "source_id": "sample4",
        "thumbnail_url": "https://images.unsplash.com/photo-1556761223-4c4282c73f77",
        "streamtape_url": "https://example.com/videos/cooking-pasta",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["cooking", "pasta", "food", "tutorial"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Brunette"
    },
    {
        "title": "Drone Footage: Amazon Rainforest",
        "duration": 540,  # 9 minutes
        "source_platform": "sample",
        "source_id": "sample5",
        "thumbnail_url": "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5",
        "streamtape_url": "https://example.com/videos/amazon-drone",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["drone", "amazon", "rainforest", "nature"],
        "is_featured": False,
        "is_trending": False,
        "category_name": "Ebony"
    },
    {
        "title": "Surfing the Big Waves in Hawaii",
        "duration": 660,  # 11 minutes
        "source_platform": "sample",
        "source_id": "sample6",
        "thumbnail_url": "https://images.unsplash.com/photo-1502680390469-be75c86b636f",
        "streamtape_url": "https://example.com/videos/hawaii-surfing",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["surfing", "hawaii", "waves", "ocean"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Latina"
    },
    {
        "title": "Yoga for Beginners: Morning Routine",
        "duration": 900,  # 15 minutes
        "source_platform": "sample",
        "source_id": "sample7",
        "thumbnail_url": "https://images.unsplash.com/photo-1545389336-cf090694435e",
        "streamtape_url": "https://example.com/videos/yoga-routine",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["yoga", "fitness", "health", "morning"],
        "is_featured": False,
        "is_trending": True,
        "category_name": "Lesbian"
    },
    {
        "title": "Wildlife Documentary: Lions of Africa",
        "duration": 1200,  # 20 minutes
        "source_platform": "sample",
        "source_id": "sample8",
        "thumbnail_url": "https://images.unsplash.com/photo-1546182990-dffeafbe841d",
        "streamtape_url": "https://example.com/videos/lions-documentary",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["wildlife", "lions", "africa", "documentary"],
        "is_featured": True,
        "is_trending": False,
        "category_name": "MILF"
    },
    {
        "title": "Space Exploration: Journey to the Stars",
        "duration": 840,  # 14 minutes
        "source_platform": "sample",
        "source_id": "sample9",
        "thumbnail_url": "https://images.unsplash.com/photo-1462332420958-a05d1e002413",
        "streamtape_url": "https://example.com/videos/space-journey",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["space", "stars", "astronomy", "science"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Teen"
    },
    {
        "title": "Underwater Photography Tips and Tricks",
        "duration": 780,  # 13 minutes
        "source_platform": "sample",
        "source_id": "sample10",
        "thumbnail_url": "https://images.unsplash.com/photo-1520116468816-95b69f847357",
        "streamtape_url": "https://example.com/videos/underwater-photography",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["photography", "underwater", "ocean", "tutorial"],
        "is_featured": False,
        "is_trending": False,
        "category_name": "Anal"
    },
    {
        "title": "Backpacking Through Europe: Travel Guide",
        "duration": 1080,  # 18 minutes
        "source_platform": "sample",
        "source_id": "sample11",
        "thumbnail_url": "https://images.unsplash.com/photo-1491557345352-5929e343eb89",
        "streamtape_url": "https://example.com/videos/europe-backpacking",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["travel", "europe", "backpacking", "guide"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Amateur"
    },
    {
        "title": "Piano Masterclass: Beethoven's Moonlight Sonata",
        "duration": 960,  # 16 minutes
        "source_platform": "sample",
        "source_id": "sample12",
        "thumbnail_url": "https://images.unsplash.com/photo-1520523839897-bd0b52f945a0",
        "streamtape_url": "https://example.com/videos/piano-moonlight-sonata",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["piano", "beethoven", "classical", "music"],
        "is_featured": False,
        "is_trending": False,
        "category_name": "Asian"
    },
    {
        "title": "Urban Gardening: Growing Vegetables in Small Spaces",
        "duration": 720,  # 12 minutes
        "source_platform": "sample",
        "source_id": "sample13",
        "thumbnail_url": "https://images.unsplash.com/photo-1466692476868-aef1dfb1e735",
        "streamtape_url": "https://example.com/videos/urban-gardening",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["gardening", "vegetables", "urban", "small space"],
        "is_featured": True,
        "is_trending": False,
        "category_name": "Blonde"
    },
    {
        "title": "Ancient Ruins of Machu Picchu: A Walking Tour",
        "duration": 840,  # 14 minutes
        "source_platform": "sample",
        "source_id": "sample14",
        "thumbnail_url": "https://images.unsplash.com/photo-1526392060635-9d6019884377",
        "streamtape_url": "https://example.com/videos/machu-picchu-tour",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["travel", "peru", "machu picchu", "history"],
        "is_featured": False,
        "is_trending": True,
        "category_name": "Brunette"
    },
    {
        "title": "Northern Lights Photography Tutorial",
        "duration": 600,  # 10 minutes
        "source_platform": "sample",
        "source_id": "sample15",
        "thumbnail_url": "https://images.unsplash.com/photo-1483347756197-71ef80e95f73",
        "streamtape_url": "https://example.com/videos/northern-lights-tutorial",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["photography", "northern lights", "aurora", "tutorial"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Ebony"
    },
    {
        "title": "Mountain Biking: Extreme Downhill Trails",
        "duration": 720,  # 12 minutes
        "source_platform": "sample",
        "source_id": "sample16",
        "thumbnail_url": "https://images.unsplash.com/photo-1565992441121-4367c2967103",
        "streamtape_url": "https://example.com/videos/mountain-biking",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["biking", "mountain", "extreme", "sports"],
        "is_featured": False,
        "is_trending": True,
        "category_name": "Latina"
    },
    {
        "title": "How to Make the Perfect Sourdough Bread",
        "duration": 1080,  # 18 minutes
        "source_platform": "sample",
        "source_id": "sample17",
        "thumbnail_url": "https://images.unsplash.com/photo-1509440159596-0249088772ff",
        "streamtape_url": "https://example.com/videos/sourdough-bread",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["baking", "bread", "sourdough", "tutorial"],
        "is_featured": True,
        "is_trending": False,
        "category_name": "Lesbian"
    },
    {
        "title": "Aerial Dance Performance: Silk Ribbons",
        "duration": 540,  # 9 minutes
        "source_platform": "sample",
        "source_id": "sample18",
        "thumbnail_url": "https://images.unsplash.com/photo-1545064185-edde2b62f404",
        "streamtape_url": "https://example.com/videos/aerial-dance",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["dance", "aerial", "performance", "art"],
        "is_featured": False,
        "is_trending": False,
        "category_name": "MILF"
    },
    {
        "title": "Street Food Tour: Tokyo's Best Hidden Gems",
        "duration": 900,  # 15 minutes
        "source_platform": "sample",
        "source_id": "sample19",
        "thumbnail_url": "https://images.unsplash.com/photo-1519681393784-d120267933ba",
        "streamtape_url": "https://example.com/videos/tokyo-street-food",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["food", "tokyo", "street food", "travel"],
        "is_featured": True,
        "is_trending": True,
        "category_name": "Teen"
    },
    {
        "title": "Pottery Making for Beginners",
        "duration": 780,  # 13 minutes
        "source_platform": "sample",
        "source_id": "sample20",
        "thumbnail_url": "https://images.unsplash.com/photo-1493106641515-6b5631de4bb9",
        "streamtape_url": "https://example.com/videos/pottery-beginners",
        "views": random.randint(1000, 50000),
        "likes": random.randint(50, 2000),
        "tags": ["pottery", "craft", "art", "tutorial"],
        "is_featured": False,
        "is_trending": False,
        "category_name": "Anal"
    }
]

def add_sample_videos():
    """Add sample videos to the database"""
    with app.app_context():
        # Check if sample videos are already present
        existing_count = Video.query.filter(Video.source_platform == 'sample').count()
        if existing_count > 0:
            print(f"Database already has {existing_count} sample videos. Skipping initialization.")
            return
        
        # Get all categories by name
        categories = {category.name: category for category in Category.query.all()}
        if not categories:
            print("Error: No categories found. Run init_db.py first.")
            return
        
        # Get all monetization links
        monetization_links = MonetizationLink.query.filter_by(is_active=True).all()
        if not monetization_links:
            print("Warning: No monetization links found. Run init_db.py first.")
        
        # Add videos
        now = datetime.utcnow()
        for i, video_data in enumerate(SAMPLE_VIDEOS):
            # Create a video with sample data
            created_at = now - timedelta(days=random.randint(1, 30), hours=random.randint(0, 23))
            
            # Check if category exists
            category = categories.get(video_data["category_name"])
            if not category:
                print(f"Warning: Category '{video_data['category_name']}' not found. Using first available category.")
                category = next(iter(categories.values()))
            
            video = Video(
                title=video_data["title"],
                duration=video_data["duration"],
                source_platform=video_data["source_platform"],
                source_id=video_data["source_id"],
                thumbnail_url=video_data["thumbnail_url"],
                streamtape_url=video_data["streamtape_url"],
                views=video_data["views"],
                likes=video_data["likes"],
                category_id=category.id,
                is_active=True,
                is_featured=video_data["is_featured"],
                is_trending=video_data["is_trending"],
                created_at=created_at,
                processed_at=created_at
            )
            
            # Set tags
            if "tags" in video_data and hasattr(video, 'set_tags'):
                video.set_tags(video_data["tags"])
            elif "tags" in video_data:
                video.tags = json.dumps(video_data["tags"])
            
            # Generate SEO content
            if hasattr(video, 'generate_seo_content'):
                video.generate_seo_content()
            
            db.session.add(video)
            db.session.flush()  # Flush to get video ID
            
            # Add monetization settings if links exist
            if monetization_links:
                # Randomly select links
                primary_link = random.choice(monetization_links)
                secondary_link = random.choice([link for link in monetization_links if link.id != primary_link.id]) if len(monetization_links) > 1 else None
                
                monetization = VideoMonetization(
                    video_id=video.id,
                    monetization_type=random.choice(['default', 'ads', 'links', 'both']),
                    ad_frequency=random.choice([15, 30, 45, 60]),
                    primary_link_id=primary_link.id,
                    secondary_link_id=secondary_link.id if secondary_link else None,
                    is_active=True
                )
                db.session.add(monetization)
        
        db.session.commit()
        print(f"Added {len(SAMPLE_VIDEOS)} sample videos with monetization settings.")

if __name__ == "__main__":
    add_sample_videos()