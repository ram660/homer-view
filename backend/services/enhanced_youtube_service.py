"""
Enhanced YouTube Service with Trusted Channel Filtering

Provides intelligent YouTube video search with:
- Trusted channel validation
- Video quality scoring
- Category-specific filtering
- Fallback mechanisms
"""

import json
import logging
import httpx
from pathlib import Path
from typing import List, Dict, Any, Optional
from config import settings

logger = logging.getLogger(__name__)


class EnhancedYoutubeService:
    """Enhanced YouTube service with trusted channel filtering."""
    
    def __init__(self, config_path: Optional[Path] = None):
        self.api_key = settings.youtube_api_key
        self.base_url = "https://www.googleapis.com/youtube/v3/search"
        
        # Load trusted channels configuration
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "trusted_channels.json"
        
        self.trusted_channels = self._load_trusted_channels(config_path)
        self.scoring_weights = self.trusted_channels.get("scoring_weights", {})
        self.duration_prefs = self.trusted_channels.get("video_duration_preferences", {})
        self.fallback_config = self.trusted_channels.get("fallback_strategy", {})
    
    def _load_trusted_channels(self, config_path: Path) -> Dict[str, Any]:
        """Load trusted channels from configuration file."""
        try:
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    logger.info(f"✅ Loaded trusted channels config: {len(config.get('categories', {}))} categories")
                    return config
            else:
                logger.warning(f"⚠️ Trusted channels config not found at {config_path}")
                return {"categories": {}, "scoring_weights": {}, "fallback_strategy": {"enabled": True}}
        except Exception as e:
            logger.error(f"❌ Failed to load trusted channels: {e}")
            return {"categories": {}, "scoring_weights": {}, "fallback_strategy": {"enabled": True}}
    
    def get_trusted_channels_for_category(self, category: str) -> List[Dict[str, Any]]:
        """Get list of trusted channels for a specific category."""
        categories = self.trusted_channels.get("categories", {})
        
        # Direct category match
        if category in categories:
            return categories[category]
        
        # Fallback to general_diy
        if "general_diy" in categories:
            logger.info(f"No specific channels for '{category}', using general_diy")
            return categories["general_diy"]
        
        return []
    
    async def search_videos_with_channel_filter(
        self,
        query: str,
        category: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for videos with trusted channel filtering.
        
        Args:
            query: Search query
            category: Category for channel filtering (plumbing, electrical, etc.)
            max_results: Number of results to return
            
        Returns:
            List of videos with quality scores and trust information
        """
        if not self.api_key:
            logger.warning("⚠️ No YouTube API Key configured. Returning mock data.")
            return self._get_mock_videos(query, category)
        
        try:
            trusted_channels = self.get_trusted_channels_for_category(category)
            
            if not trusted_channels:
                logger.warning(f"No trusted channels found for category '{category}'")
                # Fall back to regular search
                return await self.search_videos(query, max_results)
            
            # Search with channel filter
            all_videos = []
            
            # Try searching within trusted channels first
            for channel in trusted_channels[:5]:  # Top 5 trusted channels
                channel_id = channel.get("channel_id")
                if channel_id:
                    channel_videos = await self._search_by_channel(
                        query=query,
                        channel_id=channel_id,
                        max_results=2
                    )
                    
                    # Add trust information to videos
                    for video in channel_videos:
                        video["channel_trust_score"] = channel.get("trust_score", 50)
                        video["is_trusted"] = True
                        video["channel_specialty"] = channel.get("specialty", [])
                    
                    all_videos.extend(channel_videos)
            
            # Score and sort videos
            scored_videos = []
            for video in all_videos:
                score = self._calculate_video_quality_score(video)
                video["quality_score"] = score
                scored_videos.append(video)
            
            # Sort by quality score
            scored_videos.sort(key=lambda x: x["quality_score"], reverse=True)
            
            # Check if we have enough results
            if len(scored_videos) >= self.fallback_config.get("min_trusted_results", 2):
                logger.info(f"✅ Found {len(scored_videos)} videos from trusted channels")
                return scored_videos[:max_results]
            
            # Fallback: add general search results
            if self.fallback_config.get("enabled", True):
                logger.info(f"⚠️ Only {len(scored_videos)} trusted videos, adding general search results")
                general_results = await self.search_videos(query, max_results)
                
                # Mark as non-trusted
                for video in general_results:
                    if video not in scored_videos:
                        video["is_trusted"] = False
                        video["channel_trust_score"] = 50  # Neutral score
                        video["quality_score"] = self._calculate_video_quality_score(video)
                        scored_videos.append(video)
                
                # Re-sort
                scored_videos.sort(key=lambda x: x["quality_score"], reverse=True)
                return scored_videos[:max_results]
            
            return scored_videos[:max_results]
            
        except Exception as e:
            logger.error(f"❌ Enhanced search failed: {e}")
            # Fallback to basic search
            return await self.search_videos(query, max_results)
    
    async def _search_by_channel(
        self,
        query: str,
        channel_id: str,
        max_results: int = 2
    ) -> List[Dict[str, Any]]:
        """Search for videos within a specific channel."""
        try:
            params = {
                "part": "snippet",
                "q": query,
                "channelId": channel_id,
                "type": "video",
                "maxResults": max_results,
                "order": "relevance",
                "key": self.api_key
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.base_url,
                    params=params,
                    timeout=settings.youtube_timeout or 10.0
                )
                response.raise_for_status()
                data = response.json()
            
            videos = []
            for item in data.get("items", []):
                video = self._parse_video_item(item)
                if video:
                    videos.append(video)
            
            return videos
            
        except Exception as e:
            logger.error(f"❌ Channel search failed for {channel_id}: {e}")
            return []
    
    async def search_videos(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Basic video search without channel filtering (fallback)."""
        if not self.api_key:
            logger.warning("⚠️ No YouTube API Key configured. Skipping video search.")
            return []
        
        try:
            params = {
                "part": "snippet,statistics",
                "q": query,
                "type": "video",
                "maxResults": max_results,
                "order": "relevance",
                "key": self.api_key
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.base_url,
                    params=params,
                    timeout=settings.youtube_timeout or 10.0
                )
                response.raise_for_status()
                data = response.json()
            
            videos = []
            for item in data.get("items", []):
                video = self._parse_video_item(item)
                if video:
                    videos.append(video)
            
            logger.info(f"✅ Found {len(videos)} YouTube videos for '{query}'")
            return videos
            
        except Exception as e:
            logger.error(f"❌ YouTube search failed for '{query}': {e}")
            return []
    
    def _parse_video_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse a video item from YouTube API response."""
        try:
            snippet = item.get("snippet", {})
            video_id = item.get("id", {}).get("videoId")
            
            if not video_id:
                return None
            
            statistics = item.get("statistics", {})
            
            return {
                "id": video_id,
                "title": snippet.get("title"),
                "description": snippet.get("description"),
                "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url"),
                "channel": snippet.get("channelTitle"),
                "channel_id": snippet.get("channelId"),
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "published_at": snippet.get("publishedAt"),
                "view_count": int(statistics.get("viewCount", 0)) if statistics.get("viewCount") else 0
            }
        except Exception as e:
            logger.error(f"Error parsing video item: {e}")
            return None
    
    def _calculate_video_quality_score(self, video: Dict[str, Any]) -> float:
        """
        Calculate video quality score based on multiple factors.
        
        Scoring components:
        - Channel trust score (40%)
        - View count relative to average (20%)
        - Video age (20%)
        - Video duration preference (20%)
        """
        score = 0.0
        weights = self.scoring_weights
        
        # 1. Channel trust score (0-100, weighted 40%)
        trust_score = video.get("channel_trust_score", 50)
        score += trust_score * weights.get("channel_trust_score", 0.40)
        
        # 2. View count (normalized, weighted 20%)
        view_count = video.get("view_count", 0)
        if view_count > 0:
            # Normalize view count (log scale)
            import math
            normalized_views = min(100, (math.log10(view_count + 1) / math.log10(1000000)) * 100)
            score += normalized_views * weights.get("view_count_relative", 0.20)
        
        # 3. Video age (newer is slightly better, weighted 20%)
        # TODO: Parse published_at and calculate age score
        # For now, give neutral score
        score += 70 * weights.get("video_age", 0.20)
        
        # 4. Duration preference (weighted 20%)
        # TODO: Fetch video duration and score based on preferences
        # For now, give neutral score
        score += 70 * weights.get("video_duration", 0.20)
        
        return round(score, 2)
    
    def _get_mock_videos(self, query: str, category: str) -> List[Dict[str, Any]]:
        """Return mock videos for testing without API key."""
        return [
            {
                "id": "mock_video_1",
                "title": f"{query} - Professional Tutorial",
                "description": f"Learn how to {query} with this comprehensive guide",
                "thumbnail": "https://via.placeholder.com/480x360",
                "channel": "This Old House",
                "channel_id": "UC2rzsm1Qi6N1X-wuOg_p0Ng",
                "url": "https://www.youtube.com/watch?v=mock1",
                "is_trusted": True,
                "channel_trust_score": 98,
                "quality_score": 95.5
            },
            {
                "id": "mock_video_2",
                "title": f"{query} - Step by Step DIY Guide",
                "description": f"Complete step-by-step instructions for {query}",
                "thumbnail": "https://via.placeholder.com/480x360",
                "channel": "Home RenoVision DIY",
                "channel_id": "UCqJEcVvdEDVPfgvazApxo0A",
                "url": "https://www.youtube.com/watch?v=mock2",
                "is_trusted": True,
                "channel_trust_score": 90,
                "quality_score": 88.0
            }
        ]


# Singleton instance
enhanced_youtube_service = EnhancedYoutubeService()


# For backward compatibility
class YoutubeService:
    """Backward compatible wrapper for existing code."""
    
    def __init__(self):
        self.enhanced_service = enhanced_youtube_service
    
    async def search_videos(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Search videos (fallback to basic search)."""
        return await self.enhanced_service.search_videos(query, max_results)


# Singleton instance for existing code
youtube_service = YoutubeService()
