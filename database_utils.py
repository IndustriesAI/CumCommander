
#!/usr/bin/env python3
"""
VibeStream - Database Utilities for Replit
Combines SQLite and Replit Key-Value Store for optimal performance
"""
import sqlite3
import json
from datetime import datetime
from replit import db as replit_db
import logging

logger = logging.getLogger(__name__)

class ReplotDatabaseManager:
    def __init__(self, db_path="instance/vibestream.db"):
        self.db_path = db_path
        
    def get_connection(self):
        """Get optimized SQLite connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        
        # Apply optimizations
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
        conn.execute("PRAGMA cache_size = 10000")
        
        return conn
        
    def cache_to_replit_db(self, key, data, expire_minutes=60):
        """Cache data to Replit Key-Value Store"""
        try:
            cache_data = {
                "data": data,
                "cached_at": datetime.now().isoformat(),
                "expire_minutes": expire_minutes
            }
            replit_db[f"cache_{key}"] = json.dumps(cache_data)
        except Exception as e:
            logger.warning(f"Failed to cache to Replit DB: {e}")
            
    def get_from_replit_cache(self, key):
        """Get cached data from Replit Key-Value Store"""
        try:
            cache_key = f"cache_{key}"
            if cache_key in replit_db:
                cache_data = json.loads(replit_db[cache_key])
                
                # Check if expired
                cached_at = datetime.fromisoformat(cache_data["cached_at"])
                expire_minutes = cache_data.get("expire_minutes", 60)
                
                if (datetime.now() - cached_at).total_seconds() < (expire_minutes * 60):
                    return cache_data["data"]
                else:
                    # Expired, remove from cache
                    del replit_db[cache_key]
                    
        except Exception as e:
            logger.warning(f"Failed to get from Replit cache: {e}")
            
        return None
        
    def get_trending_videos(self, limit=10):
        """Get trending videos with caching"""
        cache_key = "trending_videos"
        cached = self.get_from_replit_cache(cache_key)
        
        if cached:
            return cached
            
        # Query database
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT id, title, thumbnail_url, views, likes, duration
        FROM videos 
        WHERE is_active = 1 AND views > 500
        ORDER BY views DESC, likes DESC
        LIMIT ?
        """, (limit,))
        
        videos = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        # Cache for 30 minutes
        self.cache_to_replit_db(cache_key, videos, 30)
        
        return videos
        
    def get_featured_videos(self, limit=6):
        """Get featured videos with caching"""
        cache_key = "featured_videos"
        cached = self.get_from_replit_cache(cache_key)
        
        if cached:
            return cached
            
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT id, title, thumbnail_url, views, likes, duration
        FROM videos 
        WHERE is_active = 1 AND is_featured = 1
        ORDER BY created_at DESC
        LIMIT ?
        """, (limit,))
        
        videos = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        # Cache for 1 hour
        self.cache_to_replit_db(cache_key, videos, 60)
        
        return videos
        
    def update_video_stats(self, video_id, increment_views=False, increment_likes=False):
        """Update video statistics efficiently"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        if increment_views:
            updates.append("views = views + 1")
        if increment_likes:
            updates.append("likes = likes + 1")
            
        if updates:
            query = f"UPDATE videos SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, (video_id,))
            conn.commit()
            
            # Clear related caches
            self.clear_video_caches()
            
        conn.close()
        
    def clear_video_caches(self):
        """Clear video-related caches"""
        cache_keys = ["trending_videos", "featured_videos", "newest_videos"]
        for key in cache_keys:
            cache_key = f"cache_{key}"
            if cache_key in replit_db:
                del replit_db[cache_key]
                
    def get_app_stats(self):
        """Get application statistics"""
        cache_key = "app_stats"
        cached = self.get_from_replit_cache(cache_key)
        
        if cached:
            return cached
            
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get counts
        cursor.execute("SELECT COUNT(*) FROM videos WHERE is_active = 1")
        total_videos = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM categories WHERE is_active = 1")
        total_categories = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(views) FROM videos WHERE is_active = 1")
        total_views = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
        total_users = cursor.fetchone()[0]
        
        conn.close()
        
        stats = {
            "total_videos": total_videos,
            "total_categories": total_categories,
            "total_views": total_views,
            "total_users": total_users,
            "updated_at": datetime.now().isoformat()
        }
        
        # Cache for 15 minutes
        self.cache_to_replit_db(cache_key, stats, 15)
        
        return stats

# Global instance
db_manager = ReplotDatabaseManager()
