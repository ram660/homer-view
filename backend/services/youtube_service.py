"""
YouTube Tutorial Search Service
Finds relevant how-to videos for transformation projects
"""

import logging
from typing import List, Dict, Any
import aiohttp
import os
from models.youtube_video import YouTubeVideo
from datetime import datetime, timedelta
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class YouTubeService:
    """Service to search for DIY tutorial videos on YouTube"""
    
    # Trusted DIY channels - prioritize these in search results
    TRUSTED_CHANNELS = [
        'Home RenoVision DIY',
        'This Old House',
        'Matt Risinger',
        'Home Repair Tutor',
        'The Handyman',
        'Handyman Startup',
        'DIY Creators',
        'Family Handyman',
        'REALITY RENOVISION',
        'TileCoach',
        'Vancouver Carpenter'
    ]
    
    def __init__(self):
        """Initialize YouTube service"""
        self.api_key = os.getenv('YOUTUBE_API_KEY')
        self.base_url = "https://www.googleapis.com/youtube/v3"
        logger.info(f"YouTube Service initialized with {len(self.TRUSTED_CHANNELS)} trusted channels")
    
    async def search_tutorial_videos(
        self,
        transformation_prompt: str,
        materials: List[str] = None,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant DIY tutorial videos
        
        Args:
            transformation_prompt: Description of transformation
            materials: List of materials involved (optional)
            max_results: Number of videos to return
            
        Returns:
            List of video metadata
        """
        try:
            if not self.api_key:
                logger.warning("YOUTUBE_API_KEY not set; returning YouTube search links (no API).")
                search_query = self._build_search_query(transformation_prompt, materials)
                return self._get_search_link_videos(search_query, max_results)

            # Build search query
            search_query = self._build_search_query(transformation_prompt, materials)
            
            logger.info(f"Searching YouTube for: {search_query}")
            
            # Call YouTube API
            async with aiohttp.ClientSession() as session:
                params = {
                    'part': 'snippet',
                    'q': search_query,
                    'type': 'video',
                    'maxResults': max_results,
                    'order': 'relevance',
                    'videoDuration': 'medium',  # 4-20 minutes
                    'videoDefinition': 'high',
                    'relevanceLanguage': 'en',
                    'key': self.api_key
                }
                
                async with session.get(f"{self.base_url}/search", params=params) as response:
                    if response.status != 200:
                        logger.error(f"YouTube API error: {response.status}")
                        return self._get_search_link_videos(search_query, max_results)
                    
                    data = await response.json()
                    
                    # Get video statistics for better filtering
                    video_ids = [item['id']['videoId'] for item in data.get('items', [])]
                    video_stats = await self._get_video_statistics(video_ids, session)
                    
                    # Process results
                    videos = []
                    for item in data.get('items', []):
                        video_id = item['id']['videoId']
                        snippet = item['snippet']
                        stats = video_stats.get(video_id, {})
                        channel = snippet['channelTitle']
                        
                        # Check if from trusted channel
                        is_trusted = any(trusted.lower() in channel.lower() for trusted in self.TRUSTED_CHANNELS)
                        
                        # Get all thumbnail sizes
                        thumbnails = snippet.get('thumbnails', {})

                        videos.append({
                            'video_id': video_id,
                            'title': snippet['title'],
                            'description': snippet['description'][:200],  # Truncate
                            'snippet': snippet,  # Include full snippet for YouTubeVideo model
                            'thumbnail': thumbnails.get('high', {}).get('url', thumbnails.get('medium', {}).get('url', '')),
                            'channel': channel,
                            'published_at': snippet['publishedAt'],
                            'url': f"https://www.youtube.com/watch?v={video_id}",
                            'view_count': stats.get('viewCount', 0),
                            'like_count': stats.get('likeCount', 0),
                            'duration': stats.get('duration', 'Unknown'),
                            'is_trusted_channel': is_trusted
                        })
                    
                    # Sort: Trusted channels first, then by view count
                    videos.sort(key=lambda v: (not v['is_trusted_channel'], -v['view_count']))
                    
                    # Deduplicate videos (P2 requirement)
                    videos = self._deduplicate_videos(videos, max_results)
                    
                    trusted_count = sum(1 for v in videos if v['is_trusted_channel'])
                    logger.info(f"Found {len(videos)} tutorial videos after deduplication ({trusted_count} from trusted channels)")
                    return videos
                    
        except Exception as e:
            logger.error(f"YouTube search error: {str(e)}")
            search_query = self._build_search_query(transformation_prompt, materials)
            return self._get_search_link_videos(search_query, max_results)
    
    def _deduplicate_videos(self, videos: List[Dict[str, Any]], max_results: int) -> List[Dict[str, Any]]:
        """Deduplicate videos based on title similarity and recency.
        
        Args:
            videos: List of video metadata
            max_results: Maximum number of videos to return
            
        Returns:
            Deduplicated list of videos
        """
        if not videos:
            return videos
        
        deduplicated = []
        seen_video_ids = set()
        
        # Filter out videos older than 5 years
        cutoff_date = datetime.now() - timedelta(days=365*5)
        
        for video in videos:
            video_id = video['video_id']
            
            # Skip if already seen
            if video_id in seen_video_ids:
                continue
            
            # Check publish date
            try:
                published_at = datetime.fromisoformat(video['published_at'].replace('Z', '+00:00'))
                if published_at < cutoff_date:
                    logger.debug(f"Skipping old video: {video['title']} (published {published_at.year})")
                    continue
            except Exception:
                pass  # If date parsing fails, include the video
            
            # Check for title similarity with existing videos
            is_duplicate = False
            for existing in deduplicated:
                similarity = self._title_similarity(video['title'], existing['title'])
                if similarity > 0.8:  # 80% similar titles
                    logger.debug(f"Skipping similar video: '{video['title']}' vs '{existing['title']}' (similarity: {similarity:.2f})")
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                deduplicated.append(video)
                seen_video_ids.add(video_id)
                
                # Stop once we have enough unique videos
                if len(deduplicated) >= max_results:
                    break
        
        logger.info(f"Deduplicated {len(videos)} videos to {len(deduplicated)} unique videos")
        return deduplicated
    
    def _title_similarity(self, title1: str, title2: str) -> float:
        """Calculate similarity between two video titles using sequence matching.
        
        Returns:
            Similarity score from 0.0 to 1.0
        """
        # Normalize titles (lowercase, strip whitespace)
        t1 = title1.lower().strip()
        t2 = title2.lower().strip()
        
        # Use SequenceMatcher for similarity
        return SequenceMatcher(None, t1, t2).ratio()
    
    async def _get_video_statistics(
        self,
        video_ids: List[str],
        session: aiohttp.ClientSession
    ) -> Dict[str, Dict[str, Any]]:
        """Get detailed statistics for videos"""
        try:
            if not video_ids:
                return {}
            
            params = {
                'part': 'statistics,contentDetails',
                'id': ','.join(video_ids),
                'key': self.api_key
            }
            
            async with session.get(f"{self.base_url}/videos", params=params) as response:
                if response.status != 200:
                    return {}
                
                data = await response.json()
                
                stats = {}
                for item in data.get('items', []):
                    video_id = item['id']
                    stats[video_id] = {
                        'viewCount': int(item['statistics'].get('viewCount', 0)),
                        'likeCount': int(item['statistics'].get('likeCount', 0)),
                        'duration': item['contentDetails'].get('duration', 'Unknown')
                    }
                
                return stats
                
        except Exception as e:
            logger.warning(f"Could not get video statistics: {e}")
            return {}
    
    def _build_search_query(self, transformation_prompt: str, materials: List[str] = None) -> str:
        """Build effective search query"""
        # Add "DIY tutorial" to get instructional content
        query = f"DIY {transformation_prompt or 'renovation'} tutorial how to"
        
        # Add specific materials if provided
        if materials and len(materials) > 0 and materials[0]:
            # Add most relevant material
            query += f" {materials[0]}"
        
        return query[:100]  # YouTube query limit
    
    def _get_search_link_videos(self, search_query: str, max_results: int) -> List[Dict[str, Any]]:
        """Fallback videos that are real YouTube search links (no mock thumbnails)."""
        import urllib.parse

        q = urllib.parse.quote(search_query)
        url = f"https://www.youtube.com/results?search_query={q}"

        videos: List[Dict[str, Any]] = []
        for i in range(max_results):
            videos.append(
                {
                    "video_id": "",
                    "title": f"YouTube search: {search_query}",
                    "description": "Open YouTube search results for project-specific tutorials.",
                    "thumbnail": "",
                    "channel": "",
                    "published_at": "",
                    "url": url,
                    "view_count": 0,
                    "like_count": 0,
                    "duration": "",
                    "is_trusted_channel": False,
                    "suggested_search": search_query,
                }
            )
        return videos

    def convert_to_youtube_videos(self, video_dicts: List[Dict[str, Any]]) -> List[YouTubeVideo]:
        """Convert video dictionaries to YouTubeVideo objects"""
        youtube_videos = []
        for video_data in video_dicts:
            try:
                youtube_video = YouTubeVideo.from_youtube_api(video_data)
                youtube_videos.append(youtube_video)
            except Exception as e:
                logger.warning(f"Failed to convert video to YouTubeVideo: {e}")
                continue
        return youtube_videos


# Singleton instance
youtube_service = YouTubeService()
