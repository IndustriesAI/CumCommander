"""
Crux - User Analyzer
Analyzes user behavior and generates user analytics
"""
import logging
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import Counter, defaultdict

from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_, and_

from crux.config import crux_config
from crux.database import get_db_session
from crux.models.analytics import UserAnalytics, ViewEvent, EngagementEvent
from models import User, Video, Category

# Configure logger
logger = logging.getLogger('crux.analyzers.user')


class UserAnalyzer:
    """Analyze user behavior and generate user analytics"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def calculate_user_analytics(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Calculate analytics for a single user
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with analytics data or None if error
        """
        try:
            # Get user
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                logger.error(f"User not found: {user_id}")
                return None
            
            # Get view events
            view_events = self.db.query(ViewEvent).filter(ViewEvent.user_id == user_id).all()
            
            # Get engagement events
            engagement_events = self.db.query(EngagementEvent).filter(EngagementEvent.user_id == user_id).all()
            
            # Calculate metrics
            videos_watched = len(set(event.video_id for event in view_events))
            total_watch_time = sum(event.watch_duration or 0 for event in view_events)
            
            # Get engagement counts
            likes_given = len([e for e in engagement_events if e.event_type == 'like'])
            comments_made = len([e for e in engagement_events if e.event_type == 'comment'])
            shares_made = len([e for e in engagement_events if e.event_type == 'share'])
            
            # Get favorite categories
            category_counters = defaultdict(int)
            for event in view_events:
                video = self.db.query(Video).filter(Video.id == event.video_id).first()
                if video and video.category_id:
                    category_counters[video.category_id] += 1
            
            top_category_ids = [category_id for category_id, _ in sorted(category_counters.items(), key=lambda x: x[1], reverse=True)[:3]]
            favorite_categories = {}
            for category_id in top_category_ids:
                category = self.db.query(Category).filter(Category.id == category_id).first()
                if category:
                    favorite_categories[category.id] = {
                        'name': category.name,
                        'count': category_counters[category_id]
                    }
            
            # Calculate activity hours
            hour_counters = defaultdict(int)
            for event in view_events:
                if event.created_at:
                    hour = event.created_at.hour
                    hour_counters[hour] += 1
            
            peak_activity_hours = {str(hour): count for hour, count in hour_counters.items()}
            
            # Calculate scores
            activity_score = self._calculate_activity_score(videos_watched, total_watch_time, likes_given, comments_made, shares_made)
            loyalty_score = self._calculate_loyalty_score(view_events)
            
            return {
                'user_id': user_id,
                'videos_watched': videos_watched,
                'total_watch_time': total_watch_time,
                'likes_given': likes_given,
                'comments_made': comments_made,
                'shares_made': shares_made,
                'favorite_categories': favorite_categories,
                'peak_activity_hours': peak_activity_hours,
                'activity_score': activity_score,
                'loyalty_score': loyalty_score
            }
        
        except Exception as e:
            logger.error(f"Error calculating user analytics for user {user_id}: {e}")
            return None
    
    def _calculate_activity_score(self, videos_watched, total_watch_time, likes, comments, shares):
        """Calculate user activity score (0-100)"""
        # Base score from watch time (1 hour = 3600 seconds)
        watch_time_score = min(total_watch_time / 3600, 10) * 5  # Max 50 points for 10 hours
        
        # Video count score
        video_count_score = min(videos_watched / 20, 1) * 20  # Max 20 points for 20 videos
        
        # Engagement score
        engagement_count = likes + comments * 2 + shares * 3
        engagement_score = min(engagement_count / 30, 1) * 30  # Max 30 points for 30 engagement points
        
        # Total score
        score = watch_time_score + video_count_score + engagement_score
        
        return min(max(score, 0), 100)
    
    def _calculate_loyalty_score(self, view_events):
        """Calculate user loyalty score (0-100)"""
        if not view_events:
            return 0
        
        # Check for events in the last 30 days
        now = datetime.now()
        days_with_activity = set()
        
        for event in view_events:
            if event.created_at:
                # Only count events in the last 30 days
                if (now - event.created_at).days <= 30:
                    days_with_activity.add(event.created_at.date())
        
        # Calculate loyalty based on days with activity
        days_active = len(days_with_activity)
        loyalty_score = (days_active / 30) * 100
        
        return min(max(loyalty_score, 0), 100)
    
    async def update_analytics(self, user_id: int, data: Dict[str, Any]) -> bool:
        """
        Update analytics for a user
        
        Args:
            user_id: User ID
            data: Analytics data
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if analytics exist
            analytics = self.db.query(UserAnalytics).filter(
                UserAnalytics.user_id == user_id
            ).first()
            
            if analytics:
                # Update existing analytics
                analytics.videos_watched = data['videos_watched']
                analytics.total_watch_time = data['total_watch_time']
                analytics.likes_given = data['likes_given']
                analytics.comments_made = data['comments_made']
                analytics.shares_made = data['shares_made']
                analytics.favorite_categories = data['favorite_categories']
                analytics.peak_activity_hours = data['peak_activity_hours']
                analytics.activity_score = data['activity_score']
                analytics.loyalty_score = data['loyalty_score']
                analytics.updated_at = datetime.now()
            else:
                # Create new analytics
                analytics = UserAnalytics(
                    user_id=user_id,
                    videos_watched=data['videos_watched'],
                    total_watch_time=data['total_watch_time'],
                    likes_given=data['likes_given'],
                    comments_made=data['comments_made'],
                    shares_made=data['shares_made'],
                    favorite_categories=data['favorite_categories'],
                    peak_activity_hours=data['peak_activity_hours'],
                    activity_score=data['activity_score'],
                    loyalty_score=data['loyalty_score'],
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                self.db.add(analytics)
            
            self.db.commit()
            return True
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating analytics for user {user_id}: {e}")
            return False
    
    async def analyze_users(self) -> None:
        """
        Analyze all active users
        """
        try:
            # Get active users
            users = self.db.query(User).filter(User.is_active == True).all()
            
            for user in users:
                # Calculate analytics
                analytics_data = await self.calculate_user_analytics(user.id)
                if analytics_data:
                    # Update analytics
                    await self.update_analytics(user.id, analytics_data)
            
            logger.info(f"Analyzed {len(users)} users")
        
        except Exception as e:
            logger.error(f"Error analyzing users: {e}")


async def analyze_user_behavior() -> None:
    """
    Analyze user behavior and generate analytics
    """
    db = get_db_session()
    try:
        analyzer = UserAnalyzer(db)
        await analyzer.analyze_users()
    
    except Exception as e:
        logger.error(f"Error analyzing user behavior: {e}")
    finally:
        db.close()