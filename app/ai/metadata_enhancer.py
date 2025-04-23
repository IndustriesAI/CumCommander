import json
import logging
from typing import Dict, List, Optional
import httpx

from app.config import settings

logger = logging.getLogger(__name__)

def enhance_video_metadata(
    title: str,
    description: Optional[str] = None,
    tags: Optional[List[str]] = None,
    categories: Optional[List[str]] = None
) -> Dict:
    """
    Enhance video metadata using AI.
    
    This function takes the original video metadata and enhances it:
    1. Improves the title for better SEO
    2. Enhances the description with more engaging content
    3. Suggests additional tags
    4. Recommends relevant categories
    
    If OpenAI API key is not configured, returns the original metadata.
    """
    # If OpenAI API key is not configured, return original
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured, returning original metadata")
        return {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categories": categories or []
        }
    
    try:
        # Prepare prompt
        prompt = f"""
        I need to enhance the metadata for a video with the following information:
        
        Title: {title}
        Description: {description or ""}
        Tags: {', '.join(tags) if tags else ""}
        Categories: {', '.join(categories) if categories else ""}
        
        Please enhance this metadata to improve its SEO performance and user engagement:
        1. Create an improved title that's more engaging while preserving the original meaning
        2. Write a detailed, engaging description that elaborates on the content
        3. Suggest a comprehensive list of relevant tags (at least 10)
        4. Recommend appropriate categories for this content
        
        Return the results in JSON format with the following structure:
        {{
            "title": "enhanced title",
            "description": "enhanced description",
            "tags": ["tag1", "tag2", "tag3", ...],
            "categories": ["category1", "category2", ...]
        }}
        """
        
        # Call OpenAI API
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4o",  # The newest OpenAI model is "gpt-4o" which was released May 13, 2024. Do not change this unless explicitly requested by the user.
            "messages": [
                {"role": "system", "content": "You are an expert metadata optimizer for video content."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000,
            "response_format": {"type": "json_object"}
        }
        
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            
            response_data = response.json()
            ai_response = response_data["choices"][0]["message"]["content"]
            
            # Parse JSON response
            enhanced_metadata = json.loads(ai_response)
            
            # Combine original metadata with enhanced (preserving original if AI doesn't return expected fields)
            result = {
                "title": enhanced_metadata.get("title", title),
                "description": enhanced_metadata.get("description", description or ""),
                "tags": enhanced_metadata.get("tags", tags or []),
                "categories": enhanced_metadata.get("categories", categories or [])
            }
            
            logger.info(f"Successfully enhanced metadata for video: {title}")
            return result
            
    except Exception as e:
        logger.exception(f"Error enhancing metadata with AI: {e}")
        # Return original metadata if there's an error
        return {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categories": categories or []
        }