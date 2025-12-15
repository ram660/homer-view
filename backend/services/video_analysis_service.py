"""
Video Analysis Service - Gemini 2.5 Video Understanding

Uses Gemini 2.5 Flash/Pro to analyze YouTube DIY tutorial videos:
- Direct YouTube URL processing (no download required)
- Timeline extraction with timestamps
- Tools, materials, and cost estimation
- Safety warnings detection
- Timestamp-based Q&A
"""

import os
import json
import re
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content

logger = logging.getLogger(__name__)


@dataclass
class TimelineStep:
    """Represents a step in the video timeline."""
    sequence_number: int
    start_timestamp: str  # MM:SS format
    end_timestamp: Optional[str]
    title: str
    description: str
    tools_needed: List[str]
    materials_needed: List[str]
    estimated_duration_minutes: Optional[int]


@dataclass
class VideoAnalysis:
    """Complete video analysis result."""
    video_url: str
    title: str
    duration_seconds: int
    difficulty: str  # beginner, intermediate, advanced
    
    # Timeline
    timeline: List[Dict[str, Any]]
    
    # Resources
    tools: List[Dict[str, str]]
    materials: List[Dict[str, Any]]
    
    # Estimates
    time_estimate: str
    cost_estimate: str
    room_dimensions: Optional[Dict[str, float]]
    
    # Safety
    safety_warnings: List[str]
    
    # Metadata
    confidence_score: float


class VideoAnalysisService:
    """Service for analyzing DIY tutorial videos using Gemini 2.5."""
    
    def __init__(self):
        """Initialize the video analysis service."""
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        genai.configure(api_key=self.api_key)
        
        # Use Gemini 2.5 Flash by default (cost-effective)
        self.flash_model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.pro_model = genai.GenerativeModel('gemini-2.0-flash-exp')  # Fallback to flash for now
    
    async def analyze_diy_video(
        self,
        youtube_url: str,
        use_flash: bool = True,
        include_timestamp_qa: bool = False
    ) -> Dict[str, Any]:
        """
        Comprehensive analysis of a DIY tutorial video.
        
        Args:
            youtube_url: YouTube video URL
            use_flash: Use Gemini 2.5 Flash (cheaper) vs Pro (better)
            include_timestamp_qa: Whether to enable timestamp-based Q&A
        
        Returns:
            Complete video analysis dictionary
        """
        try:
            logger.info(f"Analyzing video: {youtube_url}")
            
            # Choose model
            model = self.flash_model if use_flash else self.pro_model
            
            # Create analysis prompt
            analysis_prompt = self._build_analysis_prompt()
            
            # Generate content with video URL
            response = model.generate_content([
                content.Part(
                    file_data=content.FileData(
                        file_uri=youtube_url
                    )
                ),
                content.Part(text=analysis_prompt)
            ])
            
            # Parse response
            result = self._parse_analysis_response(response.text, youtube_url)
            
            logger.info(f"Video analysis complete: {len(result.get('timeline', []))} steps found")
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing video {youtube_url}: {e}")
            raise
    
    async def extract_timeline_with_steps(
        self,
        youtube_url: str,
        use_flash: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Extract detailed timeline with step-by-step instructions.
        
        Args:
            youtube_url: YouTube video URL
            use_flash: Use Gemini 2.5 Flash vs Pro
        
        Returns:
            List of timeline steps with timestamps
        """
        try:
            model = self.flash_model if use_flash else self.pro_model
            
            timeline_prompt = self._build_timeline_prompt()
            
            response = model.generate_content([
                content.Part(file_data=content.FileData(file_uri=youtube_url)),
                content.Part(text=timeline_prompt)
            ])
            
            timeline = self._parse_timeline_response(response.text)
            
            return timeline
            
        except Exception as e:
            logger.error(f"Error extracting timeline: {e}")
            raise
    
    async def answer_timestamp_question(
        self,
        youtube_url: str,
        timestamp: str,
        question: str,
        use_flash: bool = True
    ) -> str:
        """
        Answer a question about a specific moment in the video.
        
        Args:
            youtube_url: YouTube video URL
            timestamp: MM:SS format (e.g., "2:35")
            question: Question about that timestamp
            use_flash: Use Gemini 2.5 Flash vs Pro
        
        Returns:
            Answer to the question
        """
        try:
            model = self.flash_model if use_flash else self.pro_model
            
            prompt = f"""
At timestamp {timestamp} in this video, the user asks:

"{question}"

Please answer based on what's happening at that exact moment in the video. 
Be specific and reference visual/audio details from that timestamp.
"""
            
            response = model.generate_content([
                content.Part(file_data=content.FileData(file_uri=youtube_url)),
                content.Part(text=prompt)
            ])
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error answering timestamp question: {e}")
            raise
    
    def _build_analysis_prompt(self) -> str:
        """Build the comprehensive analysis prompt."""
        return """
Analyze this DIY home improvement tutorial video comprehensively.

**Extract the following information in JSON format:**

```json
{
  "title": "Video title",
  "duration_seconds": 0,
  "difficulty": "beginner|intermediate|advanced",
  
  "timeline": [
    {
      "sequence_number": 1,
      "start": "MM:SS",
      "end": "MM:SS",
      "title": "Step title",
      "description": "What happens in this step",
      "tools_needed": ["tool1", "tool2"],
      "materials_needed": ["material1", "material2"]
    }
  ],
  
  "tools": [
    {
      "name": "Tool name",
      "purpose": "What it's used for",
      "required": true/false
    }
  ],
  
  "materials": [
    {
      "name": "Material name",
      "quantity": "Amount needed",
      "unit": "sq ft|linear ft|pieces|etc",
      "estimated_cost_cad": 0
    }
  ],
  
  "time_estimate": "X hours/days",
  "cost_estimate": "$XXX - $XXX CAD",
  
  "room_dimensions": {
    "floor_area_m2": 0,
    "ceiling_height_m": 0,
    "notes": "Any dimensions mentioned"
  },
  
  "safety_warnings": [
    "Warning 1",
    "Warning 2"
  ],
  
  "key_techniques": [
    "Technique 1",
    "Technique 2"
  ],
  
  "common_mistakes_to_avoid": [
    "Mistake 1",
    "Mistake 2"
  ]
}
```

**Important:**
- Use exact timestamps (MM:SS format)
- Be specific about quantities and costs
- Identify ALL safety warnings mentioned
- Note the skill level required
- Extract room dimensions if mentioned
- List all tools and materials in order of use
"""
    
    def _build_timeline_prompt(self) -> str:
        """Build the timeline extraction prompt."""
        return """
Extract a detailed step-by-step timeline from this DIY tutorial video.

For each step, provide:
1. Sequence number (1, 2, 3...)
2. Start timestamp (MM:SS)
3. End timestamp (MM:SS)
4. Title (brief, actionable)
5. Description (what to do)
6. Tools needed for this step
7. Materials needed for this step
8. Estimated duration for this step

Return as JSON array:

```json
[
  {
    "sequence_number": 1,
    "start": "0:15",
    "end": "1:30",
    "title": "Measure and mark cabinet locations",
    "description": "Use tape measure to mark cabinet positions on wall. Mark stud locations with pencil.",
    "tools": ["tape measure", "pencil", "level"],
    "materials": ["painter's tape"],
    "duration_minutes": 5
  }
]
```
"""
    
    def _parse_analysis_response(self, response_text: str, youtube_url: str) -> Dict[str, Any]:
        """Parse the analysis response from Gemini."""
        try:
            # Extract JSON from response
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to parse the whole response as JSON
                json_str = response_text
            
            data = json.loads(json_str)
            
            # Add URL
            data['video_url'] = youtube_url
            
            # Add confidence score (default 0.8 for now)
            data['confidence_score'] = 0.8
            
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Response text: {response_text[:500]}")
            
            # Return minimal structure
            return {
                'video_url': youtube_url,
                'title': 'Unknown',
                'timeline': [],
                'tools': [],
                'materials': [],
                'safety_warnings': [],
                'confidence_score': 0.3,
                'error': 'Failed to parse video analysis'
            }
    
    def _parse_timeline_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse the timeline response from Gemini."""
        try:
            # Extract JSON array
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                json_str = response_text
            
            timeline = json.loads(json_str)
            
            # Ensure it's a list
            if not isinstance(timeline, list):
                timeline = [timeline]
            
            return timeline
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse timeline JSON: {e}")
            return []
    
    async def compare_multiple_videos(
        self,
        youtube_urls: List[str],
        comparison_criteria: Optional[List[str]] = None,
        use_flash: bool = True
    ) -> Dict[str, Any]:
        """
        Compare multiple tutorial videos and recommend the best one.
        
        Args:
            youtube_urls: List of YouTube URLs to compare (max 10)
            comparison_criteria: What to compare (difficulty, cost, time, etc.)
            use_flash: Use Gemini 2.5 Flash vs Pro
        
        Returns:
            Comparison analysis with recommendation
        """
        if len(youtube_urls) > 10:
            raise ValueError("Maximum 10 videos can be compared at once")
        
        try:
            # Analyze each video
            analyses = []
            for url in youtube_urls:
                analysis = await self.analyze_diy_video(url, use_flash=use_flash)
                analyses.append(analysis)
            
            # Build comparison prompt
            criteria = comparison_criteria or ['difficulty', 'cost', 'time', 'quality']
            
            comparison_prompt = f"""
Compare these {len(analyses)} DIY tutorial videos and recommend the best one.

**Videos:**
{json.dumps(analyses, indent=2)}

**Comparison Criteria:**
{json.dumps(criteria)}

**Provide:**
1. Side-by-side comparison table
2. Pros and cons of each
3. Recommended video with reasoning
4. Who each video is best suited for (beginner/intermediate/advanced)

Return as JSON:

```json
{{
  "comparison_table": [
    {{"video": "Title 1", "difficulty": "beginner", "cost": "$500", "time": "6 hours"}},
    {{"video": "Title 2", "difficulty": "intermediate", "cost": "$700", "time": "4 hours"}}
  ],
  "pros_and_cons": [
    {{"video": "Title 1", "pros": ["..."], "cons": ["..."]}},
  ],
  "recommendation": {{
    "video_url": "...",
    "title": "...",
    "reasons": ["reason 1", "reason 2"],
    "best_for": "beginners with limited budget"
  }}
}}
```
"""
            
            model = self.flash_model if use_flash else self.pro_model
            response = model.generate_content(comparison_prompt)
            
            # Parse comparison
            json_match = re.search(r'```json\s*(.*?)\s*```', response.text, re.DOTALL)
            if json_match:
                comparison = json.loads(json_match.group(1))
            else:
                comparison = json.loads(response.text)
            
            return {
                'videos_analyzed': analyses,
                'comparison': comparison
            }
            
        except Exception as e:
            logger.error(f"Error comparing videos: {e}")
            raise


# Singleton instance
_video_service = None

def get_video_analysis_service() -> VideoAnalysisService:
    """Get or create the singleton video analysis service."""
    global _video_service
    if _video_service is None:
        _video_service = VideoAnalysisService()
    return _video_service
