
"""
Mirrored.it Video Processor
Handles the complete video processing pipeline for Mirrored.it uploads
"""
import os
import json
import logging
from typing import Dict, Optional, Any, List
from pathlib import Path

from ..collectors.mirrored_service import MirroredService
from ..analyzers.content_analyzer import ContentAnalyzer
from ...ai_service import AIService
from ...models import Video, ProcessingQueue, db

logger = logging.getLogger(__name__)

class MirroredProcessor:
    """Complete video processing pipeline for Mirrored.it integration"""
    
    def __init__(self):
        self.mirrored_service = MirroredService()
        self.content_analyzer = ContentAnalyzer()
        self.ai_service = AIService()
        
    def process_video_url(self, video_url: str, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a video URL through the complete pipeline
        
        Args:
            video_url: URL of the video to process
            metadata: Original video metadata
        
        Returns:
            Dict containing processed video information
        """
        try:
            logger.info(f"Starting video processing for URL: {video_url}")
            
            # Step 1: Download video (if needed)
            video_path = self._download_video(video_url)
            if not video_path:
                logger.error("Failed to download video")
                return None
            
            # Step 2: Analyze content
            analysis = self.content_analyzer.analyze_video(video_path)
            if analysis:
                metadata.update(analysis)
            
            # Step 3: AI optimization
            optimized_metadata = self._optimize_with_ai(metadata)
            
            # Step 4: Upload to Mirrored.it
            upload_result = self.mirrored_service.upload_video(video_path, optimized_metadata)
            
            if upload_result:
                # Step 5: Create database record
                video_record = self._create_video_record(upload_result, optimized_metadata)
                
                # Step 6: Clean up temporary files
                self._cleanup_files([video_path])
                
                logger.info(f"Successfully processed video: {upload_result.get('video_id')}")
                return {
                    'video_record': video_record,
                    'upload_result': upload_result,
                    'metadata': optimized_metadata
                }
            else:
                logger.error("Failed to upload video to Mirrored.it")
                return None
                
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            return None
    
    def process_local_video(self, video_path: str, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a local video file through the pipeline
        
        Args:
            video_path: Path to local video file
            metadata: Video metadata
        
        Returns:
            Dict containing processed video information
        """
        try:
            logger.info(f"Processing local video: {video_path}")
            
            # Verify file exists
            if not Path(video_path).exists():
                logger.error(f"Video file not found: {video_path}")
                return None
            
            # Analyze content
            analysis = self.content_analyzer.analyze_video(video_path)
            if analysis:
                metadata.update(analysis)
            
            # AI optimization
            optimized_metadata = self._optimize_with_ai(metadata)
            
            # Upload to Mirrored.it
            upload_result = self.mirrored_service.upload_video(video_path, optimized_metadata)
            
            if upload_result:
                # Create database record
                video_record = self._create_video_record(upload_result, optimized_metadata)
                
                logger.info(f"Successfully processed local video: {upload_result.get('video_id')}")
                return {
                    'video_record': video_record,
                    'upload_result': upload_result,
                    'metadata': optimized_metadata
                }
            else:
                logger.error("Failed to upload video to Mirrored.it")
                return None
                
        except Exception as e:
            logger.error(f"Error processing local video: {str(e)}")
            return None
    
    def _download_video(self, video_url: str) -> Optional[str]:
        """Download video from URL to temporary storage"""
        try:
            import requests
            from urllib.parse import urlparse
            
            # Create temp directory
            temp_dir = Path("crux/temp")
            temp_dir.mkdir(exist_ok=True)
            
            # Generate filename
            parsed_url = urlparse(video_url)
            filename = Path(parsed_url.path).name or "video.mp4"
            video_path = temp_dir / filename
            
            # Download video
            logger.info(f"Downloading video from: {video_url}")
            response = requests.get(video_url, stream=True, timeout=300)
            response.raise_for_status()
            
            with open(video_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Video downloaded to: {video_path}")
            return str(video_path)
            
        except Exception as e:
            logger.error(f"Error downloading video: {str(e)}")
            return None
    
    def _optimize_with_ai(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize metadata using AI services"""
        try:
            optimized = metadata.copy()
            
            # Optimize title
            if metadata.get('title'):
                optimized_title = self.ai_service.optimize_title(metadata['title'])
                if optimized_title:
                    optimized['title'] = optimized_title
            
            # Generate description
            if not metadata.get('description') or len(metadata.get('description', '')) < 100:
                generated_desc = self.ai_service.generate_description(metadata)
                if generated_desc:
                    optimized['description'] = generated_desc
            
            # Generate tags
            existing_tags = metadata.get('tags', [])
            if len(existing_tags) < 10:
                generated_tags = self.ai_service.generate_tags(metadata)
                if generated_tags:
                    # Combine and deduplicate tags
                    all_tags = list(set(existing_tags + generated_tags))
                    optimized['tags'] = all_tags[:15]  # Limit to 15 tags
            
            logger.info("AI optimization completed")
            return optimized
            
        except Exception as e:
            logger.error(f"Error in AI optimization: {str(e)}")
            return metadata
    
    def _create_video_record(self, upload_result: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Video]:
        """Create video record in database"""
        try:
            from ...app import app
            
            with app.app_context():
                video = Video(
                    title=metadata.get('title', 'Untitled'),
                    description=metadata.get('description', ''),
                    mirrored_url=upload_result.get('video_url'),
                    mirrored_video_id=upload_result.get('video_id'),
                    thumbnail_url=upload_result.get('thumbnail_url'),
                    duration=metadata.get('duration'),
                    file_size=metadata.get('file_size'),
                    resolution=metadata.get('resolution'),
                    tags=json.dumps(metadata.get('tags', [])),
                    category_id=metadata.get('category_id', 1),
                    is_active=True,
                    is_uploaded=True,
                    is_seo_optimized=True,
                    source='mirrored_processor'
                )
                
                db.session.add(video)
                db.session.commit()
                
                logger.info(f"Created video record: {video.id}")
                return video
                
        except Exception as e:
            logger.error(f"Error creating video record: {str(e)}")
            return None
    
    def _cleanup_files(self, file_paths: List[str]):
        """Clean up temporary files"""
        for file_path in file_paths:
            try:
                if Path(file_path).exists():
                    Path(file_path).unlink()
                    logger.info(f"Cleaned up file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup file {file_path}: {str(e)}")
    
    def batch_process_videos(self, video_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process multiple videos in batch
        
        Args:
            video_list: List of video data dicts with 'url' and 'metadata'
        
        Returns:
            List of processing results
        """
        results = []
        
        for i, video_data in enumerate(video_list):
            try:
                logger.info(f"Processing video {i+1}/{len(video_list)}")
                
                video_url = video_data.get('url')
                metadata = video_data.get('metadata', {})
                
                if not video_url:
                    logger.warning(f"Skipping video {i+1}: No URL provided")
                    continue
                
                result = self.process_video_url(video_url, metadata)
                if result:
                    results.append(result)
                
                # Add delay between processing
                import time
                delay = int(os.getenv('PROCESSING_DELAY_SECONDS', 2))
                time.sleep(delay)
                
            except Exception as e:
                logger.error(f"Error processing video {i+1}: {str(e)}")
                continue
        
        logger.info(f"Batch processing completed: {len(results)}/{len(video_list)} successful")
        return results
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        try:
            from ...app import app
            
            with app.app_context():
                total_videos = Video.query.count()
                mirrored_videos = Video.query.filter(Video.mirrored_url.isnot(None)).count()
                processing_queue = ProcessingQueue.query.filter_by(status='pending').count()
                
                return {
                    'total_videos': total_videos,
                    'mirrored_videos': mirrored_videos,
                    'processing_queue': processing_queue,
                    'success_rate': round((mirrored_videos / total_videos * 100) if total_videos > 0 else 0, 2)
                }
                
        except Exception as e:
            logger.error(f"Error getting processing stats: {str(e)}")
            return {}
