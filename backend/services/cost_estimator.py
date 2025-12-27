"""
Cost Estimator Service - Multi-Step Workflow
Similar to buyer_report_service with focused steps for better accuracy

Steps:
1. Spatial Analysis - Measure room from images using reference objects
2. Material Identification - List all materials needed with quantities
3. Cost Calculation - Apply regional pricing, waste factors, tiered pricing
4. Labor Estimation - DIY vs professional with hours/rates
5. Hazard Detection - Safety concerns and compliance
6. Final Report Assembly - Combine everything into structured report
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from PIL import Image
import io
import json

from adk_config import get_gemini_client
from config import settings
from utils.json_parser import extract_json_from_response
from google.genai import types

logger = logging.getLogger(__name__)


class CostEstimatorService:
    """Multi-step cost estimator using focused Gemini prompts per stage"""
    
    def __init__(self):
        self.gemini_client = get_gemini_client()
        logger.info("💰 Cost Estimator Service initialized (multi-step workflow)")
    
    async def estimate_project_cost(
        self,
        project_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        user_location: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate comprehensive cost estimate using multi-step workflow.
        
        Args:
            project_description: User's description of the project
            image_bytes_list: Optional list of room/project images
            user_location: City, State/Province for regional pricing
            
        Returns:
            Complete cost estimate with all sections
        """
        logger.info(f"💰 Starting multi-step cost estimation")
        logger.info(f"   Project: {project_description[:100]}")
        logger.info(f"   Location: {user_location or 'Default (US National)'}")
        logger.info(f"   Images: {len(image_bytes_list) if image_bytes_list else 0}")
        
        try:
            # Load images
            images = []
            if image_bytes_list:
                for idx, img_bytes in enumerate(image_bytes_list):
                    img = Image.open(io.BytesIO(img_bytes))
                    images.append(img)
                    logger.info(f"   ✓ Image {idx + 1} loaded: {img.size}")
            
            # Step 1: Spatial Analysis (if images provided)
            spatial_analysis = await self._analyze_spatial_dimensions(
                project_description=project_description,
                images=images
            )
            
            # Step 2: Material Identification
            materials = await self._identify_materials(
                project_description=project_description,
                spatial_analysis=spatial_analysis,
                images=images
            )
            
            # Step 3: Cost Calculation with Regional Pricing
            cost_breakdown = await self._calculate_costs(
                materials=materials,
                user_location=user_location,
                spatial_analysis=spatial_analysis
            )
            
            # Step 4: Labor Estimation
            labor_estimate = await self._estimate_labor(
                project_description=project_description,
                materials=materials,
                spatial_analysis=spatial_analysis,
                user_location=user_location
            )
            
            # Step 5: Hazard Detection & Compliance
            hazards_compliance = await self._detect_hazards_and_compliance(
                project_description=project_description,
                images=images,
                materials=materials
            )
            
            # Step 6: Final Report Assembly
            final_report = self._assemble_final_report(
                project_description=project_description,
                spatial_analysis=spatial_analysis,
                materials=materials,
                cost_breakdown=cost_breakdown,
                labor_estimate=labor_estimate,
                hazards_compliance=hazards_compliance,
                user_location=user_location
            )
            
            logger.info("✅ Multi-step cost estimation completed successfully")
            return final_report
            
        except Exception as e:
            logger.error(f"❌ Cost estimation failed: {e}", exc_info=True)
            return self._fallback_estimate(project_description)
    
    async def _analyze_spatial_dimensions(
        self,
        project_description: str,
        images: List[Image.Image]
    ) -> Dict[str, Any]:
        """
        STEP 1: Analyze spatial dimensions from images using reference objects.
        """
        logger.info("📐 Step 1: Spatial Analysis")
        
        if not images:
            logger.info("   No images provided, skipping spatial analysis")
            return {
                "has_measurements": False,
                "reference_anchor": None,
                "scale_factor": None,
                "dimensions": {
                    "length": "Unknown",
                    "width": "Unknown",
                    "height": "Unknown",
                    "total_area": "Unknown"
                },
                "confidence": "LOW",
                "notes": "No images provided for measurement"
            }
        
        prompt = """Analyze this image for spatial measurements.

**YOUR TASK**: Identify reference objects and calculate room dimensions.

**Reference Objects** (use these to calculate scale):
- Doors: Interior 80"H, Exterior 84"H, Width 32-36"
- Windows: Typical 60"H x 36"W
- Kitchen counters: 36"H, Base cabinets 24"D
- Bathroom: Toilet 30"H, Tub 60"L
- Tiles: 12"x12" or 24"x24" floor, 4"x4" wall
- Brick: 8"L x 2.75"H

**Steps**:
1. Identify the best reference object visible in image
2. Measure it in pixels
3. Calculate scale factor (pixels per inch)
4. Measure room dimensions using this scale
5. Calculate total area

**Output JSON**:
{
  "has_measurements": true,
  "reference_anchor": "string (e.g., 'exterior door 84 inches')",
  "anchor_pixel_measurement": "number (pixels)",
  "scale_factor": "number (pixels per inch)",
  "dimensions": {
    "length": "string (e.g., '12 ft 6 in')",
    "width": "string",
    "height": "string or 'standard 8 ft'",
    "total_area": "string (e.g., '150 sq ft')"
  },
  "confidence": "HIGH|MEDIUM|LOW",
  "notes": "string (any assumptions or limitations)"
}

Return ONLY valid JSON."""

        try:
            content = [prompt] + images
            
            response = await self.gemini_client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=content,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=2048
                )
            )
            
            result = extract_json_from_response(response.text)
            logger.info(f"   ✓ Spatial analysis complete: {result.get('dimensions', {}).get('total_area', 'N/A')}")
            return result
            
        except Exception as e:
            logger.error(f"   ✗ Spatial analysis failed: {e}")
            return {
                "has_measurements": False,
                "reference_anchor": None,
                "scale_factor": None,
                "dimensions": {"length": "Unknown", "width": "Unknown", "height": "Unknown", "total_area": "Unknown"},
                "confidence": "LOW",
                "notes": f"Analysis failed: {str(e)}"
            }
    
    async def _identify_materials(
        self,
        project_description: str,
        spatial_analysis: Dict[str, Any],
        images: List[Image.Image]
    ) -> List[Dict[str, Any]]:
        """
        STEP 2: Identify all materials needed with quantities.
        """
        logger.info("🔨 Step 2: Material Identification")
        
        area_info = ""
        if spatial_analysis.get("has_measurements"):
            dims = spatial_analysis.get("dimensions", {})
            area_info = f"\n**Room Dimensions**: {dims.get('length', 'N/A')} x {dims.get('width', 'N/A')}, Total: {dims.get('total_area', 'N/A')}"
        
        prompt = f"""Identify ALL materials needed for this project.

**Project**: {project_description}
{area_info}

**Waste Factors** (apply these):
- Tile/Drywall: 15%
- Lumber: 12%
- Flooring: 12%
- Paint: 10%
- Concrete: 10%

**Your Task**:
1. List every material needed
2. Calculate quantities based on room dimensions
3. Apply waste factors
4. Include fasteners, adhesives, finishes

**Output JSON**:
{{
  "materials": [
    {{
      "name": "string (specific material)",
      "category": "primary|secondary|fasteners|finishing",
      "quantity": number,
      "unit": "sq ft|linear ft|pieces|gallons|cubic yards",
      "waste_factor_applied": number,
      "notes": "string (grade, specification)"
    }}
  ],
  "total_material_count": number
}}

Return ONLY valid JSON with comprehensive material list."""

        try:
            content = [prompt]
            if images:
                content.extend(images)
            
            response = await self.gemini_client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=content,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=4096
                )
            )
            
            result = extract_json_from_response(response.text)
            materials = result.get("materials", [])
            logger.info(f"   ✓ Identified {len(materials)} materials")
            return materials
            
        except Exception as e:
            logger.error(f"   ✗ Material identification failed: {e}")
            return []
    
    async def _calculate_costs(
        self,
        materials: List[Dict[str, Any]],
        user_location: Optional[str],
        spatial_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        STEP 3: Calculate costs with regional pricing and tiered options.
        """
        logger.info("💵 Step 3: Cost Calculation")
        
        regional_multiplier = self._get_regional_multiplier(user_location)
        logger.info(f"   Regional multiplier: {regional_multiplier}x for {user_location or 'default'}")
        
        materials_json = json.dumps(materials, indent=2)
        
        prompt = f"""Calculate costs for these materials with regional pricing.

**Materials List**:
{materials_json}

**Location**: {user_location or 'US National Average'}
**Regional Multiplier**: {regional_multiplier}x

**Your Task**:
1. For EACH material, provide unit costs in 3 tiers:
   - Budget: Entry-level brands (Home Depot/Lowe's basic)
   - Standard: Mid-range quality
   - Premium: High-end finishes

2. Apply regional multiplier to ALL prices
3. Calculate total cost per tier
4. Include retailer suggestions

**Output JSON**:
{{
  "material_costs": [
    {{
      "name": "string",
      "quantity": number,
      "unit": "string",
      "unit_cost_budget": number,
      "unit_cost_standard": number,
      "unit_cost_premium": number,
      "total_cost_budget": number,
      "total_cost_standard": number,
      "total_cost_premium": number,
      "retailer_suggestions": ["Home Depot", "Lowe's", "Amazon"]
    }}
  ],
  "total_costs": {{
    "budget_tier": {{"low": number, "high": number}},
    "standard_tier": {{"low": number, "high": number}},
    "premium_tier": {{"low": number, "high": number}},
    "currency": "USD"
  }},
  "regional_adjustment_applied": "{regional_multiplier}x"
}}

Return ONLY valid JSON with precise calculations."""

        try:
            response = await self.gemini_client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=4096
                )
            )
            
            result = extract_json_from_response(response.text)
            total = result.get("total_costs", {}).get("standard_tier", {})
            logger.info(f"   ✓ Cost calculation complete: ${total.get('low', 0):.0f}-${total.get('high', 0):.0f}")
            return result
            
        except Exception as e:
            logger.error(f"   ✗ Cost calculation failed: {e}")
            return {
                "material_costs": [],
                "total_costs": {
                    "budget_tier": {"low": 0, "high": 0},
                    "standard_tier": {"low": 0, "high": 0},
                    "premium_tier": {"low": 0, "high": 0},
                    "currency": "USD"
                }
            }
    
    async def _estimate_labor(
        self,
        project_description: str,
        materials: List[Dict[str, Any]],
        spatial_analysis: Dict[str, Any],
        user_location: Optional[str]
    ) -> Dict[str, Any]:
        """
        STEP 4: Estimate labor costs for DIY vs Professional.
        """
        logger.info("👷 Step 4: Labor Estimation")
        
        area = spatial_analysis.get("dimensions", {}).get("total_area", "Unknown")
        material_count = len(materials)
        
        regional_multiplier = self._get_regional_multiplier(user_location)
        
        prompt = f"""Estimate labor requirements for this project.

**Project**: {project_description}
**Area**: {area}
**Materials**: {material_count} items
**Location**: {user_location or 'US National Average'}
**Regional Labor Multiplier**: {regional_multiplier}x

**Your Task**:
1. **DIY Option**: 
   - Estimated hours
   - Skill level needed (BEGINNER/INTERMEDIATE/ADVANCED/EXPERT)
   - Difficulty rating (EASY/MODERATE/HARD/VERY_HARD)
   
2. **Professional Option**:
   - Hourly rate (apply regional multiplier)
   - Estimated hours
   - Total cost range
   - Contractor type needed

3. **Comparison**: Calculate DIY savings

**Output JSON**:
{{
  "diy_option": {{
    "estimated_hours": number,
    "skill_level_required": "BEGINNER|INTERMEDIATE|ADVANCED|EXPERT",
    "difficulty_rating": "EASY|MODERATE|HARD|VERY_HARD",
    "time_commitment": "string (e.g., '2 weekends')"
  }},
  "professional_option": {{
    "estimated_cost_low": number,
    "estimated_cost_high": number,
    "typical_hourly_rate": number,
    "estimated_hours": number,
    "contractor_type": "string"
  }},
  "cost_comparison": {{
    "diy_savings": number,
    "diy_savings_percentage": number,
    "recommendation": "string"
  }}
}}

Return ONLY valid JSON."""

        try:
            response = await self.gemini_client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=2048
                )
            )
            
            result = extract_json_from_response(response.text)
            pro_cost = result.get("professional_option", {})
            logger.info(f"   ✓ Labor estimate: ${pro_cost.get('estimated_cost_low', 0):.0f}-${pro_cost.get('estimated_cost_high', 0):.0f}")
            return result
            
        except Exception as e:
            logger.error(f"   ✗ Labor estimation failed: {e}")
            return {
                "diy_option": {"estimated_hours": 0, "skill_level_required": "EXPERT", "difficulty_rating": "VERY_HARD"},
                "professional_option": {"estimated_cost_low": 0, "estimated_cost_high": 0, "typical_hourly_rate": 0, "estimated_hours": 0},
                "cost_comparison": {"diy_savings": 0, "diy_savings_percentage": 0, "recommendation": "Get professional quotes"}
            }
    
    async def _detect_hazards_and_compliance(
        self,
        project_description: str,
        images: List[Image.Image],
        materials: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        STEP 5: Detect safety hazards and compliance requirements.
        """
        logger.info("⚠️ Step 5: Hazard Detection & Compliance")
        
        prompt = f"""Identify safety hazards and compliance requirements.

**Project**: {project_description}

**Check for these hazards** (if images provided):
- Mold or water damage
- Asbestos (pre-1980 buildings)
- Lead paint (pre-1978)
- Exposed electrical wiring
- Structural issues
- Poor ventilation
- Soil/foundation issues

**Compliance**:
- Required permits (structural, electrical, plumbing, HVAC)
- Building code considerations
- Safety equipment needed

**Output JSON**:
{{
  "hazards_detected": [
    {{
      "hazard": "string",
      "severity": "CRITICAL|HIGH|MODERATE|LOW",
      "description": "string",
      "remediation_required": boolean,
      "estimated_remediation_cost": number
    }}
  ],
  "permits_required": ["string"],
  "building_codes": ["string"],
  "safety_equipment": ["string"],
  "professional_inspection_recommended": boolean,
  "notes": "string"
}}

Return ONLY valid JSON."""

        try:
            content = [prompt]
            if images:
                content.extend(images)
            
            response = await self.gemini_client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=content,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=2048
                )
            )
            
            result = extract_json_from_response(response.text)
            hazards = result.get("hazards_detected", [])
            logger.info(f"   ✓ Hazard detection complete: {len(hazards)} hazards found")
            return result
            
        except Exception as e:
            logger.error(f"   ✗ Hazard detection failed: {e}")
            return {
                "hazards_detected": [],
                "permits_required": [],
                "building_codes": [],
                "safety_equipment": [],
                "professional_inspection_recommended": False
            }
    
    def _assemble_final_report(
        self,
        project_description: str,
        spatial_analysis: Dict[str, Any],
        materials: List[Dict[str, Any]],
        cost_breakdown: Dict[str, Any],
        labor_estimate: Dict[str, Any],
        hazards_compliance: Dict[str, Any],
        user_location: Optional[str]
    ) -> Dict[str, Any]:
        """
        STEP 6: Assemble all components into final structured report.
        """
        logger.info("📋 Step 6: Final Report Assembly")
        
        # Determine complexity level
        complexity = "L2_ADVANCED_DIY"
        if labor_estimate.get("diy_option", {}).get("skill_level_required") in ["EXPERT"]:
            complexity = "L4_FULL_CONTRACTOR"
        elif labor_estimate.get("diy_option", {}).get("skill_level_required") in ["ADVANCED"]:
            complexity = "L3_LICENSED_TRADE"
        elif hazards_compliance.get("permits_required"):
            complexity = "L3_LICENSED_TRADE"
        
        # Calculate total project costs
        material_costs = cost_breakdown.get("total_costs", {})
        diy_labor = 0  # DIY only pays for tools/equipment
        pro_labor_low = labor_estimate.get("professional_option", {}).get("estimated_cost_low", 0)
        pro_labor_high = labor_estimate.get("professional_option", {}).get("estimated_cost_high", 0)
        
        final_report = {
            "project_summary": {
                "project_type": project_description[:80],
                "complexity_level": complexity,
                "confidence_level": spatial_analysis.get("confidence", "MEDIUM"),
                "location": user_location or "US National Average"
            },
            "spatial_analysis": spatial_analysis,
            "material_costs": {
                "primary_materials": cost_breakdown.get("material_costs", []),
                "total_material_cost": material_costs
            },
            "labor_costs": labor_estimate,
            "total_project_cost": {
                "budget_diy": {
                    "low": material_costs.get("budget_tier", {}).get("low", 0),
                    "high": material_costs.get("budget_tier", {}).get("high", 0)
                },
                "budget_pro": {
                    "low": material_costs.get("budget_tier", {}).get("low", 0) + pro_labor_low,
                    "high": material_costs.get("budget_tier", {}).get("high", 0) + pro_labor_high
                },
                "standard_diy": {
                    "low": material_costs.get("standard_tier", {}).get("low", 0),
                    "high": material_costs.get("standard_tier", {}).get("high", 0)
                },
                "standard_pro": {
                    "low": material_costs.get("standard_tier", {}).get("low", 0) + pro_labor_low,
                    "high": material_costs.get("standard_tier", {}).get("high", 0) + pro_labor_high
                },
                "premium_pro": {
                    "low": material_costs.get("premium_tier", {}).get("low", 0) + pro_labor_low,
                    "high": material_costs.get("premium_tier", {}).get("high", 0) + pro_labor_high
                }
            },
            "hazards_and_compliance": hazards_compliance,
            "timeline_estimate": {
                "diy_timeline": labor_estimate.get("diy_option", {}).get("time_commitment", "Unknown"),
                "professional_timeline": "Contact contractor for estimate",
                "phases": ["Planning", "Material Procurement", "Execution", "Inspection"]
            },
            "product_search_queries": self._generate_search_queries(materials, user_location)
        }
        
        logger.info("✅ Final report assembled successfully")
        return final_report
    
    def _get_regional_multiplier(self, location: Optional[str]) -> float:
        """Get regional pricing multiplier based on location"""
        if not location:
            return 1.0
        
        location_lower = location.lower()
        
        # Vancouver area
        if "vancouver" in location_lower:
            return 1.18
        if "bc" in location_lower or "british columbia" in location_lower:
            return 1.15
        
        # California
        if "california" in location_lower or "ca" in location_lower:
            return 1.10
        
        # Pacific Northwest
        if any(state in location_lower for state in ["washington", "oregon", "wa", "or"]):
            return 1.08
        
        # Northeast
        if any(state in location_lower for state in ["new york", "massachusetts", "connecticut", "ny", "ma", "ct"]):
            return 1.08
        
        return 1.0
    
    def _generate_search_queries(self, materials: List[Dict[str, Any]], location: Optional[str]) -> List[Dict[str, Any]]:
        """Generate product search queries for top materials"""
        queries = []
        for mat in materials[:5]:  # Top 5 materials
            queries.append({
                "query": f"{mat['name']} {location or 'near me'}",
                "estimated_price": f"${mat.get('unit_cost_standard', 0):.2f} per {mat['unit']}",
                "retailer_suggestions": ["Home Depot", "Lowe's", "Amazon", "Local Suppliers"]
            })
        return queries
    
    def _fallback_estimate(self, project_description: str) -> Dict[str, Any]:
        """Fallback estimate when process fails"""
        return {
            "project_summary": {
                "project_type": project_description[:80],
                "complexity_level": "L3_LICENSED_TRADE",
                "confidence_level": "LOW",
                "location": "Unknown"
            },
            "spatial_analysis": {
                "has_measurements": False,
                "dimensions": {"length": "Unknown", "width": "Unknown", "total_area": "Unknown"},
                "confidence": "LOW"
            },
            "material_costs": {
                "primary_materials": [],
                "total_material_cost": {
                    "budget_tier": {"low": 0, "high": 0},
                    "standard_tier": {"low": 0, "high": 0},
                    "premium_tier": {"low": 0, "high": 0}
                }
            },
            "labor_costs": {
                "diy_option": {"estimated_hours": 0, "skill_level_required": "EXPERT"},
                "professional_option": {"estimated_cost_low": 0, "estimated_cost_high": 0}
            },
            "total_project_cost": {
                "budget_diy": {"low": 0, "high": 0},
                "standard_pro": {"low": 0, "high": 0}
            },
            "hazards_and_compliance": {
                "hazards_detected": [],
                "permits_required": [],
                "notes": "Unable to generate estimate - please provide more details"
            }
        }


# Singleton instance
cost_estimator = CostEstimatorService()
