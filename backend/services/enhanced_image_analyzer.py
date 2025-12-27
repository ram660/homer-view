"""
Enhanced Image Analysis Service
Comprehensive multi-phase image analysis for DIY projects
"""

import logging
import google.generativeai as genai
from PIL import Image
from io import BytesIO
from typing import List, Dict, Any, Optional, Tuple
import json
import time

from models.enhanced_analysis import (
    EnhancedImageAnalysis,
    SceneClassification,
    DamageAssessment,
    DamageItem,
    MaterialAnalysis,
    SafetyHazards,
    StructuralAnalysis,
    CostPreEstimation,
    SkillLevelAssessment
)
from config import settings
from utils.json_parser import extract_json_from_response

logger = logging.getLogger(__name__)


class EnhancedImageAnalyzer:
    """Performs comprehensive multi-phase image analysis"""
    
    def __init__(self):
        """Initialize analyzer with Gemini model"""
        self.model = genai.GenerativeModel("gemini-2.5-flash-image")
        logger.info("Enhanced Image Analyzer initialized")
    
    async def analyze_comprehensive(
        self,
        images: List[bytes],
        project_type: str,
        transformation_prompt: str
    ) -> EnhancedImageAnalysis:
        """
        Perform comprehensive analysis on uploaded images.
        
        Args:
            images: List of image bytes
            project_type: Type of project (kitchen, bathroom, etc.)
            transformation_prompt: User's transformation description
            
        Returns:
            EnhancedImageAnalysis with all analysis phases
        """
        start_time = time.time()
        logger.info(f"Starting comprehensive analysis of {len(images)} images")
        
        # Convert images to PIL format
        pil_images = [Image.open(BytesIO(img_bytes)) for img_bytes in images]
        
        # Phase 1: Core Analysis (Scene + Damage + Materials)
        logger.info("Phase 1: Analyzing scene, damage, and materials...")
        core_analysis = await self._analyze_core(
            pil_images, project_type, transformation_prompt
        )
        
        # Phase 2: Safety & Structural (requires core data)
        logger.info("Phase 2: Analyzing safety and structural...")
        safety_structural = await self._analyze_safety_structural(
            pil_images, core_analysis, transformation_prompt
        )
        
        # Phase 3: Cost & Skill (can run in parallel conceptually, but sequential for now)
        logger.info("Phase 3: Estimating cost and skill requirements...")
        cost_skill = await self._analyze_cost_skill(
            pil_images, core_analysis, transformation_prompt
        )
        
        # Aggregate results
        total_time = time.time() - start_time
        
        # Calculate overall confidence
        confidences = []
        if core_analysis.get('scene'):
            confidences.append(core_analysis['scene'].get('confidence', 0.5))
        if core_analysis.get('damage'):
            confidences.append(core_analysis['damage'].get('confidence', 0.5))
        if core_analysis.get('materials'):
            confidences.append(core_analysis['materials'].get('confidence', 0.5))
        if safety_structural.get('safety'):
            confidences.append(safety_structural['safety'].get('confidence', 0.5))
        
        overall_confidence = sum(confidences) / len(confidences) if confidences else 0.5
        
        # Build final analysis
        analysis = EnhancedImageAnalysis(
            image_id=f"IMG_{int(time.time())}",
            scene=SceneClassification(**core_analysis['scene']) if core_analysis.get('scene') else None,
            damage=DamageAssessment(**core_analysis['damage']) if core_analysis.get('damage') else None,
            materials=MaterialAnalysis(**core_analysis['materials']) if core_analysis.get('materials') else None,
            safety=SafetyHazards(**safety_structural['safety']) if safety_structural.get('safety') else None,
            structural=StructuralAnalysis(**safety_structural['structural']) if safety_structural.get('structural') else None,
            cost=CostPreEstimation(**cost_skill['cost']) if cost_skill.get('cost') else None,
            skill=SkillLevelAssessment(**cost_skill['skill']) if cost_skill.get('skill') else None,
            total_analysis_time_seconds=total_time,
            overall_confidence_score=overall_confidence
        )
        
        logger.info(f"Comprehensive analysis completed in {total_time:.2f}s (confidence: {overall_confidence:.0%})")
        return analysis
    
    async def _analyze_core(
        self,
        pil_images: List[Image.Image],
        project_type: str,
        transformation_prompt: str
    ) -> Dict[str, Any]:
        """Phase 1: Core analysis - Scene, Damage, Materials"""
        
        prompt = f"""You are a professional home inspector analyzing images for a {project_type} renovation project.

PROJECT CONTEXT:
- Project Type: {project_type}
- User Goal: {transformation_prompt}
- Number of Images: {len(pil_images)}

Perform comprehensive analysis covering:

1. **SCENE CLASSIFICATION**:
   - Identify primary room type and specific sub-type
   - Estimate construction era based on materials/style
   - Assess current condition (rate 0-10)
   - Evaluate photo quality for accurate analysis

2. **DAMAGE ASSESSMENT**:
   - Identify ALL visible damage (holes, cracks, water damage, peeling, etc.)
   - For each damage:
     * Assign unique damage_id (DMG001, DMG002, etc.)
     * Classify type and severity (1-10 scale)
     * Estimate location and dimensions
     * Determine likely cause and urgency
     * Flag safety concerns
   - Note signs of moisture or structural issues

3. **MATERIAL ANALYSIS**:
   - Identify materials for walls, flooring, ceiling, trim
   - Determine material types, finishes, colors
   - Estimate age and condition
   - Assess hazardous material risk (asbestos, lead paint, mold)
   - Evaluate repair vs replacement viability

**CRITICAL INSTRUCTIONS**:
- Use visible reference objects for measurements (hardwood planks typically 3.25", tiles 12", outlets 4.25" tall)
- Provide confidence scores (0-1) for all assessments
- Flag any uncertainties in notes
- Be specific: "oak engineered hardwood" not just "wood"
- Include detailed reasoning for damage severity and hazard detection

Return response in STRICT JSON format:

{{
  "scene": {{
    "primary_room_type": "string",
    "sub_type": "string or null",
    "era_indicators": "string or null",
    "style": "string or null",
    "current_condition": "string",
    "condition_score": 6.5,
    "occupancy_status": "occupied|vacant|under_renovation",
    "lighting_quality": "string",
    "image_quality_score": 0.75,
    "photographer_skill_level": "professional|amateur|casual",
    "confidence": 0.85
  }},
  "damage": {{
    "damages": [
      {{
        "damage_id": "DMG001",
        "type": "drywall_hole|water_damage|crack|peeling_paint|mold|other",
        "severity": 6.0,
        "location": {{
          "wall": "north_wall or null",
          "height_from_floor_cm": 30.0 or null,
          "width_from_left_cm": 150.0 or null,
          "estimated_area_sqcm": 625.0 or null
        }},
        "likely_cause": "impact|moisture|settling|age|other",
        "urgency": "immediate|within_week|within_month|cosmetic",
        "repair_complexity": "simple|moderate|complex|professional_required",
        "estimated_repair_time_hours": 4.5,
        "active_deterioration": true,
        "safety_concern": false,
        "description": "Detailed damage description",
        "confidence": 0.80
      }}
    ],
    "total_damaged_area_sqm": 0.0625,
    "overall_severity_score": 6.5,
    "requires_immediate_attention": false,
    "moisture_indicators": ["discoloration", "bubbling"],
    "structural_concerns": false,
    "confidence": 0.75
  }},
  "materials": {{
    "walls": {{
      "primary_material": "gypsum_drywall",
      "thickness_estimate_mm": 12.7,
      "condition": "damaged_localized",
      "finish": "latex_paint_eggshell",
      "color_hex": "#F5F5DC",
      "texture": "smooth",
      "age_estimate_years": 15,
      "replacement_needed": false,
      "patch_repair_feasible": true,
      "confidence": 0.80
    }},
    "flooring": {{
      "primary_material": "engineered_oak_hardwood",
      "thickness_estimate_mm": 12.0,
      "condition": "good",
      "finish": "polyurethane_satin",
      "color_hex": "#8B4513",
      "texture": "smooth_wood_grain",
      "age_estimate_years": 8,
      "replacement_needed": false,
      "patch_repair_feasible": true,
      "confidence": 0.85
    }},
    "ceiling": null,
    "trim": null,
    "hazardous_materials_risk": {{
      "asbestos": "low|medium|high|none_visible",
      "lead_paint": "low|medium|high|none_visible",
      "mold": "low|medium|high|none_visible",
      "notes": "Assessment reasoning"
    }},
    "confidence": 0.80
  }}
}}

IMPORTANT: Return ONLY the JSON, no markdown code blocks or extra text."""

        try:
            response = await self.model.generate_content_async(
                [prompt] + pil_images,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,  # Low for accuracy
                    response_mime_type="application/json"
                )
            )

            # Use shared JSON parser utility
            result = extract_json_from_response(response.text, fallback_schema={
                "scene": {},
                "damage": {"damages": []},
                "materials": {},
                "safety": {},
                "structural": {},
                "cost_pre_estimation": {},
                "skill_level": {}
            })
            logger.info(f"Core analysis completed: {len(result.get('damage', {}).get('damages', []))} damages identified")
            return result
            
        except Exception as e:
            logger.error(f"Core analysis failed: {str(e)}")
            # Return minimal fallback
            return {
                "scene": {
                    "primary_room_type": project_type,
                    "current_condition": "unknown",
                    "condition_score": 5.0,
                    "occupancy_status": "unknown",
                    "lighting_quality": "unknown",
                    "image_quality_score": 0.5,
                    "photographer_skill_level": "unknown",
                    "confidence": 0.1
                },
                "damage": {
                    "damages": [],
                    "total_damaged_area_sqm": 0.0,
                    "overall_severity_score": 0.0,
                    "requires_immediate_attention": False,
                    "moisture_indicators": [],
                    "structural_concerns": False,
                    "confidence": 0.1
                },
                "materials": {
                    "walls": None,
                    "flooring": None,
                    "ceiling": None,
                    "trim": None,
                    "hazardous_materials_risk": {
                        "asbestos": "none_visible",
                        "lead_paint": "none_visible",
                        "mold": "none_visible",
                        "notes": "Analysis failed, no assessment available"
                    },
                    "confidence": 0.1
                }
            }
    
    async def _analyze_safety_structural(
        self,
        pil_images: List[Image.Image],
        core_analysis: Dict[str, Any],
        transformation_prompt: str
    ) -> Dict[str, Any]:
        """Phase 2: Safety hazards and structural assessment"""
        
        # Extract context from core analysis
        damages = core_analysis.get('damage', {}).get('damages', [])
        materials = core_analysis.get('materials', {})
        
        prompt = f"""You are an OSHA safety inspector and structural engineer analyzing a renovation project.

CONTEXT FROM INITIAL ANALYSIS:
- Identified Damages: {len(damages)} issues
- Materials: {json.dumps(materials, indent=2)}
- Transformation Goal: {transformation_prompt}

Perform TWO focused analyses:

1. **SAFETY HAZARDS**:
   Identify:
   - Critical hazards (electrical exposure, gas leaks, structural collapse risk)
   - Warnings (mold risk, dust hazards, chemical exposure)
   - Required protective equipment
   - Necessary worksite preparations
   
   For each hazard/warning:
   - Assign unique ID (HAZ001, HAZ002, etc.)
   - Rate severity (low, moderate, high, critical)
   - Provide specific mitigation steps
   - Flag if professional intervention required

2. **STRUCTURAL ASSESSMENT**:
   Determine:
   - Is this likely a load-bearing wall? (look for perpendicular joists, headers, basement support)
   - Wall construction type and stud spacing
   - Any structural concerns for proposed work
   - Need for engineer consultation

Return in STRICT JSON format:

{{
  "safety": {{
    "critical_hazards": [
      {{
        "hazard_id": "HAZ001",
        "type": "electrical_exposure|mold|asbestos|structural|gas|other",
        "severity": "low|moderate|high|critical",
        "location": "Specific location",
        "description": "Detailed hazard description",
        "immediate_action": "Specific action required",
        "requires_professional": true,
        "estimated_risk_level": 8.0
      }}
    ],
    "warnings": [
      {{
        "type": "dust|fumes|mold_risk|sharp_edges|other",
        "severity": "low|moderate|high|critical",
        "indicators": ["sign1", "sign2"],
        "recommendation": "Specific recommendation",
        "estimated_risk_level": 5.0
      }}
    ],
    "protective_equipment_required": ["N95_mask", "safety_goggles", "gloves"],
    "worksite_preparations": ["Ventilate area", "Cover floors"],
    "overall_risk_level": "low|moderate|high|critical",
    "confidence": 0.80
  }},
  "structural": {{
    "wall_type": "partition|load_bearing|exterior|unknown",
    "load_bearing_indicators": {{
      "is_likely_load_bearing": false,
      "confidence": 0.75,
      "reasoning": ["Parallel to joists", "No header visible"]
    }},
    "studs_detected": {{
      "visible": false,
      "estimated_spacing_cm": 40.6,
      "material": "wood_2x4|metal_studs|unknown"
    }},
    "structural_concerns": [],
    "blocking_required": false,
    "engineer_consultation_recommended": false,
    "confidence": 0.70
  }}
}}

Return ONLY JSON, no markdown."""

        try:
            response = await self.model.generate_content_async(
                [prompt] + pil_images,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )
            
            result = json.loads(response.text)
            logger.info(f"Safety/structural analysis: {len(result.get('safety', {}).get('critical_hazards', []))} critical hazards")
            return result
            
        except Exception as e:
            logger.error(f"Safety/structural analysis failed: {str(e)}")
            return {
                "safety": {
                    "critical_hazards": [],
                    "warnings": [],
                    "protective_equipment_required": ["safety_goggles", "work_gloves"],
                    "worksite_preparations": [],
                    "overall_risk_level": "moderate",
                    "confidence": 0.1
                },
                "structural": {
                    "wall_type": "unknown",
                    "load_bearing_indicators": {
                        "is_likely_load_bearing": False,
                        "confidence": 0.1,
                        "reasoning": ["Analysis failed"]
                    },
                    "studs_detected": {
                        "visible": False,
                        "estimated_spacing_cm": None,
                        "material": None
                    },
                    "structural_concerns": [],
                    "blocking_required": False,
                    "engineer_consultation_recommended": False,
                    "confidence": 0.1
                }
            }
    
    async def _analyze_cost_skill(
        self,
        pil_images: List[Image.Image],
        core_analysis: Dict[str, Any],
        transformation_prompt: str
    ) -> Dict[str, Any]:
        """Phase 3: Cost estimation and skill requirement assessment"""
        
        # Extract context
        damages = core_analysis.get('damage', {}).get('damages', [])
        total_area = core_analysis.get('damage', {}).get('total_damaged_area_sqm', 0.0)
        
        prompt = f"""You are a professional contractor providing cost estimates and skill assessments for projects in British Columbia, Canada.

PROJECT DETAILS:
- Goal: {transformation_prompt}
- Identified Damage: {len(damages)} issues
- Total Damaged Area: {total_area:.2f} sqm

Provide TWO assessments:

1. **COST PRE-ESTIMATION** (CAD pricing for BC):
   - Materials cost range (min, typical, max)
   - Tools cost (scenarios: has no tools, has basic tools)
   - Total DIY estimate
   - Professional estimate (labor + materials)
   - Savings potential
   - Cost risk factors

2. **SKILL LEVEL ASSESSMENT**:
   - Required skill level (1-10 scale)
   - Breakdown by: measurement accuracy, tool proficiency, material knowledge, physical difficulty, safety awareness, troubleshooting
   - Time commitment (total hours, days to spread, active work hours)
   - DIY suitability and recommended experience
   - Difficulty factors and mistake consequences

Return in STRICT JSON format:

{{
  "cost": {{
    "materials_estimate_cad": {{
      "min": 120.0,
      "typical": 180.0,
      "max": 250.0,
      "confidence": 0.70,
      "based_on": "Damaged area estimation and material types"
    }},
    "tools_estimate_cad": {{
      "assume_no_tools": 200.0,
      "assume_basic_tools": 50.0,
      "notes": "Details on tools needed"
    }},
    "total_diy_estimate_cad": {{
      "min": 170.0,
      "typical": 230.0,
      "max": 450.0,
      "confidence": 0.65,
      "based_on": "Materials + tools"
    }},
    "professional_estimate_cad": {{
      "labor": 200.0,
      "materials": 180.0,
      "total": 380.0,
      "hourly_rate_assumption": 50.0
    }},
    "savings_potential_cad": 150.0,
    "value_assessment": "good_diy_value|moderate|poor",
    "cost_risk_factors": ["Risk factor 1", "Risk factor 2"]
  }},
  "skill": {{
    "required_skill_level": 6.0,
    "skill_breakdown": {{
      "measurement_accuracy": 4.0,
      "tool_proficiency": 5.0,
      "material_knowledge": 6.0,
      "physical_difficulty": 3.0,
      "safety_awareness": 7.0,
      "troubleshooting": 5.0
    }},
    "suitable_for_diy": true,
    "recommended_experience": "1-2 previous similar projects",
    "time_commitment": {{
      "total_hours": 8.0,
      "spread_over_days": 3,
      "active_work_hours": 5.0
    }},
    "difficulty_factors": ["Factor 1", "Factor 2"],
    "learning_curve": "easy|moderate|steep",
    "mistake_consequences": "low|medium|high",
    "professional_recommendation": "DIY suitable with guidance|Consider professional|Requires professional"
  }}
}}

Return ONLY JSON."""

        try:
            response = await self.model.generate_content_async(
                [prompt] + pil_images,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    response_mime_type="application/json"
                )
            )
            
            result = json.loads(response.text)
            logger.info(f"Cost/skill analysis: ${result.get('cost', {}).get('total_diy_estimate_cad', {}).get('typical', 0):.0f} typical cost")
            return result
            
        except Exception as e:
            logger.error(f"Cost/skill analysis failed: {str(e)}")
            return {
                "cost": {
                    "materials_estimate_cad": {
                        "min": 100.0,
                        "typical": 200.0,
                        "max": 400.0,
                        "confidence": 0.3,
                        "based_on": "Generic estimate due to analysis failure"
                    },
                    "tools_estimate_cad": {
                        "assume_no_tools": 150.0,
                        "assume_basic_tools": 50.0,
                        "notes": "Generic tool estimate"
                    },
                    "total_diy_estimate_cad": {
                        "min": 150.0,
                        "typical": 250.0,
                        "max": 550.0,
                        "confidence": 0.3,
                        "based_on": "Fallback estimate"
                    },
                    "professional_estimate_cad": {
                        "labor": 300.0,
                        "materials": 200.0,
                        "total": 500.0,
                        "hourly_rate_assumption": 50.0
                    },
                    "savings_potential_cad": 250.0,
                    "value_assessment": "moderate",
                    "cost_risk_factors": ["Analysis failed, estimates uncertain"]
                },
                "skill": {
                    "required_skill_level": 5.0,
                    "skill_breakdown": {
                        "measurement_accuracy": 5.0,
                        "tool_proficiency": 5.0,
                        "material_knowledge": 5.0,
                        "physical_difficulty": 5.0,
                        "safety_awareness": 5.0,
                        "troubleshooting": 5.0
                    },
                    "suitable_for_diy": True,
                    "recommended_experience": "Some DIY experience recommended",
                    "time_commitment": {
                        "total_hours": 8.0,
                        "spread_over_days": 2,
                        "active_work_hours": 6.0
                    },
                    "difficulty_factors": ["Analysis unavailable"],
                    "learning_curve": "moderate",
                    "mistake_consequences": "medium",
                    "professional_recommendation": "Assessment unavailable due to analysis failure"
                }
            }


# Singleton instance
enhanced_image_analyzer = EnhancedImageAnalyzer()
