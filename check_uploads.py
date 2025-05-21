"""
VibeStream - Upload Results Checker
This script checks the database for the results of recent uploads
"""
import sys
from main import app
from models import db, Video

def check_latest_uploads(limit=3):
    """Check the most recent uploads in the database"""
    with app.app_context():
        # Get the most recent videos
        videos = db.session.query(Video).order_by(Video.id.desc()).limit(limit).all()
        
        print("\n===== RECENT UPLOAD RESULTS =====")
        
        for video in videos:
            print(f"\n----- Video ID: {video.id} -----")
            print(f"Title: {video.title}")
            print(f"Description: {video.description[:100]}...")
            
            # Check StreamTape info
            if hasattr(video, 'streamtape_id') and video.streamtape_id:
                print(f"\nStreamTape: ✓")
                print(f"  ID: {video.streamtape_id}")
                print(f"  URL: {video.streamtape_url}")
            else:
                print(f"\nStreamTape: ✗")
            
            # Check Mirrored.to info
            if hasattr(video, 'mirrored_id') and video.mirrored_id:
                print(f"\nMirrored.to: ✓")
                print(f"  ID: {video.mirrored_id}")
                print(f"  URL: {video.mirrored_url}")
            else:
                print(f"\nMirrored.to: ✗")
            
            # Check SEO info
            if hasattr(video, 'seo_title') and video.seo_title:
                print(f"\nSEO Content: ✓")
                print(f"  Title: {video.seo_title}")
            else:
                print(f"\nSEO Content: ✗")
            
            print("-" * 30)

if __name__ == "__main__":
    # Get limit from command line if provided
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    check_latest_uploads(limit)