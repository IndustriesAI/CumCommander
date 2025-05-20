"""
VibeStream - AI Service Module
This module handles AI text generation for SEO optimization of video titles and descriptions
"""
import os
import logging
import json
import requests

# Set up logging
logger = logging.getLogger(__name__)

class OpenRouterAPI:
    """Client for interacting with the OpenRouter API"""
    
    BASE_URL = "https://openrouter.ai/api/v1"
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            logger.warning("OpenRouter API key not provided")
    
    def chat_completion(self, messages, model="openai/gpt-4o", max_tokens=None, 
                     temperature=0.7, response_format=None):
        """
        Create a chat completion using OpenRouter API
        
        Args:
            messages (list): List of message objects
            model (str): Model ID (default: gpt-4o)
            max_tokens (int, optional): Maximum tokens to generate
            temperature (float): Sampling temperature
            response_format (dict, optional): Response format specification
            
        Returns:
            dict: API response
        """
        if not self.api_key:
            return None
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
            
        if response_format:
            payload["response_format"] = response_format
            
        try:
            response = requests.post(
                f"{self.BASE_URL}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"OpenRouter API request failed: {e}")
            return None

class AIService:
    """Service for handling AI text generation and optimization"""
    
    def __init__(self):
        """Initialize the AI service with the OpenRouter client"""
        self.client = OpenRouterAPI()
        
        if not self.client.api_key:
            logger.warning("OpenRouter API key not provided - AI features will be disabled")
    
    def is_available(self):
        """Check if the AI service is available"""
        return self.client.api_key is not None
    
    def generate_seo_title(self, original_title, content_info=None):
        """
        Generate an SEO-optimized title for a video
        
        Args:
            original_title (str): Original video title
            content_info (dict, optional): Additional content information
            
        Returns:
            str: SEO-optimized title
        """
        if not self.is_available():
            return original_title
        
        try:
            prompt = f"""Generate an SEO-optimized, engaging title for an adult video.
Original title: {original_title}

Requirements:
- Keep it under 70 characters
- Make it engaging and click-worthy
- Include relevant keywords for search engines
- Maintain the essence of the original title
- Do not use explicit language but keep it suggestive
- Format: Just provide the new title, nothing else

New title:"""

            response = self.client.chat_completion(
                messages=[
                    {"role": "system", "content": "You are a professional SEO title generator."},
                    {"role": "user", "content": prompt}
                ],
                model="openai/gpt-4o",  # Using OpenRouter with GPT-4o
                max_tokens=100,
                temperature=0.7
            )
            
            if response and 'choices' in response and len(response['choices']) > 0:
                new_title = response['choices'][0]['message']['content'].strip()
                logger.info(f"Generated SEO title: {new_title}")
                return new_title
            else:
                logger.error("Failed to get valid response from OpenRouter API")
                return original_title
            
        except Exception as e:
            logger.error(f"Error generating SEO title: {e}")
            return original_title
    
    def generate_seo_description(self, original_title, content_info=None):
        """
        Generate an SEO-optimized description for a video
        
        Args:
            original_title (str): Original video title
            content_info (dict, optional): Additional content information
            
        Returns:
            str: SEO-optimized description
        """
        if not self.is_available():
            return f"Watch {original_title} and more videos on VibeStream."
        
        try:
            prompt = f"""Generate an SEO-optimized description for an adult video.
Video title: {original_title}

Requirements:
- 150-200 words long
- Include relevant keywords for search engines
- Make it enticing and engaging
- Include call-to-action phrases
- Do not use explicit language but keep it suggestive
- Format: Just provide the description, nothing else

Description:"""

            response = self.client.chat.completions.create(
                model="gpt-4o",  # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
                messages=[
                    {"role": "system", "content": "You are a professional content writer specializing in engaging video descriptions."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            new_description = response.choices[0].message.content.strip()
            logger.info(f"Generated SEO description for: {original_title}")
            return new_description
            
        except Exception as e:
            logger.error(f"Error generating SEO description: {e}")
            return f"Watch {original_title} and more videos on VibeStream."
    
    def generate_tags(self, title, description=None):
        """
        Generate relevant tags for a video based on title and description
        
        Args:
            title (str): Video title
            description (str, optional): Video description
            
        Returns:
            list: List of relevant tags
        """
        if not self.is_available():
            return [w.lower() for w in title.split()[:5] if len(w) > 3]
        
        try:
            content = f"Title: {title}"
            if description:
                content += f"\nDescription: {description}"
                
            prompt = f"""Generate relevant tags for an adult video based on the following content:
{content}

Requirements:
- Generate 5-10 relevant tags
- Each tag should be 1-3 words
- Include a mix of specific and general tags
- Format your response as a JSON list of strings
- Do not include any explanations, just the JSON array

Tags:"""

            response = self.client.chat.completions.create(
                model="gpt-4o",  # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
                messages=[
                    {"role": "system", "content": "You are a video tagging specialist."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=150,
                temperature=0.7
            )
            
            tags_json = response.choices[0].message.content.strip()
            try:
                tags = json.loads(tags_json).get('tags', [])
                logger.info(f"Generated tags: {tags}")
                return tags
            except (json.JSONDecodeError, AttributeError):
                # If response isn't proper JSON or doesn't have 'tags' key
                words = [w for w in tags_json.replace('[', '').replace(']', '').replace('"', '').split(',')]
                return [w.strip().lower() for w in words if w.strip()]
                
        except Exception as e:
            logger.error(f"Error generating tags: {e}")
            return [w.lower() for w in title.split()[:5] if len(w) > 3]

# Initialize global AI service
ai_service = AIService()