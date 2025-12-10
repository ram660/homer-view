"""
YouTube Video Model - Enhanced video metadata with thumbnails
"""
from typing import Optional
from pydantic import BaseModel, Field


class YouTubeVideo(BaseModel):
    """YouTube video with thumbnail and metadata"""
    video_id: str = Field(..., description="YouTube video ID")
    title: str = Field(..., description="Video title")
    description: Optional[str] = Field(None, description="Video description (truncated)")
    thumbnail_url: str = Field(..., description="High quality thumbnail URL")
    thumbnail_medium: Optional[str] = Field(None, description="Medium quality thumbnail")
    thumbnail_default: Optional[str] = Field(None, description="Default quality thumbnail")
    channel_name: str = Field(..., description="Channel name")
    channel_id: Optional[str] = Field(None, description="Channel ID")
    published_at: Optional[str] = Field(None, description="Publication date ISO format")
    duration: Optional[str] = Field(None, description="Video duration (e.g., '10:45')")
    view_count: int = Field(0, description="Number of views")
    like_count: int = Field(0, description="Number of likes")
    url: str = Field(..., description="Full YouTube URL")
    embed_url: str = Field(..., description="Embeddable URL")
    is_trusted_channel: bool = Field(False, description="Whether from a trusted DIY channel")
    relevance_score: Optional[float] = Field(None, description="Relevance to the project (0-1)")
    
    @classmethod
    def from_youtube_api(cls, api_data: dict) -> "YouTubeVideo":
        """Create from YouTube API response"""
        video_id = api_data.get('video_id')
        snippet = api_data.get('snippet', {}) if 'snippet' in api_data else api_data
        thumbnails = snippet.get('thumbnails', {})
        
        return cls(
            video_id=video_id or api_data.get('id', {}).get('videoId', ''),
            title=snippet.get('title', 'Untitled'),
            description=snippet.get('description', '')[:200],
            thumbnail_url=thumbnails.get('high', {}).get('url', thumbnails.get('medium', {}).get('url', '')),
            thumbnail_medium=thumbnails.get('medium', {}).get('url'),
            thumbnail_default=thumbnails.get('default', {}).get('url'),
            channel_name=snippet.get('channelTitle', 'Unknown'),
            channel_id=snippet.get('channelId'),
            published_at=snippet.get('publishedAt'),
            duration=api_data.get('duration', 'Unknown'),
            view_count=api_data.get('view_count', 0),
            like_count=api_data.get('like_count', 0),
            url=api_data.get('url', f"https://www.youtube.com/watch?v={video_id}"),
            embed_url=f"https://www.youtube.com/embed/{video_id}",
            is_trusted_channel=api_data.get('is_trusted_channel', False),
            relevance_score=api_data.get('relevance_score')
        )
    
    def to_reference_dict(self) -> dict:
        """Convert to reference format for DIYGuide"""
        return {
            "type": "youtube_video",
            "title": self.title,
            "url": self.url,
            "embed_url": self.embed_url,
            "thumbnail": self.thumbnail_url,
            "thumbnail_medium": self.thumbnail_medium,
            "thumbnail_default": self.thumbnail_default,
            "channel": self.channel_name,
            "duration": self.duration,
            "views": self.view_count,
            "is_trusted": self.is_trusted_channel
        }

