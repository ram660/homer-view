"""
Intelligent Tutorial Matcher - Smart YouTube Tutorial Matching

Matches YouTube DIY tutorials to user's actual room conditions by:
- Building smart search queries from room analysis data
- Analyzing candidate videos
- Calculating compatibility scores
- Ranking results with detailed reasoning
"""

import os
import re
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class TutorialMatch:
    """Represents a matched tutorial with compatibility scoring."""
    video_url: str
    title: str
    thumbnail: str
    compatibility_score: int  # 0-100
    compatibility_reasons: List[str]
    video_analysis: Dict[str, Any]
    personalized_adjustments: Dict[str, Any]


class IntelligentTutorialMatcher:
    """Match YouTube tutorials to user's specific room conditions."""
    
    def __init__(self, youtube_api_key: Optional[str] = None, gemini_api_key: Optional[str] = None):
        """Initialize the tutorial matcher."""
        self.youtube_api_key = youtube_api_key or os.getenv('YOUTUBE_API_KEY')
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        
        # Import services
        from services.video_analysis_service import VideoAnalysisService
        
        # Only initialize video service if API key is available
        if self.gemini_api_key:
            self.video_service = VideoAnalysisService(api_key=self.gemini_api_key)
        else:
            self.video_service = None
            logger.warning("VideoAnalysisService not initialized - GEMINI_API_KEY not set")
    
    async def find_best_tutorials(
        self,
        room_analysis: dict,
        spatial_data: dict,
        user_goals: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find YouTube tutorials that match user's specific room situation.
        
        Args:
            room_analysis: Comprehensive room analysis (500+ fields)
            spatial_data: Spatial analysis with dimensions
            user_goals: User's transformation request
            max_results: Number of tutorials to return
        
        Returns:
            List of tutorials ranked by compatibility score
        """
        try:
            logger.info(f"Finding tutorials for: {user_goals}")
            
            # Step 1: Build intelligent search query
            search_params = self._build_search_params(
                room_analysis, spatial_data, user_goals
            )
            
            smart_query = self._build_smart_query(search_params)
            logger.info(f"Smart search query: {smart_query}")
            
            # Step 2: Search YouTube
            tutorials = await self._search_youtube(smart_query, max_results * 2)
            
            if not tutorials:
                logger.warning("No tutorials found")
                return []
            
            # Step 3: Analyze each tutorial
            analyzed = []
            
            # Skip video analysis if service not available (no API key)
            if not self.video_service:
                logger.warning("Video analysis skipped - returning search results only")
                # Return basic search results without analysis
                for tutorial in tutorials[:max_results]:
                    analyzed.append({
                        **tutorial,
                        'video_analysis': {},
                        'compatibility_score': 50,  # Neutral score
                        'compatibility_reasons': ['ℹ️ Video analysis unavailable - API key not set'],
                        'personalized_adjustments': {}
                    })
                return analyzed
            
            for tutorial in tutorials[:max_results]:
                try:
                    video_data = await self.video_service.analyze_diy_video(
                        tutorial['url'],
                        use_flash=True
                    )
                    
                    # Step 4: Calculate compatibility
                    compatibility = self._calculate_compatibility(
                        video_data=video_data,
                        room_analysis=room_analysis,
                        spatial_data=spatial_data
                    )
                    
                    # Step 5: Generate personalized adjustments
                    adjustments = self._generate_adjustments(
                        video_data, room_analysis, spatial_data
                    )
                    
                    analyzed.append({
                        **tutorial,
                        'video_analysis': video_data,
                        'compatibility_score': compatibility['score'],
                        'compatibility_reasons': compatibility['reasons'],
                        'personalized_adjustments': adjustments
                    })
                    
                except Exception as e:
                    logger.error(f"Error analyzing tutorial {tutorial['url']}: {e}")
                    continue
            
            # Step 6: Sort by compatibility score
            analyzed.sort(key=lambda x: x['compatibility_score'], reverse=True)
            
            logger.info(f"Found {len(analyzed)} compatible tutorials")
            return analyzed[:max_results]
            
        except Exception as e:
            logger.error(f"Error finding tutorials: {e}")
            raise
    
    def _build_search_params(
        self,
        room_analysis: dict,
        spatial_data: dict,
        user_goals: str
    ) -> Dict[str, Any]:
        """Extract key characteristics for smart search."""
        params = {
            'base_query': user_goals,
            'room_size': self._categorize_room_size(spatial_data),
            'skill_level': self._determine_skill_level(room_analysis),
            'existing_materials': [],
            'special_conditions': []
        }
        
        # Extract materials
        materials = room_analysis.get('materials', [])
        if materials:
            params['existing_materials'] = [
                m.get('material', '') for m in materials[:3]  # Top 3
            ]
        
        # Check for hazards
        hazards = room_analysis.get('hazards', [])
        if hazards:
            params['special_conditions'].append('safety-focused')
        
        # Check condition
        condition = room_analysis.get('condition_assessment', {}).get('overall_condition')
        if condition in ['poor', 'fair']:
            params['special_conditions'].append('beginner-friendly')
        
        return params
    
    def _categorize_room_size(self, spatial_data: dict) -> str:
        """Categorize room as small/medium/large."""
        dimensions = spatial_data.get('dimensions', {})
        area_m2 = dimensions.get('floor_area_m2', 15)
        
        if area_m2 < 10:
            return 'small'
        elif area_m2 < 20:
            return 'medium'
        else:
            return 'large'
    
    def _determine_skill_level(self, room_analysis: dict) -> str:
        """Determine recommended skill level based on hazards."""
        hazards = room_analysis.get('hazards', [])
        
        critical_count = sum(1 for h in hazards if h.get('severity') == 'CRITICAL')
        high_count = sum(1 for h in hazards if h.get('severity') == 'HIGH')
        
        if critical_count > 0:
            return 'professional'
        elif high_count > 2:
            return 'advanced'
        elif high_count > 0:
            return 'intermediate'
        else:
            return 'beginner'
    
    def _build_smart_query(self, params: Dict[str, Any]) -> str:
        """Build intelligent YouTube search query."""
        query_parts = [params['base_query']]
        
        # Add room size
        if params['room_size'] == 'small':
            query_parts.append('small space')
        
        # Add skill level
        if params['skill_level'] == 'beginner':
            query_parts.append('DIY beginner')
        elif params['skill_level'] == 'intermediate':
            query_parts.append('DIY')
        
        # Add materials (first one only)
        if params['existing_materials']:
            query_parts.append(params['existing_materials'][0])
        
        # Add special conditions
        if 'beginner-friendly' in params.get('special_conditions', []):
            query_parts.append('step by step')
        
        return ' '.join(query_parts)
    
    async def _search_youtube(self, query: str, max_results: int = 10) -> List[Dict[str, str]]:
        """Search YouTube for tutorials."""
        if not self.youtube_api_key:
            logger.warning("YouTube API key not set, using mock data")
            return self._get_mock_tutorials(query)
        
        try:
            import aiohttp
            
            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': query,
                'type': 'video',
                'maxResults': max_results,
                'key': self.youtube_api_key,
                'relevanceLanguage': 'en',
                'videoDuration': 'medium'  # 4-20 minutes
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        logger.error(f"YouTube API error: {response.status}")
                        return self._get_mock_tutorials(query)
                    
                    data = await response.json()
                    
                    tutorials = []
                    for item in data.get('items', []):
                        video_id = item['id']['videoId']
                        snippet = item['snippet']
                        
                        tutorials.append({
                            'url': f"https://www.youtube.com/watch?v={video_id}",
                            'title': snippet['title'],
                            'thumbnail': snippet['thumbnails']['high']['url'],
                            'channel': snippet['channelTitle']
                        })
                    
                    return tutorials
        
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return self._get_mock_tutorials(query)
    
    def _get_mock_tutorials(self, query: str) -> List[Dict[str, str]]:
        """Return mock tutorials for testing without API key."""
        return [
            {
                'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                'title': f'{query} - Complete DIY Tutorial',
                'thumbnail': 'https://via.placeholder.com/480x360',
                'channel': 'DIY Pro'
            },
            {
                'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                'title': f'{query} - Beginner Friendly Guide',
                'thumbnail': 'https://via.placeholder.com/480x360',
                'channel': 'Home Improvement Expert'
            }
        ]
    
    def _calculate_compatibility(
        self,
        video_data: dict,
        room_analysis: dict,
        spatial_data: dict
    ) -> Dict[str, Any]:
        """Calculate tutorial compatibility score (0-100)."""
        score = 0
        reasons = []
        
        # 1. Room size match (0-30 points)
        video_room_size = video_data.get('room_dimensions', {})
        actual_dimensions = spatial_data.get('dimensions', {})
        
        if video_room_size and actual_dimensions:
            video_area = video_room_size.get('floor_area_m2', 15)
            actual_area = actual_dimensions.get('floor_area_m2', 15)
            size_diff = abs(video_area - actual_area)
            
            if size_diff < 5:
                score += 30
                reasons.append("✅ Room size matches tutorial (within 5m²)")
            elif size_diff < 10:
                score += 20
                reasons.append("✓ Similar room size (within 10m²)")
            else:
                score += 5
                reasons.append("⚠️ Different room size - may need adjustments")
        else:
            score += 15  # Neutral if no size data
        
        # 2. Material compatibility (0-25 points)
        video_materials = [m.get('name', '').lower() for m in video_data.get('materials', [])]
        current_materials = [m.get('material', '').lower() for m in room_analysis.get('materials', [])]
        
        if video_materials and current_materials:
            overlap = len(set(video_materials) & set(current_materials))
            total = len(set(video_materials) | set(current_materials))
            overlap_ratio = overlap / total if total > 0 else 0
            
            if overlap_ratio > 0.5:
                score += 25
                reasons.append("✅ Tutorial uses similar materials")
            elif overlap_ratio > 0.3:
                score += 15
                reasons.append("✓ Some material overlap")
            else:
                score += 5
                reasons.append("ℹ️ Different materials - new techniques needed")
        else:
            score += 12
        
        # 3. Skill level match (0-20 points)
        video_difficulty = video_data.get('difficulty', 'intermediate')
        detected_hazards = len(room_analysis.get('hazards', []))
        
        if detected_hazards > 3 and video_difficulty == 'beginner':
            score += 20
            reasons.append("✅ Beginner-friendly (recommended for your situation)")
        elif detected_hazards <= 1 and video_difficulty in ['intermediate', 'advanced']:
            score += 20
            reasons.append("✅ Advanced tutorial (your room is in good condition)")
        else:
            score += 10
            reasons.append("✓ Appropriate skill level")
        
        # 4. Budget alignment (0-15 points)
        video_cost_str = video_data.get('cost_estimate', '')
        cost_match = re.search(r'\$?([\d,]+)', video_cost_str.replace(',', ''))
        
        if cost_match:
            video_cost = float(cost_match.group(1))
            room_value = room_analysis.get('overall_room_value_estimate', 5000)
            
            cost_ratio = video_cost / room_value if room_value > 0 else 0
            
            if 0.1 < cost_ratio < 0.3:
                score += 15
                reasons.append("✅ Budget-appropriate renovation scope")
            elif cost_ratio > 0.5:
                score += 5
                reasons.append("⚠️ High-cost renovation relative to room value")
            else:
                score += 10
        else:
            score += 10
        
        # 5. Hazard handling (0-10 points)
        video_safety = video_data.get('safety_warnings', [])
        detected_hazard_types = [h.get('type', '').lower() for h in room_analysis.get('hazards', [])]
        
        for hazard_type in detected_hazard_types:
            if any(hazard_type in warning.lower() for warning in video_safety):
                score += 10
                reasons.append(f"✅ Tutorial addresses {hazard_type}")
                break
        
        return {
            'score': min(score, 100),
            'reasons': reasons,
            'max_score': 100
        }
    
    def _generate_adjustments(
        self,
        video_data: dict,
        room_analysis: dict,
        spatial_data: dict
    ) -> Dict[str, Any]:
        """Generate personalized adjustments for user's room."""
        adjustments = {
            'materials': [],
            'tools': [],
            'timeline': {},
            'cost': {},
            'special_notes': []
        }
        
        # Adjust material quantities
        video_materials = video_data.get('materials', [])
        actual_dimensions = spatial_data.get('dimensions', {})
        video_dimensions = video_data.get('room_dimensions', {})
        
        if actual_dimensions and video_dimensions:
            actual_area = actual_dimensions.get('floor_area_m2', 15)
            video_area = video_dimensions.get('floor_area_m2', 15)
            scale_factor = actual_area / video_area if video_area > 0 else 1.0
            
            for material in video_materials:
                # Try to extract quantity
                qty_str = material.get('quantity', '0')
                qty_match = re.search(r'([\d.]+)', str(qty_str))
                
                if qty_match:
                    video_qty = float(qty_match.group(1))
                    adjusted_qty = video_qty * scale_factor * 1.1  # +10% waste
                    
                    adjustments['materials'].append({
                        'name': material.get('name'),
                        'video_quantity': qty_str,
                        'your_quantity': f"{adjusted_qty:.1f} {material.get('unit', 'units')}",
                        'reason': f"Scaled for your {actual_area:.1f}m² room"
                    })
        
        # Check for condition-based adjustments
        condition = room_analysis.get('condition_assessment', {}).get('overall_condition')
        
        if condition == 'poor':
            adjustments['timeline']['extra_days'] = 3
            adjustments['timeline']['reason'] = "Extra prep work needed due to poor condition"
            adjustments['special_notes'].append(
                "⚠️ Your room needs significant prep work before starting tutorial steps"
            )
        elif condition == 'fair':
            adjustments['timeline']['extra_days'] = 1
            adjustments['timeline']['reason'] = "Some prep work needed"
        
        # Check for hazards
        hazards = room_analysis.get('hazards', [])
        critical_hazards = [h for h in hazards if h.get('severity') == 'CRITICAL']
        
        if critical_hazards:
            adjustments['special_notes'].append(
                f"🚨 CRITICAL: Address {len(critical_hazards)} hazard(s) before starting"
            )
            adjustments['cost']['professional_inspection'] = 200
        
        # Tool additions based on detected materials
        detected_materials = room_analysis.get('materials', [])
        video_tools = [t.get('name', '').lower() for t in video_data.get('tools', [])]
        
        for material in detected_materials:
            mat_type = material.get('material', '').lower()
            
            if 'tile' in mat_type and 'tile saw' not in ' '.join(video_tools):
                adjustments['tools'].append({
                    'tool': 'Tile saw or removal tool',
                    'reason': 'Your room has tile - may need removal'
                })
        
        return adjustments


# Singleton instance
_matcher = None

def get_intelligent_matcher() -> IntelligentTutorialMatcher:
    """Get or create the singleton tutorial matcher."""
    global _matcher
    if _matcher is None:
        _matcher = IntelligentTutorialMatcher()
    return _matcher
