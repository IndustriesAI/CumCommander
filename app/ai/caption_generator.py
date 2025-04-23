import os
import logging
import httpx
from typing import List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

def generate_social_media_caption(
    video_title: str, 
    video_description: Optional[str] = None, 
    platform: str = "twitter",
    tags: Optional[List[str]] = None,
    monetized_url: Optional[str] = None
) -> str:
    """
    Generate a platform-specific social media caption for a video.
    
    Args:
        video_title: The title of the video
        video_description: Optional description of the video
        platform: The social media platform (twitter, telegram, etc.)
        tags: Optional list of tags to include
        monetized_url: Optional monetized URL to include
        
    Returns:
        A generated caption appropriate for the platform
    """
    try:
        # If OpenAI API key is available, use AI to generate caption
        if settings.OPENAI_API_KEY:
            return generate_ai_caption(video_title, video_description, platform, tags, monetized_url)
        else:
            # Fallback to template-based caption
            return generate_template_caption(video_title, video_description, platform, tags, monetized_url)
            
    except Exception as e:
        logger.exception(f"Error generating caption: {e}")
        # Safety fallback
        return generate_template_caption(video_title, video_description, platform, tags, monetized_url)
        
def generate_ai_caption(
    video_title: str, 
    video_description: Optional[str] = None, 
    platform: str = "twitter",
    tags: Optional[List[str]] = None,
    monetized_url: Optional[str] = None
) -> str:
    """
    Generate a social media caption using AI.
    """
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured")
        return generate_template_caption(video_title, video_description, platform, tags, monetized_url)
    
    # Prepare prompt based on platform
    if platform == "twitter":
        max_length = 280
        prompt = f"Generate an engaging Twitter post (max {max_length} characters) for a video titled '{video_title}'"
    elif platform == "telegram":
        max_length = 1024
        prompt = f"Generate an informative Telegram post (max {max_length} characters) for a video titled '{video_title}'"
    else:
        max_length = 500
        prompt = f"Generate a social media post (max {max_length} characters) for a video titled '{video_title}'"
    
    # Add description to prompt if available
    if video_description:
        # Truncate description if too long
        desc_preview = video_description[:200] + "..." if len(video_description) > 200 else video_description
        prompt += f" with description: '{desc_preview}'"
    
    # Add tags to prompt if available
    if tags and len(tags) > 0:
        prompt += f" with these tags: {', '.join(tags[:5])}"
    
    # Add monetized URL requirement if available
    if monetized_url:
        prompt += f". Include this URL in the post: {monetized_url}"
        
    # Add platform-specific instructions
    if platform == "twitter":
        prompt += ". Include hashtags and make it attention-grabbing. Do not use line breaks."
    elif platform == "telegram":
        prompt += ". You can use formatting like bold for important points. Use some emojis and structure with line breaks."
    
    # Call OpenAI API
    try:
        import openai
        
        openai.api_key = settings.OPENAI_API_KEY
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a social media expert who writes engaging captions."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        caption = response.choices[0].message.content.strip()
        
        # Ensure monetized URL is included
        if monetized_url and monetized_url not in caption:
            caption += f"\n\n{monetized_url}"
            
        # Ensure we don't exceed platform limits
        if len(caption) > max_length:
            # Truncate while preserving URL
            if monetized_url:
                non_url_length = max_length - len(monetized_url) - 5  # 5 chars for spacing
                caption = caption[:non_url_length] + "... " + monetized_url
            else:
                caption = caption[:max_length-3] + "..."
                
        return caption
        
    except Exception as e:
        logger.exception(f"Error calling OpenAI API: {e}")
        return generate_template_caption(video_title, video_description, platform, tags, monetized_url)
        
def generate_template_caption(
    video_title: str, 
    video_description: Optional[str] = None, 
    platform: str = "twitter",
    tags: Optional[List[str]] = None,
    monetized_url: Optional[str] = None
) -> str:
    """
    Generate a caption using templates when AI is not available.
    """
    # Format tags
    hashtags = ""
    if tags and len(tags) > 0:
        if platform == "twitter":
            hashtags = " " + " ".join([f"#{tag.replace(' ', '')}" for tag in tags[:5]])
        else:
            hashtags = "\n\n" + " ".join([f"#{tag.replace(' ', '')}" for tag in tags[:5]])
    
    # Start with title
    caption = f"🎬 {video_title}"
    
    # Add description snippet if available
    if video_description:
        if platform == "twitter":
            # For Twitter, keep it short
            desc_snippet = video_description[:80] + "..." if len(video_description) > 80 else video_description
            caption += f" - {desc_snippet}"
        else:
            # For other platforms, can be longer
            desc_snippet = video_description[:150] + "..." if len(video_description) > 150 else video_description
            caption += f"\n\n{desc_snippet}"
    
    # Add call to action based on platform
    if platform == "twitter":
        caption += " Check it out!"
    elif platform == "telegram":
        caption += "\n\n👆 Check out this amazing video! 👆"
    else:
        caption += "\n\nClick to watch!"
    
    # Add monetized URL if available
    if monetized_url:
        if platform == "twitter":
            caption += f" {monetized_url}"
        else:
            caption += f"\n\n🔗 {monetized_url}"
    
    # Add hashtags
    caption += hashtags
    
    return caption