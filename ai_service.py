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

class LLMClient:
    """Client for text generation using OpenRouter API"""
    
    def __init__(self):
        """Initialize the LLM client with the OpenRouter API key"""
        self.api_key = os.environ.get("OPENROUTER_API_KEY")
        self.base_url = "https://openrouter.ai/api/v1"
        
        # Use llama model by default (can be overridden in generate_text)
        self.default_model = "meta-llama/llama-3-8b-instruct"
        
        if not self.api_key:
            logger.warning("OpenRouter API key not provided - AI features will be disabled")
    
    def generate_text(self, prompt, system_prompt=None, model=None, max_tokens=300, 
                      temperature=0.7, json_response=False):
        """
        Generate text using OpenRouter API
        
        Args:
            prompt (str): User prompt text
            system_prompt (str, optional): System instructions
            model (str): Model ID
            max_tokens (int): Maximum tokens to generate
            temperature (float): Sampling temperature
            json_response (bool): Whether to request JSON response format
            
        Returns:
            str: Generated text
        """
        if not self.api_key:
            return None
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Build messages array
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Use default model if none specified
        model_to_use = model if model else self.default_model
        
        # Build request payload
        payload = {
            "model": model_to_use,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        # Add JSON response format if requested
        if json_response:
            payload["response_format"] = {"type": "json_object"}
            
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            if 'choices' in data and len(data['choices']) > 0:
                return data['choices'][0]['message']['content'].strip()
            else:
                logger.error("Invalid response format from API")
                return None
                
        except Exception as e:
            logger.error(f"LLM API request failed: {e}")
            return None

class AIService:
    """Service for handling AI text generation and optimization"""
    
    def __init__(self):
        """Initialize the AI service with the LLM client"""
        self.client = LLMClient()
    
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

            system_prompt = "You are a professional SEO title generator."
            new_title = self.client.generate_text(
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=100,
                temperature=0.7
            )
            
            if new_title:
                logger.info(f"Generated SEO title: {new_title}")
                return new_title
            else:
                logger.error("Failed to generate SEO title")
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

            system_prompt = "You are a professional content writer specializing in engaging video descriptions."
            new_description = self.client.generate_text(
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=300,
                temperature=0.7
            )
            
            if new_description:
                logger.info(f"Generated SEO description for: {original_title}")
                return new_description
            else:
                logger.error("Failed to generate SEO description")
                return f"Watch {original_title} and more videos on VibeStream."
            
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
- Format your response as a JSON object with a single "tags" array containing the tags
- Example format: {{"tags": ["tag1", "tag2", "tag3"]}}
- Do not include any explanations, just the JSON object

Tags:"""

            system_prompt = "You are a video tagging specialist."
            tags_json = self.client.generate_text(
                prompt=prompt,
                system_prompt=system_prompt,
                model="openai/gpt-4o",
                max_tokens=150,
                temperature=0.7,
                json_response=True
            )
            
            if not tags_json:
                logger.error("Failed to generate tags")
                return [w.lower() for w in title.split()[:5] if len(w) > 3]
                
            try:
                tags_data = json.loads(tags_json)
                tags = tags_data.get('tags', [])
                if tags:
                    logger.info(f"Generated tags: {tags}")
                    return tags
                else:
                    # If no tags found in JSON, extract words from the title
                    return [w.lower() for w in title.split()[:5] if len(w) > 3]
            except (json.JSONDecodeError, AttributeError) as e:
                logger.error(f"Error parsing tags JSON: {e}")
                # If response isn't proper JSON, try to extract tags from raw text
                words = [w for w in tags_json.replace('[', '').replace(']', '').replace('"', '').split(',')]
                return [w.strip().lower() for w in words if w.strip()]
                
        except Exception as e:
            logger.error(f"Error generating tags: {e}")
            return [w.lower() for w in title.split()[:5] if len(w) > 3]

# Initialize global AI service
ai_service = AIService()