"""Cost Estimator Service (V2)

Production-ready cost estimation with research-based prompt engineering.

Key Features:
- Computer vision-based spatial measurement with reference object database
- Professional construction estimating methodologies (RSMeans/Procore standards)
- Customer segment adaptation (DIY/Homeowner/Contractor)
- Regional pricing intelligence (US/Canada markets)
- Comprehensive hazard detection and safety protocols
- Tiered cost estimates (Budget/Mid-Range/Premium)

Architecture:
- Uses centralized prompt system from prompt_configs.cost_estimator_prompts
- Gemini 2.5 Flash optimized with structured JSON output
- Deterministic, explainable results compatible with frontend/PDF generator

Research Foundation:
- Construction industry best practices (takeoff software, estimating standards)
- Google Gemini structured output documentation
- Real-world project taxonomy (150+ project types cataloged)
"""

from __future__ import annotations

import logging
from io import BytesIO
from typing import Any, Dict, List, Optional

from PIL import Image
import google.generativeai as genai

from config import settings
from utils.json_parser import extract_json_from_response
from prompt_configs.cost_estimator_prompts import get_prompt_for_estimation

logger = logging.getLogger(__name__)


def _fallback_report(project_description: str) -> Dict[str, Any]:
    return {
        "project_description": project_description,
        "project_analysis": {
            "project_type": "unknown",
            "complexity_level": "unknown",
            "estimated_square_footage": "unknown",
            "key_tasks": [],
            "skill_level_required": "unknown",
            "difficulty_factors": [],
            "project_category": "unknown",
            "scope_assessment": "Unable to generate estimate (fallback)"
        },
        "material_costs": {
            "primary_materials": [],
            "secondary_materials": [],
            "total_material_cost": {"low": 0.0, "high": 0.0, "currency": "USD"},
            "cost_breakdown_notes": "Estimates unavailable; please get local quotes."
        },
        "labor_costs": {
            "diy_option": {
                "estimated_hours": 0,
                "skill_level_required": "unknown",
                "time_commitment": "unknown",
                "difficulty_rating": "unknown",
                "learning_curve": "unknown"
            },
            "professional_option": {
                "estimated_cost_low": 0.0,
                "estimated_cost_high": 0.0,
                "typical_hourly_rate": 0.0,
                "estimated_hours": 0.0,
                "contractor_type": "unknown"
            },
            "cost_comparison": {
                "diy_savings": 0.0,
                "diy_savings_percentage": 0.0,
                "recommendation": "Get at least 2 quotes from local contractors."
            }
        },
        "tool_costs": {
            "required_tools": [],
            "total_tool_cost": {"purchase_all": 0.0, "rental_recommended": 0.0, "assuming_basic_tools": 0.0},
            "basic_tools_assumed": [],
            "specialty_tools_needed": []
        },
        "additional_costs": {
            "permits_and_fees": [],
            "disposal_and_cleanup": {"low": 0.0, "high": 0.0},
            "delivery_and_shipping": {"low": 0.0, "high": 0.0},
            "contingency": {"low": 0.0, "high": 0.0},
            "notes": "Add contingency for unknown conditions."
        },
        "total_project_cost": {
            "budget": {"low": 0.0, "high": 0.0, "currency": "USD"},
            "mid_range": {"low": 0.0, "high": 0.0, "currency": "USD"},
            "premium": {"low": 0.0, "high": 0.0, "currency": "USD"},
            "notes": "Fallback totals."
        },
        "timeline_estimate": {
            "diy": "unknown",
            "professional": "unknown",
            "notes": "Timeline depends on scope and availability."
        },
        "product_search_queries": [],
        "observations": {
            "visible_hazards": [],
            "image_limitations": [],
            "recommended_next_steps": []
        }
    }


class CostEstimatorServiceV2:
    """
    Production-ready cost estimation service using research-based prompts.
    
    Features:
    - Computer vision spatial analysis with reference object database
    - Tiered cost estimates (Budget/Mid-Range/Premium)
    - Regional pricing adjustments
    - Customer segment detection and adaptation
    - Comprehensive hazard detection
    - Waste factor optimization by material type
    
    Optimized for Gemini 2.5 Flash with structured JSON output.
    """
    
    def __init__(self) -> None:
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        logger.info("💰 CostEstimatorServiceV2 initialized with Gemini 2.5 Flash")

    def _build_prompt(
        self,
        project_description: str,
        project_scope: Optional[str],
        user_location: Optional[str],
        custom_prompt: Optional[str],
        has_images: bool,
    ) -> str:
        """
        Build comprehensive cost estimation prompt using centralized config.
        
        Args:
            project_description: User's project description
            project_scope: Optional additional scope details
            user_location: City, state, province for regional pricing (e.g., "Vancouver, BC")
            custom_prompt: User's custom constraints/preferences
            has_images: Whether images are being analyzed
        
        Returns:
            Complete formatted prompt optimized for Gemini 2.5 Flash
        """
        return get_prompt_for_estimation(
            project_description=project_description,
            project_scope=project_scope,
            user_location=user_location,
            has_images=has_images,
            custom_constraints=custom_prompt
        )

    async def estimate_project_cost(
        self,
        project_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        project_scope: Optional[str] = None,
        user_location: Optional[str] = None,
        include_visuals: bool = True,
        custom_prompt: Optional[str] = None,
        progress_callback: Optional[callable] = None,
    ) -> Dict[str, Any]:
        """
        Generate comprehensive cost estimate with spatial analysis and tiered pricing.
        
        Args:
            project_description: User's project description
            image_bytes_list: Optional list of image bytes for vision analysis
            project_scope: Optional additional scope/context
            user_location: Optional location for regional pricing (defaults to "Vancouver, BC")
            include_visuals: Whether to include visual aids (currently not implemented)
            custom_prompt: Optional user constraints/preferences
            progress_callback: Optional callback for streaming progress updates
        
        Returns:
            Dict containing comprehensive cost estimate with spatial analysis,
            material takeoff, tiered pricing, labor costs, tools, hazards, and more.
        """
        # Default to Vancouver, BC for Canada-focused operations
        if not user_location:
            user_location = "Vancouver, BC"
            logger.info("💰 [V2] No location specified, defaulting to Vancouver, BC (Canada focus)")
        
        logger.info("💰 [V2 RESEARCH-BASED] Starting cost estimation")
        logger.info(f"   Project: '{project_description[:80]}...'")
        logger.info(f"   Location: {user_location}")
        
        if progress_callback:
            await progress_callback({
                "phase": "scope_analysis",
                "status": "in_progress",
                "message": "Analyzing project scope and complexity..."
            })

        # Load images if provided
        images: List[Image.Image] = []
        if image_bytes_list:
            for idx, b in enumerate(image_bytes_list):
                try:
                    images.append(Image.open(BytesIO(b)))
                    logger.info(f"   ✓ Loaded image {idx+1}")
                except Exception as e:
                    logger.warning(f"   Failed to load image {idx+1}: {e}")

        # Sanitize all text inputs to prevent UTF-8 encoding errors
        def sanitize_to_ascii(text: str) -> str:
            """Remove all non-ASCII characters to prevent UTF-8 API errors."""
            if not text:
                return ""
            try:
                # Keep only ASCII printable characters (32-126) plus newlines/tabs
                return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
            except:
                return str(text)
        
        project_description = sanitize_to_ascii(project_description)
        project_scope = sanitize_to_ascii(project_scope) if project_scope else None
        user_location = sanitize_to_ascii(user_location) if user_location else None
        custom_prompt = sanitize_to_ascii(custom_prompt) if custom_prompt else None
        
        # Build research-based prompt with DIY continuation directive
        # IMPORTANT: Even if project seems too complex for DIY, continue with estimates
        # and include warnings about feasibility instead of refusing to estimate
        enhanced_custom_prompt = custom_prompt or ""
        if "diy" in project_description.lower() or "myself" in project_description.lower():
            diy_directive = (
                "\n\n[IMPORTANT DIY DIRECTIVE]: Even if this project appears too complex "
                "for DIY work, provide complete cost estimates with detailed warnings about "
                "complexity, required skills, and safety concerns. Include both DIY and "
                "professional options. For high-complexity projects (L4-L5), emphasize "
                "professional requirements but still provide DIY material costs and realistic "
                "time estimates with skill level warnings."
            )
            enhanced_custom_prompt += diy_directive
            logger.info("   ⚠️  DIY project detected - will include complexity warnings")
        
        prompt = self._build_prompt(
            project_description=project_description,
            project_scope=project_scope,
            user_location=user_location,
            custom_prompt=enhanced_custom_prompt,
            has_images=bool(images),
        )

        content_parts: List[Any] = [prompt]
        if images:
            content_parts.extend(images)
            logger.info(f"   Analyzing with {len(images)} image(s)")

        if progress_callback:
            await progress_callback({
                "phase": "cost_calculation",
                "status": "in_progress",
                "message": "Calculating material and labor costs..."
            })

        try:
            # Generate with optimized config for structured output
            response = await self.model.generate_content_async(
                content_parts,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,  # Low temperature for deterministic output
                    max_output_tokens=16384,  # Increased for comprehensive estimates (was 8192)
                    candidate_count=1,
                    response_mime_type="application/json",  # Force JSON output
                ),
            )

            text = getattr(response, "text", "") or ""
            logger.info(f"[V2 DEBUG] Response length: {len(text)} chars")
            
            # Save raw response for debugging
            try:
                from pathlib import Path
                debug_file = Path(__file__).parent.parent / "raw_gemini_response.json"
                with open(debug_file, "w", encoding="utf-8") as f:
                    f.write(text)
                logger.info(f"[V2 DEBUG] Saved raw response to: {debug_file}")
            except Exception as e:
                logger.warning(f"Could not save debug file: {e}")
            
            if len(text) < 50:
                logger.warning("[V2] Gemini returned unusually short response - using fallback")
                return _fallback_report(project_description)

            # Parse JSON with fallback handling
            logger.info("[V2 DEBUG] Attempting to parse JSON...")
            parsed = extract_json_from_response(text, fallback_schema=_fallback_report(project_description))
            logger.info(f"[V2 DEBUG] Parsed type: {type(parsed)}, is dict: {isinstance(parsed, dict)}")
            if isinstance(parsed, dict):
                logger.info(f"[V2 DEBUG] Parsed keys: {list(parsed.keys())[:10]}")
            
            if not isinstance(parsed, dict):
                logger.error("[V2] Failed to parse response as dict - using fallback")
                return _fallback_report(project_description)

            # Validate and ensure required top-level keys
            self._ensure_schema_compliance(parsed, project_description)
            
            if progress_callback:
                await progress_callback({
                    "phase": "cost_calculation",
                    "status": "complete",
                    "data": {
                        "budget_range": parsed.get("total_project_cost", {}).get("budget", {}),
                        "mid_range": parsed.get("total_project_cost", {}).get("mid_range", {})
                    }
                })

            logger.info("   ✓ Cost estimation complete")
            return parsed

        except Exception as e:
            logger.error(f"[V2] Cost estimation failed: {e}", exc_info=True)
            return _fallback_report(project_description)

    async def estimate_project_cost_stream(
        self,
        project_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        project_scope: Optional[str] = None,
        user_location: Optional[str] = None,
        include_visuals: bool = True,
        custom_prompt: Optional[str] = None,
    ):
        """
        Stream cost estimation with progressive updates.
        
        Yields events at key stages:
        - scope_analysis: Initial project scope and complexity assessment
        - cost_calculation: Material, labor, and total cost calculations
        - complete: Final report with all details
        """
        from typing import AsyncGenerator
        
        # Default to Vancouver, BC for Canada-focused operations
        if not user_location:
            user_location = "Vancouver, BC"
            logger.info("💰 [V2 STREAM] No location specified, defaulting to Vancouver, BC")
        
        logger.info("💰 [V2 STREAM] Starting cost estimation with streaming")
        logger.info(f"   Project: '{project_description[:80]}...'")
        logger.info(f"   Location: {user_location}")
        
        yield {"type": "start", "message": "Starting cost estimation", "mode": "cost_estimate"}
        
        # Step 1: Scope Analysis
        yield {
            "type": "step_start",
            "step": "scope_analysis",
            "message": "🔍 Analyzing project scope and complexity...",
            "percent": 10
        }

        # Load images if provided
        images: List[Image.Image] = []
        if image_bytes_list:
            for idx, b in enumerate(image_bytes_list):
                try:
                    images.append(Image.open(BytesIO(b)))
                    logger.info(f"   ✓ Loaded image {idx+1}")
                except Exception as e:
                    logger.warning(f"   Failed to load image {idx+1}: {e}")

        # Sanitize all text inputs
        def sanitize_to_ascii(text: str) -> str:
            if not text:
                return ""
            try:
                return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
            except:
                return str(text)
        
        project_description = sanitize_to_ascii(project_description)
        project_scope = sanitize_to_ascii(project_scope) if project_scope else None
        user_location = sanitize_to_ascii(user_location) if user_location else None
        custom_prompt = sanitize_to_ascii(custom_prompt) if custom_prompt else None
        
        # Build prompt with DIY directive if applicable
        enhanced_custom_prompt = custom_prompt or ""
        if "diy" in project_description.lower() or "myself" in project_description.lower():
            diy_directive = (
                "\n\n[IMPORTANT DIY DIRECTIVE]: Even if this project appears too complex "
                "for DIY work, provide complete cost estimates with detailed warnings about "
                "complexity, required skills, and safety concerns. Include both DIY and "
                "professional options. For high-complexity projects (L4-L5), emphasize "
                "professional requirements but still provide DIY material costs and realistic "
                "time estimates with skill level warnings."
            )
            enhanced_custom_prompt += diy_directive
            logger.info("   ⚠️  DIY project detected - will include complexity warnings")
        
        prompt = self._build_prompt(
            project_description=project_description,
            project_scope=project_scope,
            user_location=user_location,
            custom_prompt=enhanced_custom_prompt,
            has_images=bool(images),
        )

        content_parts: List[Any] = [prompt]
        if images:
            content_parts.extend(images)
            logger.info(f"   Analyzing with {len(images)} image(s)")

        yield {
            "type": "step_complete",
            "step": "scope_analysis",
            "message": "Scope analysis complete",
            "percent": 30
        }
        
        # Step 2: Cost Calculation
        yield {
            "type": "step_start",
            "step": "cost_calculation",
            "message": "💰 Calculating material and labor costs...",
            "percent": 40
        }

        try:
            # Generate with optimized config for structured output
            response = await self.model.generate_content_async(
                content_parts,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    max_output_tokens=16384,
                    candidate_count=1,
                    response_mime_type="application/json",
                ),
            )

            text = getattr(response, "text", "") or ""
            logger.info(f"[V2 STREAM DEBUG] Response length: {len(text)} chars")
            
            if len(text) < 50:
                logger.warning("[V2 STREAM] Gemini returned unusually short response")
                yield {
                    "type": "error",
                    "error": "AI response too short, using fallback estimate"
                }
                return

            # Parse JSON
            parsed = extract_json_from_response(text, fallback_schema=_fallback_report(project_description))
            
            if not isinstance(parsed, dict):
                logger.error("[V2 STREAM] Failed to parse response as dict")
                yield {
                    "type": "error",
                    "error": "Failed to parse cost estimate"
                }
                return

            # Validate schema
            self._ensure_schema_compliance(parsed, project_description)
            
            yield {
                "type": "step_complete",
                "step": "cost_calculation",
                "message": "Cost calculation complete",
                "data": {
                    "budget_range": parsed.get("total_project_cost", {}).get("budget", {}),
                    "mid_range": parsed.get("total_project_cost", {}).get("mid_range", {})
                },
                "percent": 90
            }

            # Final completion
            yield {
                "type": "complete",
                "report": parsed,
                "percent": 100
            }

            logger.info("   ✓ Cost estimation streaming complete")

        except Exception as e:
            logger.error(f"[V2 STREAM] Cost estimation failed: {e}", exc_info=True)
            yield {
                "type": "error",
                "error": str(e)
            }



    def _ensure_schema_compliance(self, parsed: Dict[str, Any], project_description: str) -> None:
        """Ensure parsed response has all required keys with proper structure"""
        fallback = _fallback_report(project_description)
        
        # Top-level keys
        parsed.setdefault("project_description", project_description)
        parsed.setdefault("project_summary", fallback.get("project_analysis", {}))  # Map to frontend expectation
        parsed.setdefault("project_analysis", fallback["project_analysis"])
        parsed.setdefault("material_costs", fallback["material_costs"])
        parsed.setdefault("labor_costs", fallback["labor_costs"])
        parsed.setdefault("tool_costs", fallback["tool_costs"])
        parsed.setdefault("additional_costs", fallback["additional_costs"])
        parsed.setdefault("total_project_cost", fallback["total_project_cost"])
        parsed.setdefault("timeline_estimate", fallback["timeline_estimate"])
        parsed.setdefault("product_search_queries", [])
        parsed.setdefault("product_sourcing", {"search_queries": [], "suggested_retailers": ""})
        parsed.setdefault("observations", fallback["observations"])
        parsed.setdefault("safety_observations", {"immediate_hazards": [], "potential_issues": [], "testing_recommended": []})
        
        # Add spatial_analysis if present in parsed but not in fallback
        if "spatial_analysis" not in parsed:
            parsed["spatial_analysis"] = {
                "reference_anchor_used": "Not available",
                "scale_factor": "N/A",
                "dimensions": {
                    "length": "Unknown",
                    "width": "Unknown",
                    "total_area": "Unknown",
                    "calculation_notes": "No images provided or insufficient reference objects for measurement"
                }
            }
        
        # Add explicit estimate disclaimer
        obs = parsed.get("observations", {})
        if isinstance(obs, dict):
            obs.setdefault(
                "accuracy_note",
                "All measurements and pricing are estimates based on image analysis. Professional on-site "
                "measurement required before purchasing. ±10-15% variance expected for HIGH confidence, "
                "±20%+ for MEDIUM/LOW confidence estimates. Verify all local code requirements and permits."
            )


cost_estimator_service_v2 = CostEstimatorServiceV2()
