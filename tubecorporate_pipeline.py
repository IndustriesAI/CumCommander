"""
TubeCorporate Video Apprehension Pipeline
Automated system for discovering, fetching, processing, and storing TubeCorporate videos
"""
import os
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from tubecorporate_client import TubeCorporateClient
from mirrored_uploader import MirroredUploader
from db_manager import Video, Category, db
from ai_service import AIService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TubeCorporatePipeline:
    """
    Complete pipeline for TubeCorporate video apprehension and processing
    """
    
    def __init__(self):
        """Initialize the pipeline with required services"""
        self.tube_client = TubeCorporateClient()
        self.mirrored_uploader = MirroredUploader()
        self.ai_service = AIService()
        self.processing_stats = {
            "discovered": 0,
            "processed": 0,
            "uploaded": 0,
            "imported": 0,
            "errors": 0,
            "start_time": None
        }
        
    def discover_videos(self, days: int = 1, categories: str = "", 
                       limit: int = 50, quality_filter: bool = True) -> List[Dict[str, Any]]:
        """
        Discover new videos from TubeCorporate
        
        Args:
            days (int): Fetch videos from last N days
            categories (str): Comma-separated categories to target
            limit (int): Maximum videos to discover
            quality_filter (bool): Apply quality filtering
            
        Returns:
            List[Dict]: Discovered video data
        """
        logger.info(f"Starting video discovery - days: {days}, categories: {categories}")
        
        discovered_videos = []
        
        try:
            # Get regular video feed
            video_response = self.tube_client.get_videos(
                days=days,
                limit=limit,
                sorting="post_date",
                categories=categories,
                feed_format="json1"
            )
            
            if "error" not in video_response:
                videos = video_response.get("videos", video_response.get("data", []))
                discovered_videos.extend(videos)
                
            # Get embed feed for additional content
            if categories:
                embed_response = self.tube_client.get_embed_feed(
                    categories=categories,
                    limit=limit//2
                )
                
                if "error" not in embed_response:
                    embed_videos = embed_response.get("videos", embed_response.get("data", []))
                    discovered_videos.extend(embed_videos)
            
            # Remove duplicates based on ID
            unique_videos = {}
            for video in discovered_videos:
                video_id = video.get("id") or video.get("video_id")
                if video_id and video_id not in unique_videos:
                    unique_videos[video_id] = video
            
            discovered_videos = list(unique_videos.values())
            
            # Apply quality filtering
            if quality_filter:
                discovered_videos = self._apply_quality_filter(discovered_videos)
            
            self.processing_stats["discovered"] = len(discovered_videos)
            logger.info(f"Discovered {len(discovered_videos)} unique videos")
            
            return discovered_videos
            
        except Exception as e:
            logger.error(f"Video discovery failed: {e}")
            self.processing_stats["errors"] += 1
            return []
    
    def _apply_quality_filter(self, videos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply quality filters to discovered videos
        
        Args:
            videos (List[Dict]): Raw video data
            
        Returns:
            List[Dict]: Filtered video data
        """
        filtered_videos = []
        
        for video in videos:
            # Check minimum duration (at least 5 minutes)
            duration = video.get("duration", 0)
            if isinstance(duration, str):
                try:
                    duration = int(duration)
                except ValueError:
                    duration = 0
            
            if duration < 300:  # Less than 5 minutes
                continue
                
            # Check for required fields
            if not video.get("title") or not video.get("id"):
                continue
                
            # Check view count threshold
            views = video.get("views", 0)
            if isinstance(views, str):
                try:
                    views = int(views)
                except ValueError:
                    views = 0
            
            if views < 1000:  # Minimum view threshold
                continue
                
            # Check for thumbnail
            if not video.get("thumbnail") and not video.get("main_screenshot"):
                continue
                
            filtered_videos.append(video)
        
        logger.info(f"Quality filter: {len(videos)} -> {len(filtered_videos)} videos")
        return filtered_videos
    
    def process_video(self, video_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a single video with Mirrored.to upload and AI enhancement
        
        Args:
            video_data (Dict): Raw video data from TubeCorporate
            
        Returns:
            Optional[Dict]: Processed video data or None if failed
        """
        try:
            # Extract basic information
            video_id = video_data.get("id") or video_data.get("video_id")
            original_title = video_data.get("title", "")
            original_description = video_data.get("description", "")
            
            logger.info(f"Processing video: {video_id} - {original_title[:50]}...")
            
            # Normalize video data
            normalized_data = self.tube_client.normalize_video_data(video_data)
            
            if not normalized_data:
                logger.error(f"Failed to normalize video data for {video_id}")
                return None
            
            # Step 1: Upload to Mirrored.to
            logger.info(f"Uploading video {video_id} to Mirrored.to...")
            mirrored_result = self.mirrored_uploader.upload_from_tubecorporate(video_data)
            
            if mirrored_result.get("success"):
                # Update normalized data with Mirrored.to information
                normalized_data.update({
                    "mirrored_id": mirrored_result.get("mirrored_id"),
                    "mirrored_url": mirrored_result.get("mirrored_url"),
                    "embed_code": mirrored_result.get("embed_code"),
                    "embed_url": mirrored_result.get("embed_url"),
                    "mirrored_thumbnail": mirrored_result.get("thumbnail_url"),
                    "upload_status": "completed"
                })
                self.processing_stats["uploaded"] += 1
                logger.info(f"Successfully uploaded to Mirrored.to: {mirrored_result.get('mirrored_id')}")
            else:
                logger.warning(f"Mirrored.to upload failed for {video_id}: {mirrored_result.get('error')}")
                normalized_data.update({
                    "upload_status": "failed",
                    "upload_error": mirrored_result.get("error")
                })
            
            # AI Enhancement if available
            enhanced_data = normalized_data.copy()
            
            if self.ai_service.is_available():
                try:
                    # Generate SEO-optimized title
                    seo_title = self.ai_service.generate_seo_title(
                        original_title,
                        content_info={
                            "category": normalized_data.get("category", ""),
                            "duration": normalized_data.get("duration", 0),
                            "views": normalized_data.get("views", 0)
                        }
                    )
                    
                    # Generate SEO-optimized description
                    seo_description = self.ai_service.generate_seo_description(
                        original_title,
                        content_info={
                            "original_description": original_description,
                            "category": normalized_data.get("category", "")
                        }
                    )
                    
                    # Generate relevant tags
                    tags = self.ai_service.generate_tags(
                        seo_title or original_title,
                        seo_description or original_description
                    )
                    
                    # Update enhanced data
                    enhanced_data.update({
                        "seo_title": seo_title,
                        "seo_description": seo_description,
                        "ai_tags": tags,
                        "is_seo_optimized": True
                    })
                    
                    logger.info(f"AI enhancement completed for video {video_id}")
                    
                except Exception as e:
                    logger.warning(f"AI enhancement failed for video {video_id}: {e}")
                    enhanced_data["is_seo_optimized"] = False
            else:
                enhanced_data["is_seo_optimized"] = False
            
            # Add processing metadata
            enhanced_data.update({
                "processed_at": datetime.utcnow().isoformat(),
                "source_type": "tubecorporate",
                "pipeline_version": "1.0",
                "quality_score": self._calculate_quality_score(video_data)
            })
            
            self.processing_stats["processed"] += 1
            return enhanced_data
            
        except Exception as e:
            logger.error(f"Video processing failed for {video_id}: {e}")
            self.processing_stats["errors"] += 1
            return None
    
    def _calculate_quality_score(self, video_data: Dict[str, Any]) -> float:
        """
        Calculate quality score for video content
        
        Args:
            video_data (Dict): Video data
            
        Returns:
            float: Quality score (0.0 - 1.0)
        """
        score = 0.0
        
        # Duration score (optimal range: 10-60 minutes)
        duration = video_data.get("duration", 0)
        if isinstance(duration, str):
            try:
                duration = int(duration)
            except ValueError:
                duration = 0
        
        if 600 <= duration <= 3600:  # 10-60 minutes
            score += 0.3
        elif 300 <= duration < 600:  # 5-10 minutes
            score += 0.2
        elif duration > 3600:  # Over 60 minutes
            score += 0.1
        
        # View count score
        views = video_data.get("views", 0)
        if isinstance(views, str):
            try:
                views = int(views)
            except ValueError:
                views = 0
        
        if views > 100000:
            score += 0.3
        elif views > 10000:
            score += 0.2
        elif views > 1000:
            score += 0.1
        
        # Title quality score
        title = video_data.get("title", "")
        if len(title) > 20 and len(title) < 100:
            score += 0.2
        elif len(title) >= 10:
            score += 0.1
        
        # Description score
        description = video_data.get("description", "")
        if len(description) > 100:
            score += 0.2
        elif len(description) > 50:
            score += 0.1
        
        return min(score, 1.0)
    
    def import_to_database(self, processed_videos: List[Dict[str, Any]], 
                          default_category_id: Optional[int] = None) -> List[int]:
        """
        Import processed videos to database
        
        Args:
            processed_videos (List[Dict]): Processed video data
            default_category_id (Optional[int]): Default category for videos
            
        Returns:
            List[int]: IDs of successfully imported videos
        """
        imported_ids = []
        
        for video_data in processed_videos:
            try:
                video_id = video_data.get("id") or video_data.get("source_id")
                
                # Check if video already exists
                existing_video = Video.query.filter_by(
                    source_type="tubecorporate",
                    source_id=str(video_id)
                ).first()
                
                if existing_video:
                    logger.info(f"Video {video_id} already exists, skipping")
                    continue
                
                # Determine category
                category_id = default_category_id
                category_name = video_data.get("category", "")
                if category_name:
                    category = Category.query.filter_by(name=category_name).first()
                    if category:
                        category_id = category.id
                
                # Create new video entry with Mirrored.to embed data
                new_video = Video(
                    title=video_data.get("seo_title") or video_data.get("title", ""),
                    description=video_data.get("seo_description") or video_data.get("description", ""),
                    url=video_data.get("mirrored_url") or video_data.get("url", ""),
                    embed_url=video_data.get("embed_url", ""),
                    thumbnail_url=video_data.get("mirrored_thumbnail") or video_data.get("thumbnail_url", ""),
                    duration=video_data.get("duration", 0),
                    views=0,  # Start with 0 local views
                    likes=0,  # Start with 0 local likes
                    source_type="tubecorporate",
                    source_id=str(video_id),
                    category_id=category_id,
                    is_featured=video_data.get("quality_score", 0) > 0.7,
                    is_premium=False,
                    tags=','.join(video_data.get("ai_tags", [])) if video_data.get("ai_tags") else '',
                    created_at=datetime.utcnow()
                )
                
                # Add Mirrored.to specific data as JSON metadata
                if video_data.get("mirrored_id"):
                    mirrored_metadata = {
                        "mirrored_id": video_data.get("mirrored_id"),
                        "mirrored_url": video_data.get("mirrored_url"),
                        "embed_code": video_data.get("embed_code"),
                        "upload_status": video_data.get("upload_status"),
                        "original_tube_url": video_data.get("url")
                    }
                    # Store as JSON in a metadata field if available, otherwise in description
                    new_video.description += f"\n<!-- MIRRORED_DATA: {json.dumps(mirrored_metadata)} -->"
                
                db.session.add(new_video)
                db.session.commit()
                
                imported_ids.append(new_video.id)
                logger.info(f"Successfully imported video {video_id} as ID {new_video.id}")
                
            except Exception as e:
                logger.error(f"Failed to import video {video_data.get('id', 'unknown')}: {e}")
                db.session.rollback()
                self.processing_stats["errors"] += 1
                continue
        
        self.processing_stats["imported"] = len(imported_ids)
        logger.info(f"Successfully imported {len(imported_ids)} videos to database")
        
        return imported_ids
    
    def run_full_pipeline(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete video apprehension pipeline
        
        Args:
            config (Dict): Pipeline configuration
            
        Returns:
            Dict: Pipeline execution results
        """
        self.processing_stats["start_time"] = datetime.utcnow()
        logger.info("Starting TubeCorporate video apprehension pipeline")
        
        try:
            # Phase 1: Discovery
            logger.info("Phase 1: Video Discovery")
            discovered_videos = self.discover_videos(
                days=config.get("days", 1),
                categories=config.get("categories", ""),
                limit=config.get("limit", 50),
                quality_filter=config.get("quality_filter", True)
            )
            
            if not discovered_videos:
                logger.warning("No videos discovered, ending pipeline")
                return self._generate_pipeline_report()
            
            # Phase 2: Processing
            logger.info("Phase 2: Video Processing")
            processed_videos = []
            
            for video_data in discovered_videos:
                processed_video = self.process_video(video_data)
                if processed_video:
                    processed_videos.append(processed_video)
                
                # Rate limiting - small delay between processing
                time.sleep(0.5)
            
            if not processed_videos:
                logger.warning("No videos successfully processed")
                return self._generate_pipeline_report()
            
            # Phase 3: Database Import
            logger.info("Phase 3: Database Import")
            imported_ids = self.import_to_database(
                processed_videos,
                default_category_id=config.get("default_category_id")
            )
            
            # Phase 4: Post-Processing
            logger.info("Phase 4: Post-Processing")
            self._run_post_processing(imported_ids, config)
            
            logger.info("Pipeline execution completed successfully")
            return self._generate_pipeline_report()
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")
            self.processing_stats["errors"] += 1
            return self._generate_pipeline_report()
    
    def _run_post_processing(self, imported_ids: List[int], config: Dict[str, Any]):
        """
        Run post-processing tasks after video import
        
        Args:
            imported_ids (List[int]): IDs of imported videos
            config (Dict): Configuration
        """
        try:
            # Update featured videos based on quality scores
            if config.get("auto_feature", False):
                self._auto_feature_videos(imported_ids)
            
            # Generate SEO sitemap entries
            if config.get("update_sitemap", False):
                self._update_sitemap(imported_ids)
            
            # Send notifications
            if config.get("notifications", False):
                self._send_completion_notification(imported_ids)
                
        except Exception as e:
            logger.error(f"Post-processing failed: {e}")
    
    def _auto_feature_videos(self, video_ids: List[int]):
        """Auto-feature high-quality videos"""
        try:
            videos = Video.query.filter(Video.id.in_(video_ids)).all()
            featured_count = 0
            
            for video in videos:
                # Feature videos with high engagement potential
                if (video.duration > 600 and  # More than 10 minutes
                    len(video.title) > 20 and  # Descriptive title
                    video.thumbnail_url):  # Has thumbnail
                    
                    video.is_featured = True
                    featured_count += 1
            
            db.session.commit()
            logger.info(f"Auto-featured {featured_count} videos")
            
        except Exception as e:
            logger.error(f"Auto-featuring failed: {e}")
    
    def _update_sitemap(self, video_ids: List[int]):
        """Update SEO sitemap with new videos"""
        # Placeholder for sitemap generation
        logger.info(f"Updated sitemap with {len(video_ids)} new videos")
    
    def _send_completion_notification(self, video_ids: List[int]):
        """Send completion notification"""
        logger.info(f"Pipeline completed: {len(video_ids)} videos imported")
    
    def _generate_pipeline_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive pipeline execution report
        
        Returns:
            Dict: Pipeline execution report
        """
        end_time = datetime.utcnow()
        execution_time = end_time - self.processing_stats["start_time"] if self.processing_stats["start_time"] else timedelta(0)
        
        return {
            "execution_time": str(execution_time),
            "start_time": self.processing_stats["start_time"].isoformat() if self.processing_stats["start_time"] else None,
            "end_time": end_time.isoformat(),
            "statistics": {
                "videos_discovered": self.processing_stats["discovered"],
                "videos_processed": self.processing_stats["processed"],
                "videos_imported": self.processing_stats["imported"],
                "errors_encountered": self.processing_stats["errors"],
                "success_rate": (self.processing_stats["imported"] / max(self.processing_stats["discovered"], 1)) * 100
            },
            "status": "completed" if self.processing_stats["errors"] == 0 else "completed_with_errors"
        }

# Standalone pipeline execution functions
def run_discovery_pipeline(categories: str = "", days: int = 1, limit: int = 50) -> Dict[str, Any]:
    """Run video discovery pipeline"""
    pipeline = TubeCorporatePipeline()
    
    config = {
        "categories": categories,
        "days": days,
        "limit": limit,
        "quality_filter": True,
        "auto_feature": True,
        "update_sitemap": True,
        "notifications": True
    }
    
    return pipeline.run_full_pipeline(config)

def run_category_apprehension(category_list: List[str], videos_per_category: int = 20) -> Dict[str, Any]:
    """Run targeted category apprehension"""
    pipeline = TubeCorporatePipeline()
    
    all_results = []
    
    for category in category_list:
        logger.info(f"Processing category: {category}")
        
        config = {
            "categories": category,
            "days": 3,
            "limit": videos_per_category,
            "quality_filter": True,
            "auto_feature": True
        }
        
        result = pipeline.run_full_pipeline(config)
        all_results.append({
            "category": category,
            "result": result
        })
        
        # Delay between categories to avoid rate limiting
        time.sleep(2)
    
    return {
        "category_results": all_results,
        "total_categories": len(category_list),
        "overall_status": "completed"
    }

if __name__ == "__main__":
    # Example usage
    logger.info("TubeCorporate Pipeline - Standalone Execution")
    
    # Run discovery for popular categories
    result = run_discovery_pipeline(
        categories="Amateur,Anal,Asian,Big Tits,Blonde,Brunette",
        days=1,
        limit=30
    )
    
    print(json.dumps(result, indent=2))