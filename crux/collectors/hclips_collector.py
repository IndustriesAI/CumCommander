
"""
VibeStream - HClips Collector
This module provides functionality to collect content from HClips CSV feeds
"""

import logging
import requests
import csv
import io
import time
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class HClipsCollector:
    """
    Collector for HClips CSV feeds
    """
    
    BASE_URL = "https://hclips.com/admin/feeds/promo/"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the HClips collector
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        self.rate_limit_delay = self.config.get('rate_limit_delay', 2.0)  # Delay between requests
        self.timeout = self.config.get('timeout', 30)  # Request timeout
        self.user_agent = self.config.get('user_agent', 'VibeStream/1.0')
        
        # Set up request headers
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/csv'
        }
        
        logger.info("HClips collector initialized")
    
    def _make_request(self, params: Dict[str, Any]) -> str:
        """
        Make a request to the HClips feed API
        
        Args:
            params (dict): Query parameters
            
        Returns:
            str: CSV response content
        """
        try:
            # Implement rate limiting
            time.sleep(self.rate_limit_delay)
            
            # Make the request
            response = requests.get(
                self.BASE_URL,
                params=params,
                headers=self.headers,
                timeout=self.timeout
            )
            
            # Check for successful response
            response.raise_for_status()
            
            return response.text
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to HClips API: {e}")
            return ""
    
    def get_promo_feed(
        self,
        categories: List[str] = None,
        promo: str = "37496",
        only_hd: bool = True,
        limit: int = 1000,
        screenshot_format: str = "240x180"
    ) -> Dict[str, Any]:
        """
        Get promotional videos from HClips CSV feed
        
        Args:
            categories (list): List of categories to fetch
            promo (str): Promo ID
            only_hd (bool): Only fetch HD videos
            limit (int): Maximum number of videos to fetch
            screenshot_format (str): Screenshot dimensions
            
        Returns:
            dict: Parsed feed results
        """
        logger.info(f"Fetching HClips promo feed with {len(categories or [])} categories")
        
        # Default categories if none provided
        if categories is None:
            categories = [
                "Amateur", "Asian", "Blonde", "Brunette", "MILF", "Teen", 
                "Anal", "Big Tits", "Blowjob", "Hardcore", "Lesbian"
            ]
        
        # Set up parameters
        params = {
            'categories': ','.join(categories),
            'promo': promo,
            'feed_format': 'csv',
            'screenshot_format': screenshot_format,
            'limit': limit,
            'csv_separator': '|',
            'csv_columns': 'link'
        }
        
        if only_hd:
            params['only_hd'] = 'on'
        
        # Make the request
        csv_content = self._make_request(params)
        
        if not csv_content:
            return {"success": False, "error": "Failed to fetch CSV content"}
        
        # Parse CSV content
        videos = self._parse_csv_feed(csv_content)
        
        return {
            "success": True,
            "videos": videos,
            "count": len(videos),
            "categories": categories,
            "source": "hclips"
        }
    
    def _parse_csv_feed(self, csv_content: str) -> List[Dict[str, Any]]:
        """
        Parse CSV feed content
        
        Args:
            csv_content (str): Raw CSV content
            
        Returns:
            list: Parsed video data
        """
        videos = []
        
        try:
            # Parse CSV with pipe separator
            csv_reader = csv.reader(io.StringIO(csv_content), delimiter='|')
            
            for row_num, row in enumerate(csv_reader):
                if not row or len(row) == 0:
                    continue
                
                # The CSV contains just links, so we extract what we can
                link = row[0].strip() if row[0] else ""
                
                if not link or not link.startswith('http'):
                    continue
                
                # Extract video ID from link
                video_id = self._extract_video_id_from_link(link)
                
                # Create normalized video data
                video_data = {
                    "id": video_id,
                    "source": "hclips",
                    "title": f"HClips Video {video_id}",
                    "description": "Adult content from HClips",
                    "duration": 0,  # Not provided in CSV
                    "views": 0,     # Not provided in CSV
                    "likes": 0,     # Not provided in CSV
                    "uploaded_at": "",
                    "thumbnail_url": "",
                    "video_url": link,
                    "embed_url": self._generate_embed_url(link),
                    "tags": [],
                    "categories": [],
                    "success": True,
                    "raw_data": {
                        "link": link,
                        "row_num": row_num
                    }
                }
                
                videos.append(video_data)
                
        except Exception as e:
            logger.error(f"Error parsing CSV content: {e}")
        
        return videos
    
    def _extract_video_id_from_link(self, link: str) -> str:
        """
        Extract video ID from HClips link
        
        Args:
            link (str): HClips video link
            
        Returns:
            str: Video ID
        """
        try:
            # Extract ID from URL structure
            parts = link.split('/')
            for part in reversed(parts):
                if part and part.isdigit():
                    return part
            
            # Fallback: use hash of the link
            return str(hash(link) % 1000000)
        except:
            return str(hash(link) % 1000000)
    
    def _generate_embed_url(self, link: str) -> str:
        """
        Generate embed URL from video link
        
        Args:
            link (str): Original video link
            
        Returns:
            str: Embed URL
        """
        # This would need to be customized based on HClips embed structure
        return link.replace('/videos/', '/embed/')
    
    def get_all_categories_feed(self, limit: int = 500) -> Dict[str, Any]:
        """
        Get feed with all available categories
        
        Args:
            limit (int): Maximum number of videos to fetch
            
        Returns:
            dict: Feed results
        """
        # All categories from the original URL
        all_categories = [
            "African", "Albanian", "Algerian", "Amateur", "American", "Anal", "Arab", 
            "Armenian", "Asian", "Australian", "Austrian", "Azeri", "BBW", "BDSM", 
            "Ballbusting", "Bangladeshi", "Beach", "Behind The Scenes", "Belgian", 
            "Big Ass", "Big Cock", "Big Nipples", "Big Tits", "Bisexual Male", 
            "Blonde", "Blowjob", "Bolivian", "Bondage", "Bongacams", "Bosnian", 
            "Brazilian", "British", "Brunette", "Cam4", "Cambodian", "Cameltoe", 
            "Canadian", "Car", "Casting", "Celebrity", "Changing Room", "Chaturbate", 
            "Chilean", "Chinese", "Close-up", "Colombian", "Compilation", 
            "Costa Rican", "Couple", "Cowgirl", "Creampie", "Croatian", "Cuckold", 
            "Cum In Mouth", "Cumshot", "Cunnilingus", "Czech", "Deepthroat", 
            "Device Bondage", "Doggystyle", "Domination", "Double Penetration", 
            "Ebony", "Ecuadorian", "Egyptian", "Emo Girl", "Estonian", "European", 
            "Exhibitionism", "Face Sitting", "Facial", "Female Orgasm", "Femdom", 
            "Fetish", "Fingering", "Finnish", "Fisting", "Foot Fetish", "Footjob", 
            "French", "Funny", "Gagging", "Gangbang", "Gaping", "German", "Granny", 
            "Greek", "Group Sex", "Guatemalan", "HD", "Hairy", "Handcuffs", 
            "Handjob", "Hanging", "Hardcore", "Hidden Cam", "Hogtied", "Humiliation", 
            "Indian", "Indonesian", "Interracial", "Iranian", "Irish", "Israeli", 
            "Jamaican", "Japanese", "Jewish", "Korean", "Lactating", "Latex", 
            "Latina", "Latvian", "Lebanese", "Lesbian", "Lingerie", "Lithuanian", 
            "LiveJasmin", "MILF", "Macedonian", "Malaysian", "Massage", "Masturbation", 
            "Mature", "Mistress", "Moldavian", "Moroccan", "Muscular Man", 
            "MyFreeCams", "Nigerian", "Non Nude", "Norwegian", "Nudist", 
            "Old and Young", "Outdoor", "POV", "Pakistani", "Panamanian", "Pegging", 
            "Peruvian", "Philippine", "Piercing", "Pissing", "Pregnant", "Premium", 
            "Public", "Puerto Rican", "Red Head", "Rimming", "Romanian", "Runetki", 
            "Ruscams", "Russian", "Secretary", "Selfshot", "Shaved", "Shibari Bondage", 
            "Shower", "Singaporean", "Skinny", "Slovakian", "Slovenian", "Small Tits", 
            "Smoking", "Solo Female", "South African", "Spandex", "Spanking", "Squirt", 
            "Sri Lankan", "Step Fantasy", "Stickam", "Stockings", "Straight", 
            "Strapon", "Striptease", "Submissive", "Swallow Cum", "Swingers", 
            "Swiss", "Tattoo", "Teacher", "Teens (18+)", "Thai", "Threesome", 
            "Tight Clothes", "Toys", "Transsexual Men", "Tunisian", "Turkish", 
            "Twerk", "Upskirt", "Venezuelan", "Vintage", "Voyeur", "Webcam", 
            "Whipping", "Wife", "Xlovecam"
        ]
        
        return self.get_promo_feed(
            categories=all_categories,
            limit=limit
        )


# Factory function to create an HClips collector
def create_hclips_collector(config: Optional[Dict[str, Any]] = None) -> HClipsCollector:
    """
    Create an HClips collector instance
    
    Args:
        config (dict, optional): Configuration dictionary
        
    Returns:
        HClipsCollector: Collector instance
    """
    return HClipsCollector(config)
