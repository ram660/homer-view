import logging
import httpx
from typing import List, Dict, Any
from config import settings

logger = logging.getLogger(__name__)

class YoutubeService:
    """Service to search for YouTube videos."""
    
    def __init__(self):
        self.api_key = settings.youtube_api_key
        self.base_url = "https://www.googleapis.com/youtube/v3/search"

    async def search_videos(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Search for videos matching the query."""
        if not self.api_key:
            logger.warning("⚠️ No YouTube API Key configured. Skipping video search.")
            return []

        try:
            params = {
                "part": "snippet",
                "q": query,
                "type": "video",
                "maxResults": max_results,
                "key": self.api_key
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params, timeout=settings.youtube_timeout or 10.0)
                response.raise_for_status()
                data = response.json()

            videos = []
            for item in data.get("items", []):
                snippet = item.get("snippet", {})
                video_id = item.get("id", {}).get("videoId")
                if video_id:
                    videos.append({
                        "id": video_id,
                        "title": snippet.get("title"),
                        "description": snippet.get("description"),
                        "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url"),
                        "channel": snippet.get("channelTitle"),
                        "url": f"https://www.youtube.com/watch?v={video_id}"
                    })
            
            logger.info(f"✅ Found {len(videos)} YouTube videos for '{query}'")
            return videos

        except Exception as e:
            logger.error(f"❌ YouTube search failed for '{query}': {e}")
            return []

# Singleton instance
youtube_service = YoutubeService()
