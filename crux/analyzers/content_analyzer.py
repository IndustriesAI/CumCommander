"""
Crux - Content Analyzer
Analyzes video content performance and generates analytics
"""
import logging
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import Counter

from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_, and_

from crux.config import crux_config
from crux.database import get_db_session
from crux.models.analytics import ContentAnalytics, ViewEvent, EngagementEvent
from models import Video, Category

# Configure logger
logger = logging.getLogger('crux.analyzers.content')


class ContentAnalyzer:
    """Analyze video content and generate performance analytics"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def calculate_video_analytics(self, video_id: int) -> Optional[Dict[str, Any]]:
        """
        Calculate analytics for a single video
        
        Args:
            video_id: Video ID
            
        Returns:
            Dictionary with analytics data or None if error
        """
        try:
            # Get video
            video = self.db.query(Video).filter(Video.id == video_id).first()
            if not video:
                logger.error(f"Video not found: {video_id}")
                return None
            
            # Get view events
            view_events = self.db.query(ViewEvent).filter(ViewEvent.video_id == video_id).all()
            
            # Get engagement events
            engagement_events = self.db.query(EngagementEvent).filter(EngagementEvent.video_id == video_id).all()
            
            # Calculate metrics
            views = len(view_events)
            unique_viewers = len(set(event.session_id for event in view_events))
            
            # Get engagement counts
            likes = len([e for e in engagement_events if e.event_type == 'like'])
            shares = len([e for e in engagement_events if e.event_type == 'share'])
            comments = len([e for e in engagement_events if e.event_type == 'comment'])
            
            # Calculate watch metrics
            watch_durations = [event.watch_duration for event in view_events if event.watch_duration is not None]
            watch_percentages = [event.watch_percentage for event in view_events if event.watch_percentage is not None]
            completed_views = len([event for event in view_events if event.completed])
            
            average_watch_duration = sum(watch_durations) / len(watch_durations) if watch_durations else 0
            average_watch_percentage = sum(watch_percentages) / len(watch_percentages) if watch_percentages else 0
            completion_rate = completed_views / views if views > 0 else 0
            
            # Get top countries
            country_counts = Counter([event.country_code for event in view_events if event.country_code])
            top_countries = {country: count for country, count in country_counts.most_common(5)}
            
            # Calculate scores
            engagement_score = self._calculate_engagement_score(views, likes, shares, comments, unique_viewers)
            quality_score = self._calculate_quality_score(average_watch_percentage, completion_rate)
            monetization_score = self._calculate_monetization_score(views, engagement_score, quality_score)
            
            return {
                'video_id': video_id,
                'views': views,
                'unique_viewers': unique_viewers,
                'likes': likes,
                'shares': shares,
                'comments': comments,
                'average_watch_duration': average_watch_duration,
                'average_watch_percentage': average_watch_percentage,
                'completion_rate': completion_rate,
                'top_countries': top_countries,
                'engagement_score': engagement_score,
                'quality_score': quality_score,
                'monetization_score': monetization_score
            }
        
        except Exception as e:
            logger.error(f"Error calculating video analytics for video {video_id}: {e}")
            return None
    
    def _calculate_engagement_score(self, views, likes, shares, comments, unique_viewers):
        """Calculate engagement score (0-100)"""
        if views == 0:
            return 0
        
        # Calculate like, share, comment rates
        like_rate = likes / views
        share_rate = shares / views
        comment_rate = comments / views
        
        # Calculate unique viewer ratio
        unique_ratio = unique_viewers / views if views > 0 else 0
        
        # Weighted score
        score = (
            like_rate * 35 +
            share_rate * 30 +
            comment_rate * 25 +
            unique_ratio * 10
        ) * 100
        
        return min(max(score, 0), 100)
    
    def _calculate_quality_score(self, avg_watch_percentage, completion_rate):
        """Calculate content quality score (0-100)"""
        # Weighted score
        score = (
            avg_watch_percentage * 0.6 +
            completion_rate * 0.4
        ) * 100
        
        return min(max(score, 0), 100)
    
    def _calculate_monetization_score(self, views, engagement_score, quality_score):
        """Calculate monetization potential score (0-100)"""
        # View count factor (0-1)
        view_factor = min(views / 1000, 1.0)
        
        # Weighted score
        score = (
            view_factor * 0.4 +
            (engagement_score / 100) * 0.3 +
            (quality_score / 100) * 0.3
        ) * 100
        
        return min(max(score, 0), 100)
    
    async def update_analytics(self, video_id: int, data: Dict[str, Any]) -> bool:
        """
        Update analytics for a video
        
        Args:
            video_id: Video ID
            data: Analytics data
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if analytics exist
            analytics = self.db.query(ContentAnalytics).filter(
                ContentAnalytics.video_id == video_id
            ).first()
            
            if analytics:
                # Update existing analytics
                analytics.views = data['views']
                analytics.unique_viewers = data['unique_viewers']
                analytics.likes = data['likes']
                analytics.shares = data['shares']
                analytics.comments = data['comments']
                analytics.average_watch_duration = data['average_watch_duration']
                analytics.average_watch_percentage = data['average_watch_percentage']
                analytics.completion_rate = data['completion_rate']
                analytics.top_countries = data['top_countries']
                analytics.engagement_score = data['engagement_score']
                analytics.quality_score = data['quality_score']
                analytics.monetization_score = data['monetization_score']
                analytics.updated_at = datetime.now()
            else:
                # Create new analytics
                analytics = ContentAnalytics(
                    video_id=video_id,
                    views=data['views'],
                    unique_viewers=data['unique_viewers'],
                    likes=data['likes'],
                    shares=data['shares'],
                    comments=data['comments'],
                    average_watch_duration=data['average_watch_duration'],
                    average_watch_percentage=data['average_watch_percentage'],
                    completion_rate=data['completion_rate'],
                    top_countries=data['top_countries'],
                    engagement_score=data['engagement_score'],
                    quality_score=data['quality_score'],
                    monetization_score=data['monetization_score'],
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                self.db.add(analytics)
            
            # Update trending status
            video = self.db.query(Video).filter(Video.id == video_id).first()
            if video:
                # Check if video meets trending criteria
                is_trending = (
                    data['views'] >= 100 and
                    data['engagement_score'] >= 50 and
                    data['quality_score'] >= 60
                )
                
                video.is_trending = is_trending
                
                # Update view and like counts on the video
                video.views = data['views']
                video.likes = data['likes']
            
            self.db.commit()
            return True
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating analytics for video {video_id}: {e}")
            return False
    
    async def analyze_videos(self) -> None:
        """
        Analyze all active videos
        """
        try:
            # Get active videos
            videos = self.db.query(Video).filter(Video.is_active == True).all()
            
            for video in videos:
                # Calculate analytics
                analytics_data = await self.calculate_video_analytics(video.id)
                if analytics_data:
                    # Update analytics
                    await self.update_analytics(video.id, analytics_data)
            
            logger.info(f"Analyzed {len(videos)} videos")
        
        except Exception as e:
            logger.error(f"Error analyzing videos: {e}")


async def analyze_content() -> None:
    """
    Analyze video content and generate analytics
    """
    db = get_db_session()
    try:
        analyzer = ContentAnalyzer(db)
        await analyzer.analyze_videos()
    
    except Exception as e:
        logger.error(f"Error analyzing content: {e}")
    finally:
        db.close()