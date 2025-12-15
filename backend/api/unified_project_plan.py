"""
Unified Project Plan API Endpoint
==================================

Orchestrates all 6 intelligent services to generate complete DIY project plans:
1. VideoAnalysisService - Extract tutorial data from YouTube
2. IntelligentTutorialMatcher - Match tutorials to room
3. MaterialIntelligenceEngine - Optimize material usage
4. SpatialStepOptimizer - Reorder steps by room geometry
5. RiskAwareTutorialSelector - Assess safety and skill requirements
6. IntelligentCostPredictor - Calculate personalized costs

Author: HomeView AI - Unified Intelligence System
"""

import asyncio
import logging
from typing import List, Dict, Optional, Any
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from datetime import datetime

# Import all 6 services
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.video_analysis_service import VideoAnalysisService
from services.intelligent_tutorial_matcher import IntelligentTutorialMatcher
from services.material_intelligence_engine import MaterialIntelligenceEngine
from services.spatial_step_optimizer import SpatialStepOptimizer
from services.risk_aware_tutorial_selector import RiskAwareTutorialSelector
from services.intelligent_cost_predictor import IntelligentCostPredictor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/unified", tags=["Unified Intelligence"])


# Request/Response Models
class UserPreferences(BaseModel):
    """User preferences for project planning"""
    skill_level: str = Field(default="BEGINNER", description="BEGINNER, INTERMEDIATE, or EXPERT")
    budget_cad: Optional[float] = Field(default=None, description="User's budget in CAD")
    timeline_preference: Optional[str] = Field(default=None, description="rushed, normal, or flexible")
    owned_tools: List[str] = Field(default_factory=list, description="Tools user already owns")


class UnifiedProjectPlanRequest(BaseModel):
    """Request for unified project plan"""
    room_analysis: Dict[str, Any] = Field(..., description="Comprehensive room analysis (500+ fields)")
    spatial_data: Dict[str, Any] = Field(..., description="Room dimensions and geometry")
    user_goals: str = Field(..., description="What user wants to achieve")
    youtube_video_urls: List[str] = Field(default_factory=list, description="Tutorial video URLs to analyze")
    user_preferences: UserPreferences = Field(default_factory=UserPreferences)


class UnifiedProjectPlanResponse(BaseModel):
    """Complete unified project plan"""
    # Metadata
    plan_id: str
    generated_at: str
    
    # Tutorial Analysis
    analyzed_videos: List[Dict[str, Any]]
    selected_tutorial: Dict[str, Any]
    tutorial_compatibility_score: float
    
    # Material Strategy
    material_plan: Dict[str, Any]
    
    # Optimized Steps
    optimized_timeline: Dict[str, Any]
    
    # Risk Assessment
    risk_assessment: Dict[str, Any]
    
    # Cost Prediction
    cost_prediction: Dict[str, Any]
    
    # Aggregated Insights
    project_summary: Dict[str, Any]
    warnings: List[str]
    recommendations: List[str]
    
    # Execution metadata
    processing_time_ms: int
    confidence: str


class UnifiedProjectPlanner:
    """
    Orchestrates all 6 services to generate complete project plans.
    
    Workflow:
    1. Analyze YouTube videos → VideoAnalysisService
    2. Match best tutorial → IntelligentTutorialMatcher
    3. Optimize materials → MaterialIntelligenceEngine
    4. Reorder steps → SpatialStepOptimizer
    5. Assess risks → RiskAwareTutorialSelector
    6. Predict costs → IntelligentCostPredictor
    """
    
    def __init__(self):
        # Initialize all services
        self.video_analyzer = VideoAnalysisService()
        self.tutorial_matcher = IntelligentTutorialMatcher()
        self.material_engine = MaterialIntelligenceEngine()
        self.step_optimizer = SpatialStepOptimizer()
        self.risk_selector = RiskAwareTutorialSelector()
        self.cost_predictor = IntelligentCostPredictor(region="Toronto, ON")
    
    async def generate_plan(
        self,
        room_analysis: Dict[str, Any],
        spatial_data: Dict[str, Any],
        user_goals: str,
        video_urls: List[str],
        user_preferences: UserPreferences
    ) -> Dict[str, Any]:
        """
        Generate complete unified project plan.
        
        Args:
            room_analysis: Comprehensive room analysis
            spatial_data: Room dimensions
            user_goals: User's transformation request
            video_urls: YouTube tutorial URLs
            user_preferences: User skill level, budget, tools
        
        Returns:
            Complete project plan with all insights
        """
        start_time = datetime.now()
        warnings = []
        recommendations = []
        
        try:
            # STEP 1: Analyze YouTube videos (parallel)
            logger.info(f"Analyzing {len(video_urls)} YouTube videos")
            analyzed_videos = await self._analyze_videos_parallel(video_urls)
            
            if not analyzed_videos:
                warnings.append("⚠️ No tutorials analyzed - using fallback estimates")
                analyzed_videos = [self._create_fallback_tutorial(user_goals)]
            
            # STEP 2: Match best tutorial to room
            logger.info("Matching tutorials to room")
            selected_tutorial = self.tutorial_matcher.find_best_match(
                tutorials=analyzed_videos,
                room_analysis=room_analysis,
                spatial_data=spatial_data,
                user_goals=user_goals
            )
            
            compatibility_score = selected_tutorial.get("compatibility_score", 0)
            best_tutorial_data = selected_tutorial.get("tutorial", analyzed_videos[0] if analyzed_videos else {})
            
            if compatibility_score < 50:
                warnings.append(f"⚠️ Tutorial compatibility is low ({compatibility_score}%) - results may not be optimal")
            
            # STEP 3: Generate material strategy
            logger.info("Optimizing material usage")
            material_plan = self.material_engine.generate_material_strategy(
                room_analysis=room_analysis,
                video_materials=best_tutorial_data.get("materials", []),
                user_goals=user_goals
            )
            
            # STEP 4: Optimize step sequence
            logger.info("Optimizing step sequence")
            optimized_timeline = self.step_optimizer.optimize_steps(
                tutorial_steps=best_tutorial_data.get("steps", []),
                room_analysis=room_analysis,
                spatial_data=spatial_data
            )
            
            # STEP 5: Assess risk and safety
            logger.info("Assessing project risks")
            risk_assessment = self.risk_selector.assess_tutorial_risk(
                tutorial=best_tutorial_data,
                room_hazards=room_analysis.get("hazards", []),
                user_skill_level=user_preferences.skill_level,
                user_tools=user_preferences.owned_tools
            )
            
            # Check if project is suitable for user
            if not risk_assessment.get("suitable_for_user", True):
                warnings.append(
                    f"🚨 This project may be too {risk_assessment.get('risk_level', 'risky').upper()} "
                    f"for {user_preferences.skill_level} skill level"
                )
            
            if risk_assessment.get("requires_professional", False):
                warnings.append("🚨 Professional required by building codes or safety regulations")
            
            # STEP 6: Predict personalized costs
            logger.info("Calculating personalized costs")
            cost_prediction = self.cost_predictor.predict_costs(
                tutorial_baseline=best_tutorial_data,
                room_analysis=room_analysis,
                spatial_data=spatial_data,
                material_plan=material_plan.__dict__ if hasattr(material_plan, '__dict__') else material_plan,
                risk_assessment=risk_assessment,
                user_budget=user_preferences.budget_cad
            )
            
            # STEP 7: Aggregate insights
            project_summary = self._generate_project_summary(
                tutorial=best_tutorial_data,
                material_plan=material_plan,
                timeline=optimized_timeline,
                risk=risk_assessment,
                cost=cost_prediction
            )
            
            # Combine warnings and recommendations
            warnings.extend(risk_assessment.get("warnings", []))
            warnings.extend(cost_prediction.cost_warnings)
            
            recommendations.extend(material_plan.recommendations if hasattr(material_plan, 'recommendations') else [])
            recommendations.extend(risk_assessment.get("recommendations", []))
            recommendations.extend(cost_prediction.budget_recommendations)
            
            # Calculate processing time
            end_time = datetime.now()
            processing_time = int((end_time - start_time).total_seconds() * 1000)
            
            # Determine overall confidence
            confidence = self._calculate_overall_confidence(
                tutorial_score=compatibility_score,
                cost_confidence=cost_prediction.confidence.value,
                risk_assessment=risk_assessment
            )
            
            return {
                "plan_id": f"plan_{int(datetime.now().timestamp())}",
                "generated_at": datetime.now().isoformat(),
                "analyzed_videos": [
                    {
                        "url": v.get("video_url", ""),
                        "title": v.get("title", ""),
                        "duration": v.get("duration", ""),
                        "difficulty": v.get("difficulty_level", "")
                    }
                    for v in analyzed_videos
                ],
                "selected_tutorial": {
                    "title": best_tutorial_data.get("title", ""),
                    "url": best_tutorial_data.get("video_url", ""),
                    "compatibility_score": compatibility_score,
                    "difficulty": best_tutorial_data.get("difficulty_level", ""),
                    "estimated_time": best_tutorial_data.get("estimated_time_hours", 0)
                },
                "tutorial_compatibility_score": compatibility_score,
                "material_plan": {
                    "reuse_items": material_plan.reuse_items if hasattr(material_plan, 'reuse_items') else [],
                    "remove_items": material_plan.remove_items if hasattr(material_plan, 'remove_items') else [],
                    "buy_items": material_plan.buy_items if hasattr(material_plan, 'buy_items') else [],
                    "total_savings": material_plan.total_savings if hasattr(material_plan, 'total_savings') else 0,
                    "total_new_cost": material_plan.total_new_cost if hasattr(material_plan, 'total_new_cost') else 0,
                    "sustainability_score": material_plan.sustainability_score if hasattr(material_plan, 'sustainability_score') else 0
                },
                "optimized_timeline": {
                    "total_steps": optimized_timeline.total_steps if hasattr(optimized_timeline, 'total_steps') else 0,
                    "estimated_hours": optimized_timeline.estimated_total_hours if hasattr(optimized_timeline, 'estimated_total_hours') else 0,
                    "critical_steps": optimized_timeline.critical_step_count if hasattr(optimized_timeline, 'critical_step_count') else 0,
                    "steps": [
                        {
                            "sequence": s.sequence_number if hasattr(s, 'sequence_number') else 0,
                            "description": s.description if hasattr(s, 'description') else "",
                            "priority": s.priority.value if hasattr(s, 'priority') else "",
                            "zone": s.work_zone.value if hasattr(s, 'work_zone') else "",
                            "estimated_hours": s.estimated_hours if hasattr(s, 'estimated_hours') else 0
                        }
                        for s in (optimized_timeline.optimized_steps if hasattr(optimized_timeline, 'optimized_steps') else [])
                    ]
                },
                "risk_assessment": {
                    "risk_level": risk_assessment.get("risk_level", "UNKNOWN"),
                    "risk_score": risk_assessment.get("risk_score", 0),
                    "suitable_for_user": risk_assessment.get("suitable_for_user", False),
                    "requires_professional": risk_assessment.get("requires_professional", False),
                    "safety_requirements": risk_assessment.get("safety_requirements", []),
                    "safer_alternatives": risk_assessment.get("safer_alternatives", [])
                },
                "cost_prediction": cost_prediction.to_dict(),
                "project_summary": project_summary,
                "warnings": list(set(warnings)),  # Deduplicate
                "recommendations": list(set(recommendations)),  # Deduplicate
                "processing_time_ms": processing_time,
                "confidence": confidence
            }
            
        except Exception as e:
            logger.error(f"Error generating unified plan: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to generate project plan: {str(e)}")
    
    async def _analyze_videos_parallel(self, video_urls: List[str]) -> List[Dict[str, Any]]:
        """Analyze multiple videos in parallel"""
        if not video_urls:
            return []
        
        # Limit to 5 videos max
        video_urls = video_urls[:5]
        
        # Analyze videos in parallel
        tasks = [
            self.video_analyzer.analyze_video(url)
            for url in video_urls
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out errors
        analyzed_videos = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Error analyzing video {video_urls[i]}: {result}")
            else:
                analyzed_videos.append(result)
        
        return analyzed_videos
    
    def _create_fallback_tutorial(self, user_goals: str) -> Dict[str, Any]:
        """Create fallback tutorial when no videos analyzed"""
        return {
            "title": f"General {user_goals} Guide",
            "video_url": "",
            "difficulty_level": "INTERMEDIATE",
            "estimated_time_hours": 12,
            "steps": [
                {"description": "Prepare workspace", "estimated_time": "1 hour"},
                {"description": "Complete primary work", "estimated_time": "8 hours"},
                {"description": "Finish and cleanup", "estimated_time": "3 hours"}
            ],
            "materials": [],
            "required_tools": ["basic tools"],
            "materials_cost": 2000
        }
    
    def _generate_project_summary(
        self,
        tutorial: Dict,
        material_plan: Any,
        timeline: Any,
        risk: Dict,
        cost: Any
    ) -> Dict[str, Any]:
        """Generate high-level project summary"""
        return {
            "project_name": tutorial.get("title", "Renovation Project"),
            "difficulty": tutorial.get("difficulty_level", "INTERMEDIATE"),
            "estimated_duration": f"{timeline.estimated_total_hours if hasattr(timeline, 'estimated_total_hours') else 12:.1f} hours",
            "total_cost": f"${cost.total_cost_cad:,.2f} CAD",
            "cost_confidence": cost.confidence.value,
            "risk_level": risk.get("risk_level", "MODERATE"),
            "professional_required": risk.get("requires_professional", False),
            "sustainability_score": material_plan.sustainability_score if hasattr(material_plan, 'sustainability_score') else 50,
            "material_reuse_count": len(material_plan.reuse_items) if hasattr(material_plan, 'reuse_items') else 0,
            "critical_hazards": sum(1 for h in risk.get("safety_requirements", []) if h.get("critical", False)),
            "key_stats": {
                "total_steps": timeline.total_steps if hasattr(timeline, 'total_steps') else 0,
                "materials_to_buy": len(material_plan.buy_items) if hasattr(material_plan, 'buy_items') else 0,
                "materials_to_reuse": len(material_plan.reuse_items) if hasattr(material_plan, 'reuse_items') else 0,
                "estimated_savings": f"${material_plan.total_savings + cost.diy_labor_savings:,.2f} CAD" if hasattr(material_plan, 'total_savings') else "$0",
                "permit_required": cost.permit_fees > 0
            }
        }
    
    def _calculate_overall_confidence(
        self,
        tutorial_score: float,
        cost_confidence: str,
        risk_assessment: Dict
    ) -> str:
        """Calculate overall plan confidence"""
        score = 0
        
        # Tutorial match quality
        if tutorial_score >= 75:
            score += 33
        elif tutorial_score >= 50:
            score += 20
        else:
            score += 10
        
        # Cost confidence
        if cost_confidence == "high":
            score += 33
        elif cost_confidence == "medium":
            score += 20
        else:
            score += 10
        
        # Risk assessment quality
        if risk_assessment.get("risk_score") is not None:
            score += 34
        else:
            score += 10
        
        if score >= 75:
            return "HIGH"
        elif score >= 50:
            return "MEDIUM"
        else:
            return "LOW"


# Global planner instance
planner = UnifiedProjectPlanner()


@router.post("/smart-project-plan", response_model=UnifiedProjectPlanResponse)
async def generate_smart_project_plan(request: UnifiedProjectPlanRequest):
    """
    🚀 Generate complete intelligent project plan
    
    Combines all 6 services:
    - Video analysis
    - Tutorial matching
    - Material optimization
    - Step sequencing
    - Risk assessment
    - Cost prediction
    
    Returns comprehensive plan with warnings and recommendations.
    """
    try:
        plan = await planner.generate_plan(
            room_analysis=request.room_analysis,
            spatial_data=request.spatial_data,
            user_goals=request.user_goals,
            video_urls=request.youtube_video_urls,
            user_preferences=request.user_preferences
        )
        
        return UnifiedProjectPlanResponse(**plan)
        
    except Exception as e:
        logger.error(f"Error in smart-project-plan endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for unified planner"""
    return {
        "status": "healthy",
        "services": {
            "video_analyzer": "ready",
            "tutorial_matcher": "ready",
            "material_engine": "ready",
            "step_optimizer": "ready",
            "risk_selector": "ready",
            "cost_predictor": "ready"
        },
        "timestamp": datetime.now().isoformat()
    }
