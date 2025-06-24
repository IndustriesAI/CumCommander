"""
AI-powered content optimization tasks
"""
import logging
from celery import current_task
from app.tasks.celery import make_celery
from app.models import db, Video, Tag
from ai_service import AIService

logger = logging.getLogger(__name__)
celery = make_celery()


@celery.task(bind=True, name='app.tasks.ai_tasks.generate_seo_content')
def generate_seo_content(self, video_id):
    """Generate SEO-optimized title and description"""
    try:
        video = Video.query.get(video_id)
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        ai_service = AIService()
        if not ai_service.is_available():
            logger.warning("AI service not available, skipping SEO generation")
            return {'video_id': video_id, 'status': 'skipped'}
        
        # Generate SEO title
        self.update_state(state='PROGRESS', meta={'progress': 30, 'step': 'Generating SEO title'})
        seo_title = ai_service.generate_seo_title(
            video.original_title or video.title,
            {
                'category': video.category.name if video.category else None,
                'duration': video.duration,
                'description': video.description
            }
        )
        
        # Generate SEO description
        self.update_state(state='PROGRESS', meta={'progress': 60, 'step': 'Generating SEO description'})
        seo_description = ai_service.generate_seo_description(
            video.original_title or video.title,
            {
                'category': video.category.name if video.category else None,
                'duration': video.duration,
                'existing_description': video.description
            }
        )
        
        # Generate optimized tags
        self.update_state(state='PROGRESS', meta={'progress': 90, 'step': 'Generating tags'})
        tag_names = ai_service.generate_tags(
            video.title,
            seo_description
        )
        
        # Update video with SEO content
        video.seo_title = seo_title
        video.seo_description = seo_description
        
        # Add/create tags
        for tag_name in tag_names:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(
                    name=tag_name,
                    slug=tag_name.lower().replace(' ', '-')
                )
                db.session.add(tag)
            
            if tag not in video.tags:
                video.tags.append(tag)
        
        video.is_processing = False
        db.session.commit()
        
        logger.info(f"Generated SEO content for video {video_id}")
        return {
            'video_id': video_id,
            'seo_title': seo_title,
            'seo_description': seo_description[:100] + '...',
            'tags_count': len(tag_names)
        }
        
    except Exception as e:
        logger.error(f"Error generating SEO content for video {video_id}: {str(e)}")
        
        video = Video.query.get(video_id)
        if video:
            video.is_processing = False
            db.session.commit()
        
        raise


@celery.task(bind=True, name='app.tasks.ai_tasks.analyze_video_metadata')
def analyze_video_metadata(self, video_id):
    """Analyze video metadata for insights"""
    try:
        video = Video.query.get(video_id)
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        ai_service = AIService()
        if not ai_service.is_available():
            return {'video_id': video_id, 'status': 'skipped'}
        
        # Analyze content for categorization
        analysis = {
            'title_sentiment': analyze_title_sentiment(video.title),
            'suggested_category': suggest_category(video.title, video.description),
            'content_quality_score': calculate_quality_score(video),
            'monetization_potential': assess_monetization_potential(video)
        }
        
        # Store analysis results (using a different attribute name to avoid SQLAlchemy conflicts)
        # This would need to be added to the Video model as a separate field
        # For now, we'll skip storing the analysis in the video model
        
        # Update video based on analysis
        if analysis['monetization_potential'] > 0.8:
            video.is_premium = True
        elif analysis['monetization_potential'] > 0.9:
            video.is_exclusive = True
        
        db.session.commit()
        
        logger.info(f"Analyzed metadata for video {video_id}")
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing video metadata {video_id}: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.ai_tasks.optimize_video_tags')
def optimize_video_tags(self, video_id):
    """Optimize video tags based on performance"""
    try:
        video = Video.query.get(video_id)
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Get performance data
        performance_metrics = {
            'views': video.views,
            'engagement': (video.likes - video.dislikes) / max(video.views, 1),
            'category_performance': get_category_performance(video.category_id)
        }
        
        # Optimize tags based on performance
        ai_service = AIService()
        if ai_service.is_available():
            optimized_tags = ai_service.optimize_tags(
                video.title,
                [tag.name for tag in video.tags],
                performance_metrics
            )
            
            # Update tags if optimization suggests improvements
            if optimized_tags:
                # Clear existing tags
                video.tags.clear()
                
                # Add optimized tags
                for tag_name in optimized_tags:
                    tag = Tag.query.filter_by(name=tag_name).first()
                    if not tag:
                        tag = Tag(
                            name=tag_name,
                            slug=tag_name.lower().replace(' ', '-')
                        )
                        db.session.add(tag)
                    video.tags.append(tag)
                
                db.session.commit()
        
        logger.info(f"Optimized tags for video {video_id}")
        return {'video_id': video_id, 'tags_updated': True}
        
    except Exception as e:
        logger.error(f"Error optimizing tags for video {video_id}: {str(e)}")
        raise


def analyze_title_sentiment(title):
    """Analyze sentiment of video title"""
    # Simple sentiment analysis
    positive_words = ['amazing', 'best', 'hot', 'sexy', 'beautiful', 'perfect']
    negative_words = ['bad', 'worst', 'ugly', 'boring']
    
    title_lower = title.lower()
    positive_count = sum(1 for word in positive_words if word in title_lower)
    negative_count = sum(1 for word in negative_words if word in title_lower)
    
    if positive_count > negative_count:
        return 'positive'
    elif negative_count > positive_count:
        return 'negative'
    else:
        return 'neutral'


def suggest_category(title, description):
    """Suggest category based on content"""
    # Simple keyword-based categorization
    content = f"{title} {description}".lower()
    
    categories = {
        'amateur': ['amateur', 'homemade', 'real'],
        'professional': ['professional', 'studio', 'hd'],
        'fetish': ['fetish', 'bdsm', 'kink'],
        'vintage': ['vintage', 'retro', 'classic']
    }
    
    for category, keywords in categories.items():
        if any(keyword in content for keyword in keywords):
            return category
    
    return 'general'


def calculate_quality_score(video):
    """Calculate content quality score"""
    score = 0.5  # Base score
    
    # Title quality
    if video.title and len(video.title) > 20:
        score += 0.1
    
    # Description quality
    if video.description and len(video.description) > 100:
        score += 0.1
    
    # Thumbnail quality
    if video.thumbnail_url:
        score += 0.1
    
    # Duration (sweet spot is 10-30 minutes)
    if video.duration and 600 <= video.duration <= 1800:
        score += 0.1
    
    # Tags
    if len(video.tags) >= 3:
        score += 0.1
    
    return min(score, 1.0)


def assess_monetization_potential(video):
    """Assess potential for premium monetization"""
    score = 0.3  # Base score
    
    # High engagement indicates premium potential
    if video.views > 1000:
        score += 0.2
    
    # Quality content
    if video.duration and video.duration > 900:  # 15+ minutes
        score += 0.2
    
    # Professional keywords
    title_desc = f"{video.title} {video.description}".lower()
    premium_keywords = ['hd', '4k', 'premium', 'exclusive', 'professional']
    if any(keyword in title_desc for keyword in premium_keywords):
        score += 0.3
    
    return min(score, 1.0)


def get_category_performance(category_id):
    """Get performance metrics for category"""
    if not category_id:
        return 0.5
    
    # Calculate average performance for category
    from sqlalchemy import func
    result = db.session.query(func.avg(Video.views)).filter_by(
        category_id=category_id,
        is_active=True
    ).scalar()
    
    # Normalize to 0-1 scale
    return min((result or 0) / 10000, 1.0)