# VibeStream Social Media Module

This module handles integration with social media platforms and provides automated posting capabilities.

## Core Components

### Social Manager (`social_manager.py`)
- Coordinates posting across multiple social platforms
- Manages platform-specific integrations
- Handles different content types (text, media, links, videos)

### Platform Integrations
- **Twitter Integration** (`twitter_integration.py`): Post text, media, and videos to Twitter/X
- **Facebook Integration** (`facebook_integration.py`): Post content to Facebook Pages

### Auto-Posting System
- **Auto-Posting Manager** (`auto_posting.py`): Schedule and automate social media posts
- **Optimized Auto-Posting** (`auto_posting_optimized.py`): Performance-optimized version
- **Scheduler Service** (`scheduler_service.py`): Background service for scheduled posts
- **Optimized Scheduler** (`scheduler_service_optimized.py`): Thread-pooled performance version

## Usage Examples

### Basic Usage

```python
from crux.social import get_social_manager

# Get a social manager instance
social_manager = get_social_manager()

# Post to Twitter
result = social_manager.post_to_platform("twitter", {
    "type": "text",
    "text": "Check out our new video content!"
})

# Post to multiple platforms
results = social_manager.post_to_all({
    "type": "link",
    "text": "New video uploaded!",
    "link_url": "https://vibestream.com/videos/123",
    "title": "Amazing Video Title"
})
```

### Using Auto-Posting

```python
from crux.social import get_auto_posting_manager

# Get auto-posting manager
auto_posting = get_auto_posting_manager()

# Post about a new video
video_info = {
    "title": "Awesome Video Title",
    "url": "https://vibestream.com/videos/123",
    "description": "This is an awesome video",
    "thumbnail_url": "https://vibestream.com/thumbnails/123.jpg"
}

# Create a full promotion schedule
result = auto_posting.create_auto_promotion_schedule(video_info)
```

### Running the Scheduler Service

```python
from crux.social import create_scheduler_service

# Create and start the scheduler service
scheduler = create_scheduler_service()

# Schedule a post for later
scheduler.schedule_post(
    content={
        "type": "text",
        "text": "Scheduled announcement!"
    },
    scheduled_time="2025-05-01T12:00:00"
)

# Get pending scheduled posts
pending_posts = scheduler.get_scheduled_posts(status="pending")
```

## Performance Considerations

For high-traffic applications, use the optimized versions:

```python
from crux.social.auto_posting_optimized import OptimizedAutoPostingManager
from crux.social.scheduler_service_optimized import OptimizedSchedulerService

# Create optimized services
auto_posting = OptimizedAutoPostingManager()
scheduler = OptimizedSchedulerService.create_service()
```

The optimized versions include:
- Memory caching for better performance
- Thread pooling for parallel execution
- Reduced database access
- Optimized template handling