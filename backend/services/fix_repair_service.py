"""
Fix/Repair Service - Diagnose and fix home problems with safety-first approach

Helps users:
- Diagnose common home problems
- Get step-by-step repair instructions with safety warnings
- Find parts and tools using native Google Search
- Analyze repair vs replace costs
- Know when to call a professional

MODERNIZATION: Integrated with unified prompt architecture
- Routes plumbing → PlumbingPrompter (39% of conversations)
- Routes HVAC → HVACPrompter (12% of conversations)
- Validation mode → ValidationPrompter (17% of workflows)
- IMAGE-FIRST approach: generates visuals before text
- Context-aware: adapts to skill level, budget, urgency
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from google import genai as genai_sdk
from google.genai import types
import google.generativeai as genai
from adk_config import get_gemini_client
from config import settings
from services.image_generation_service import image_generation_service
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config
from prompts import repair_diagnostics
from services.enhanced_youtube_service import enhanced_youtube_service

# Import DIY guide agent for repair instructions
from adk_agents.sub_agents import diy_guide_agent
from models.diy_guide import DIYGuide

# Import unified prompt architecture
from services.prompt_engine import (
    select_prompter,
    plumbing_prompter,
    hvac_prompter,
    validation_prompter
)
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)


class FixRepairService:
    """Diagnose and repair home problems with safety-first approach."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        # Native Gemini SDK client for tools
        self.genai_sdk_client = genai_sdk.Client(api_key=settings.gemini_api_key)
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        # DIY Guide Agent for repair instructions
        self.diy_guide_agent = diy_guide_agent
        
        logger.info("✅ Fix/Repair Service initialized with DIY guide generation")

    async def generate_fix_report(
        self,
        problem_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        problem_category: Optional[str] = None,
        urgency: Optional[str] = None,
        include_visuals: bool = True,
        mode: str = "diagnose",  # "diagnose" or "validate"
        prompt_parameters: Optional[PromptParameters] = None  # NEW: From workflow router
    ) -> Dict[str, Any]:
        """
        Generate comprehensive fix/repair report or validation assessment.
        
        MODERNIZED: Uses category-specific prompters for 51%+ of conversations

        Args:
            problem_description: Description of the problem
            image_bytes_list: Optional photos of the problem
            problem_category: Optional category hint
            urgency: Optional urgency level
            include_visuals: Whether to generate visual aids
            mode: "diagnose" (default) for full repair report, "validate" for "Is This Normal?" mode
            prompt_parameters: PromptParameters from workflow router (NEW)

        Returns:
            Fix report with diagnosis, safety info, instructions, parts, and costs
            OR validation report with status, severity, safety, and timeline
        """
        # STEP 0: Auto-detect category and parameters if not provided
        if prompt_parameters is None:
            logger.info("🎯 Auto-detecting category with PromptSelector...")
            context = {"images": image_bytes_list} if image_bytes_list else None
            prompter, prompt_parameters = select_prompter(problem_description, context=context)
            logger.info(f"✅ Detected: {prompt_parameters.detected_category} | Skill: {prompt_parameters.skill_level}")
        
        # Route to appropriate mode
        if mode == "validate" or prompt_parameters.validation_mode:
            return await self.validate_condition(
                problem_description=problem_description,
                image_bytes_list=image_bytes_list,
                time_duration=urgency,
                prompt_parameters=prompt_parameters
            )
        
        # Continue with existing diagnose mode
        try:
            logger.info(f"🔧 Generating fix report for: {problem_description[:100]}")
            
            # Sanitize all text inputs to prevent UTF-8 encoding errors
            def sanitize_to_ascii(text: str) -> str:
                """Remove all non-ASCII characters to prevent UTF-8 API errors."""
                if not text:
                    return ""
                try:
                    return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
                except:
                    return str(text)
            
            problem_description = sanitize_to_ascii(problem_description)
            problem_category = sanitize_to_ascii(problem_category) if problem_category else None
            urgency = sanitize_to_ascii(urgency) if urgency else None

            # Extract first image for diagnosis (if provided)
            image_bytes = None
            if image_bytes_list and len(image_bytes_list) > 0:
                image_bytes = image_bytes_list[0]

            # Step 1: Diagnose the problem
            logger.info("🔍 Diagnosing problem...")
            diagnosis = await self._diagnose_problem(
                problem_description, image_bytes, problem_category
            )

            # Step 2: Assess safety
            logger.info("⚠️ Assessing safety considerations...")
            safety = await self._assess_safety(diagnosis, problem_description)

            # Step 3: Generate repair instructions
            logger.info("📝 Generating repair instructions...")
            instructions = await self._generate_repair_instructions(
                problem_description, diagnosis, safety
            )

            # Step 4: Find parts and tools
            logger.info("🔍 Finding parts and tools...")
            parts_tools = await self._find_parts_and_tools(
                diagnosis, instructions
            )

            # Step 5: Analyze costs
            logger.info("💰 Analyzing costs...")
            cost_analysis = await self._analyze_costs(
                diagnosis, parts_tools, problem_description
            )

            # Step 6: Determine professional triggers
            logger.info("👷 Determining when to call professional...")
            pro_triggers = await self._determine_professional_triggers(
                diagnosis, safety
            )

            # Step 7: Find YouTube videos
            logger.info("📺 Finding YouTube videos...")
            youtube_videos = await self._find_youtube_videos(diagnosis)
            
            # Note: repair_instructions already contains comprehensive repair guide
            # No separate repair_guide generation needed - instructions are detailed

            # Build report
            report = {
                "problem_diagnosis": diagnosis,
                "safety_considerations": safety,
                "repair_instructions": instructions,
                "parts_and_tools": parts_tools,
                "cost_analysis": cost_analysis,
                "when_to_call_pro": pro_triggers,
                "problem_description": problem_description,
                "youtube_videos": youtube_videos
            }

            # Generate visual aids if requested
            if include_visuals:
                logger.info("🎨 Generating visual aids...")
                visual_aids = await self._generate_visual_aids(report, image_bytes_list)
                report["visual_aids"] = visual_aids

            logger.info("✅ Fix report generated successfully")
            return report

        except Exception as e:
            logger.error(f"❌ Fix report generation failed: {str(e)}", exc_info=True)
            raise

    async def generate_fix_report_stream(
        self,
        problem_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        problem_category: Optional[str] = None,
        urgency: Optional[str] = None,
        include_visuals: bool = True,
        mode: str = "diagnose",
        prompt_parameters: Optional[PromptParameters] = None
    ):
        """
        Stream fix/repair report generation with progressive updates.
        
        Yields events at each step for real-time UI feedback.
        Similar to existing method but yields events instead of blocking.
        
        Yields:
            Dict[str, Any]: SSE events with type, step, data, and progress info
        """
        try:
            # STEP 0: Auto-detect category and parameters if not provided
            if prompt_parameters is None:
                logger.info("🎯 Auto-detecting category with PromptSelector...")
                context = {"images": image_bytes_list} if image_bytes_list else None
                prompter, prompt_parameters = select_prompter(problem_description, context=context)
                logger.info(f"✅ Detected: {prompt_parameters.detected_category} | Skill: {prompt_parameters.skill_level}")
            
            # Route to appropriate mode
            if mode == "validate" or prompt_parameters.validation_mode:
                # Validation mode - stream validation steps
                yield {"type": "start", "mode": "validate", "total_steps": 1}
                yield {"type": "step_start", "step": "validation", "message": "🔍 Validating condition..."}
                
                result = await self.validate_condition(
                    problem_description=problem_description,
                    image_bytes_list=image_bytes_list,
                    time_duration=urgency,
                    prompt_parameters=prompt_parameters
                )
                
                yield {"type": "step_complete", "step": "validation", "data": result}
                yield {"type": "complete", "report": result}
                return
            
            # Diagnose mode - stream each step
            total_steps = 8 if include_visuals else 7
            yield {"type": "start", "mode": "diagnose", "total_steps": total_steps}
            
            # Sanitize inputs
            def sanitize_to_ascii(text: str) -> str:
                """Remove all non-ASCII characters to prevent UTF-8 API errors."""
                if not text:
                    return ""
                try:
                    return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
                except:
                    return str(text)
            
            problem_description = sanitize_to_ascii(problem_description)
            problem_category = sanitize_to_ascii(problem_category) if problem_category else None
            urgency = sanitize_to_ascii(urgency) if urgency else None
            
            image_bytes = None
            if image_bytes_list and len(image_bytes_list) > 0:
                image_bytes = image_bytes_list[0]
            
            # Step 1: Diagnose the problem
            yield {"type": "step_start", "step": "diagnosis", "message": "🔍 Diagnosing problem...", "progress": 0}
            logger.info("🔍 Diagnosing problem...")
            diagnosis = await self._diagnose_problem(
                problem_description, image_bytes, problem_category
            )
            yield {"type": "step_complete", "step": "diagnosis", "data": diagnosis, "progress": 14}
            
            # Step 2: Assess safety
            yield {"type": "step_start", "step": "safety", "message": "⚠️ Assessing safety considerations...", "progress": 14}
            logger.info("⚠️ Assessing safety considerations...")
            safety = await self._assess_safety(diagnosis, problem_description)
            yield {"type": "step_complete", "step": "safety", "data": safety, "progress": 28}
            
            # Step 3: Generate repair instructions
            yield {"type": "step_start", "step": "instructions", "message": "📝 Generating repair instructions...", "progress": 28}
            logger.info("📝 Generating repair instructions...")
            instructions = await self._generate_repair_instructions(
                problem_description, diagnosis, safety
            )
            yield {"type": "step_complete", "step": "instructions", "data": instructions, "progress": 43}
            
            # Step 4: Find parts and tools
            yield {"type": "step_start", "step": "parts_tools", "message": "🔍 Finding parts and tools...", "progress": 43}
            logger.info("🔍 Finding parts and tools...")
            parts_tools = await self._find_parts_and_tools(
                diagnosis, instructions
            )
            yield {"type": "step_complete", "step": "parts_tools", "data": parts_tools, "progress": 57}
            
            # Step 5: Analyze costs
            yield {"type": "step_start", "step": "costs", "message": "💰 Analyzing costs...", "progress": 57}
            logger.info("💰 Analyzing costs...")
            cost_analysis = await self._analyze_costs(
                diagnosis, parts_tools, problem_description
            )
            yield {"type": "step_complete", "step": "costs", "data": cost_analysis, "progress": 71}
            
            # Step 6: Determine professional triggers
            yield {"type": "step_start", "step": "pro_triggers", "message": "👷 Determining when to call professional...", "progress": 71}
            logger.info("👷 Determining when to call professional...")
            pro_triggers = await self._determine_professional_triggers(
                diagnosis, safety
            )
            yield {"type": "step_complete", "step": "pro_triggers", "data": pro_triggers, "progress": 85}
            
            # Step 7: Find YouTube videos
            yield {"type": "step_start", "step": "videos", "message": "📺 Finding YouTube videos...", "progress": 85}
            logger.info("📺 Finding YouTube videos...")
            youtube_videos = await self._find_youtube_videos(diagnosis)
            yield {" type": "step_complete", "step": "videos", "data": youtube_videos, "progress": 92}
            
            # Build report
            report = {
                "problem_diagnosis": diagnosis,
                "safety_considerations": safety,
                "repair_instructions": instructions,
                "parts_and_tools": parts_tools,
                "cost_analysis": cost_analysis,
                "when_to_call_pro": pro_triggers,
                "problem_description": problem_description,
                "youtube_videos": youtube_videos
            }
            
            # Step 8: Generate visual aids if requested
            if include_visuals:
                yield {"type": "step_start", "step": "visuals", "message": "🎨 Generating visual aids...", "progress": 92}
                logger.info("🎨 Generating visual aids...")
                visual_aids = await self._generate_visual_aids(report, image_bytes_list)
                report["visual_aids"] = visual_aids
                yield {"type": "step_complete", "step": "visuals", "data": visual_aids, "progress": 100}
            
            logger.info("✅ Fix report generated successfully")
            yield {"type": "complete", "report": report, "progress": 100}
            
        except Exception as e:
            logger.error(f"❌ Fix report generation failed: {str(e)}", exc_info=True)
            yield {"type": "error", "error": str(e)}
            raise

    async def _diagnose_problem(
        self,
        problem_description: str,
        image_bytes: Optional[bytes],
        problem_category: Optional[str]
    ) -> Dict[str, Any]:
        """Diagnose the problem and determine likely cause."""

        # Use structured diagnostic prompt with professional repair taxonomy
        prompt = repair_diagnostics.get_diagnosis_prompt(problem_description, problem_category)

        try:
            # Use image if provided
            if image_bytes:
                from PIL import Image
                from io import BytesIO
                image = Image.open(BytesIO(image_bytes))
                
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [prompt, image],
                    generation_config={'temperature': 0.1, 'max_output_tokens': 32768}  # Increased to 32K to prevent JSON truncation
                )
            else:
                response = await asyncio.to_thread(
                    self.gemini_client.models.generate_content,
                    model=settings.gemini_model,
                    contents=prompt,
                    config=build_generate_config(temperature=0.3)
                )

            fallback = {
                "likely_cause": "Unable to determine cause",
                "severity": "moderate",
                "urgency_assessment": "Assess situation carefully",
                "safety_level": "caution_required",
                "problem_type": "general"
            }

            return extract_json_from_response(response.text, fallback)

        except Exception as e:
            logger.error(f"❌ Problem diagnosis failed: {str(e)}", exc_info=True)
            return {
                "likely_cause": "Unable to diagnose - please provide more details",
                "severity": "moderate",
                "urgency_assessment": "Consult a professional for accurate diagnosis",
                "safety_level": "caution_required",
                "problem_type": "general"
            }

    async def _assess_safety(
        self,
        diagnosis: Dict[str, Any],
        problem_description: str
    ) -> Dict[str, Any]:
        """Assess safety considerations and warnings."""

        problem_type = diagnosis.get("problem_type", "general")
        safety_level = diagnosis.get("safety_level", "caution_required")

        # Use structured safety assessment prompt with hazard protocols
        severity = diagnosis.get('severity', 'moderate')
        prompt = repair_diagnostics.get_safety_prompt(problem_description, problem_type, safety_level, severity)

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(temperature=0.2)
        )

        fallback = {
            "critical_warnings": ["If unsure, consult a professional"],
            "safety_equipment_required": ["Safety glasses", "Work gloves"],
            "preparation_steps": ["Clear work area", "Gather tools"],
            "hazard_alerts": ["Work carefully and methodically"]
        }

        return extract_json_from_response(response.text, fallback)

    async def _generate_repair_instructions(
        self,
        problem_description: str,
        diagnosis: Dict[str, Any],
        safety: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate step-by-step repair instructions."""

        # Use structured repair instructions prompt with labor considerations
        likely_cause = diagnosis.get('likely_cause', 'Unknown cause')
        safety_level_val = diagnosis.get('safety_level', 'caution_required')
        severity = diagnosis.get('severity', 'moderate')
        prompt = repair_diagnostics.get_instructions_prompt(problem_description, likely_cause, safety_level_val, severity)

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(temperature=0.3, max_output_tokens=32768)  # Increased to 32K to prevent JSON truncation
        )

        fallback = {
            "difficulty_level": "medium",
            "estimated_time": "1-2 hours",
            "steps": [],
            "common_mistakes": [],
            "pro_tips": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _find_parts_and_tools(
        self,
        diagnosis: Dict[str, Any],
        instructions: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Find required parts and tools using native Google Search."""

        # Extract parts from diagnosis and instructions
        likely_cause = diagnosis.get("likely_cause", "")
        
        # Use structured parts/tools prompt with repair-specific quantities
        problem_type = diagnosis.get('problem_type', 'general')
        prompt = repair_diagnostics.get_parts_tools_prompt(likely_cause, problem_type)

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(temperature=0.3)
        )

        parts_tools_data = extract_json_from_response(response.text, {
            "required_parts": [],
            "required_tools": []
        })

        # Search for parts with native google_search
        enhanced_parts = []
        for part in parts_tools_data.get("required_parts", [])[:3]:  # Limit to 3 parts
            part_recs = await self._search_for_part(
                part_name=part.get("part_name", ""),
                specifications=part.get("specifications", "")
            )
            part["product_recommendations"] = part_recs
            enhanced_parts.append(part)

        parts_tools_data["required_parts"] = enhanced_parts
        return parts_tools_data

    async def _search_for_part(
        self,
        part_name: str,
        specifications: str
    ) -> Dict[str, Any]:
        """Search for a specific part using native Google Search."""
        
        if not part_name:
            return {"purchase_options": []}

        logger.info(f"🔍 Searching for part: {part_name}")

        prompt = f"""Find this replacement part:

PART: {part_name}
SPECIFICATIONS: {specifications}

Search Home Depot, Lowe's, and Amazon for exact matches or compatible alternatives.

Return JSON:
{{
  "purchase_options": [
    {{
      "retailer": "Home Depot",
      "product_name": "exact product name",
      "price": 0.0,
      "url": "product URL",
      "in_stock": true
    }}
  ]
}}

Focus on finding real, available products with current prices."""

        try:
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )

            def search_part():
                return self.genai_sdk_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=config
                )

            response = await asyncio.to_thread(search_part)
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            part_data = extract_json_from_response(response_text, {
                "purchase_options": []
            })

            # Log grounding
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    sources = candidate.grounding_metadata.grounding_chunks
                    logger.info(f"✅ Part '{part_name}' grounded in {len(sources) if sources else 0} sources")

            return part_data

        except Exception as e:
            logger.error(f"❌ Part search failed for {part_name}: {str(e)}")
            return {"purchase_options": []}

    async def _analyze_costs(
        self,
        diagnosis: Dict[str, Any],
        parts_tools: Dict[str, Any],
        problem_description: str
    ) -> Dict[str, Any]:
        """Analyze DIY vs professional costs using native Google Search."""

        problem_type = diagnosis.get("problem_type", "general")
        likely_cause = diagnosis.get("likely_cause", "Unknown cause")
        
        # Use structured cost analysis prompt with repair cost factors
        severity = diagnosis.get('severity', 'moderate')
        prompt = repair_diagnostics.get_cost_analysis_prompt(problem_description, likely_cause, problem_type, severity)

        try:
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )

            def search_costs():
                return self.genai_sdk_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=config
                )

            response = await asyncio.to_thread(search_costs)
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            cost_data = extract_json_from_response(response_text, {
                "diy_cost": {"parts": 0, "tools_if_needed": 0, "total_low": 0, "total_high": 0},
                "professional_cost": {"estimated_low": 0, "estimated_high": 0, "typical_service_call": 0},
                "recommendation": {
                    "suggestion": "diy_repair",
                    "reasoning": "Cost analysis unavailable",
                    "break_even_analysis": "Compare quotes"
                }
            })

            return cost_data

        except Exception as e:
            logger.error(f"❌ Cost analysis failed: {str(e)}")
            return {
                "diy_cost": {"parts": 0, "tools_if_needed": 0, "total_low": 0, "total_high": 0},
                "professional_cost": {"estimated_low": 0, "estimated_high": 0, "typical_service_call": 0},
                "recommendation": {
                    "suggestion": "get_quotes",
                    "reasoning": "Unable to estimate costs accurately",
                    "break_even_analysis": "Get multiple professional quotes"
                }
            }

    async def _determine_professional_triggers(
        self,
        diagnosis: Dict[str, Any],
        safety: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Determine when to call a professional."""

        problem_type = diagnosis.get("problem_type", "general")
        safety_level = diagnosis.get("safety_level", "caution_required")

        # Use structured professional triggers prompt with complexity auto-detection
        severity = diagnosis.get('severity', 'moderate')
        prompt = repair_diagnostics.get_professional_triggers_prompt(problem_type, safety_level, severity)

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(temperature=0.2)
        )

        fallback = {
            "call_professional_if": ["If you're unsure or uncomfortable"],
            "emergency_contacts": [
                {"service_type": "Emergency", "when_to_call": "Life-threatening situations", "typical_number": "911"}
            ]
        }

        return extract_json_from_response(response.text, fallback)

    async def _find_youtube_videos(
        self,
        diagnosis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Find relevant YouTube repair videos using enhanced search with trusted channels."""
        likely_cause = diagnosis.get("likely_cause", "")
        problem_type = diagnosis.get("problem_type", "")
        
        if not likely_cause and not problem_type:
            return []
        
        # Build a simple, natural search query
        # Use problem_type as the main search term
        if problem_type:
            # Just use the problem type for cleaner searches
            base_query = f"{problem_type} repair"
        else:
            # Fallback: use first 3-4 words from likely_cause
            words = likely_cause.split()[:4]
            base_query = " ".join(words) + " repair"
        
        # Determine category for trusted channel filtering
        category = "general_diy"
        if problem_type:
            problem_lower = problem_type.lower()
            if any(term in problem_lower for term in ["plumb", "faucet", "pipe", "drain", "toilet"]):
                category = "plumbing"
            elif any(term in problem_lower for term in ["electric", "outlet", "switch", "wir"]):
                category = "electrical"
            elif any(term in problem_lower for term in ["hvac", "heat", "cool", "furnace", "ac"]):
                category = "hvac"
            elif any(term in problem_lower for term in ["roof", "gutter", "siding"]):
                category = "roofing"
            elif any(term in problem_lower for term in ["deck", "fence", "patio"]):
                category = "outdoor"
        
        logger.info(f"🔍 Searching YouTube with trusted channels - Category: {category}, Query: '{base_query}'")
        
        try:
            # Use enhanced YouTube service with trusted channel filtering
            videos = await enhanced_youtube_service.search_videos_with_channel_filter(
                query=base_query,
                category=category,
                max_results=5
            )
            
            trusted_count = sum(1 for v in videos if v.get('is_trusted', False))
            logger.info(f"📺 Found {len(videos)} videos ({trusted_count} from trusted channels)")
            
            return videos
            
        except Exception as e:
            logger.error(f"❌ YouTube video search failed: {e}")
            return []

    async def _generate_before_after_transformation(
        self,
        report: Dict[str, Any],
        image_bytes_list: List[bytes]
    ) -> Dict[str, Any]:
        """Generate before/after showing repaired state."""
        import base64
        
        if not image_bytes_list or len(image_bytes_list) == 0:
            return None
        
        selected_image_bytes = image_bytes_list[0]
        logger.info(f"📸 Using image 1/{len(image_bytes_list)} for repair visualization")
        
        problem_desc = report.get("problem_description", "repair")
        diagnosis = report.get("problem_diagnosis", {})
        likely_cause = diagnosis.get("likely_cause", "issue")
        
        transformation_prompt = f"""Transform this to show the REPAIRED/FIXED state.
PROBLEM: {problem_desc}
CAUSE: {likely_cause}
Show professional repair completion. Maintain exact layout/angle. Remove damage/issues. Photorealistic."""

        try:
            logger.info("🎨 Generating after (repaired) transformation...")
            result = await image_generation_service.generate_room_transformation(
                input_image_bytes=selected_image_bytes,
                transformation_prompt=transformation_prompt,
                style="photorealistic interior photography",
                creativity=0.6,
                resolution="1024x1024",
                use_grounding=True
            )
            
            after_image_bytes = result.get("generated_images", [None])[0]
            if not after_image_bytes:
                raise Exception("No after image")
            
            before_base64 = base64.b64encode(selected_image_bytes).decode('utf-8')
            after_base64 = base64.b64encode(after_image_bytes).decode('utf-8')
            
            logger.info("✅ Before/after repair visualization generated")
            return {
                "before_image": f"data:image/jpeg;base64,{before_base64}",
                "after_image": f"data:image/png;base64,{after_base64}",
                "transformation_description": problem_desc,
                "repair_type": likely_cause
            }
        except Exception as e:
            logger.error(f"Before/after failed: {e}")
            return None

    async def _generate_visual_aids(self, report: Dict[str, Any], image_bytes_list: Optional[List[bytes]] = None) -> Dict[str, str]:
        """Generate AI-powered visual aids."""
        
        visual_aids = {}

        try:
            problem_desc = report.get("problem_description", "home repair")
            diagnosis = report.get("problem_diagnosis", {})

            # Generate safety infographic
            safety_prompt = f"""Create a safety infographic for {problem_desc} repair.

Show:
- Critical safety warnings
- Required safety equipment
- Step-by-step safety procedures

Style: Clear, color-coded (red=danger, yellow=caution, green=safe), icons, bold text"""

            result = await image_generation_service.generate_from_text(
                text_prompt=safety_prompt,
                creativity=0.5,
                resolution="1024x1024"
            )
            safety_img_bytes = result.get('generated_images', [None])[0]
            if safety_img_bytes:
                import base64
                safety_img_b64 = base64.b64encode(safety_img_bytes).decode('utf-8')
                visual_aids["safety_infographic"] = f"data:image/png;base64,{safety_img_b64}"
            
            # Generate before/after if images provided
            if image_bytes_list and len(image_bytes_list) > 0:
                before_after = await self._generate_before_after_transformation(report, image_bytes_list)
                if before_after:
                    visual_aids["before_after_transformation"] = before_after
                    logger.info("✅ Before/after repair visualization added")

            logger.info("✅ Visual aids generated")

        except Exception as e:
            logger.error(f"⚠️ Visual aids generation failed: {str(e)}")

        return visual_aids


    async def validate_condition(
        self,
        problem_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        time_duration: Optional[str] = None,
        prompt_parameters: Optional[PromptParameters] = None  # NEW
    ) -> Dict[str, Any]:
        """
        Validate if a condition is normal/safe/urgent ("Is This Normal?" mode).
        
        MODERNIZED: Uses ValidationPrompter for consistent assessment
        
        Args:
            problem_description: Description of the condition to validate
            image_bytes_list: Optional photos of the condition
            time_duration: How long condition has been present (e.g., "hours", "days", "weeks")
            prompt_parameters: PromptParameters with context (NEW)
            
        Returns:
            {
                "mode": "validate",
                "status": "normal" | "monitor" | "action_needed" | "urgent",
                "severity_score": 1-10,
                "safety": true/false,
                "timeline": "immediate" | "this_week" | "this_month" | "this_year" | "cosmetic_only",
                "explanation": "Why this assessment",
                "next_steps": ["actionable recommendations"],
                "professional_needed": true/false,
                "watch_for": ["warning signs"],
                "confidence": 0.0-1.0
            }
        """
        try:
            logger.info(f"🔍 Validating condition: {problem_description[:100]}")
            
            # Get validation prompt
            prompt = repair_diagnostics.get_validation_prompt(
                problem_description=problem_description,
                time_duration=time_duration
            )
            
            # Use image if provided
            if image_bytes_list and len(image_bytes_list) > 0:
                from PIL import Image
                from io import BytesIO
                
                image = Image.open(BytesIO(image_bytes_list[0]))
                
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [prompt, image],
                    generation_config={'temperature': 0.2, 'max_output_tokens': 4096}
                )
            else:
                response = await asyncio.to_thread(
                    self.gemini_client.models.generate_content,
                    model=settings.gemini_model,
                    contents=prompt,
                    config=build_generate_config(temperature=0.2)
                )
            
            fallback = {
                "status": "monitor",
                "severity_score": 5,
                "safety": True,
                "timeline": "this_month",
                "explanation": "Unable to assess fully - recommend professional inspection",
                "next_steps": ["Consider professional assessment"],
                "professional_needed": True,
                "watch_for": ["Any worsening of the condition"],
                "confidence": 0.3
            }
            
            validation_result = extract_json_from_response(response.text, fallback)
            
            # Add mode identifier
            validation_result["mode"] = "validate"
            validation_result["problem_description"] = problem_description
            validation_result["time_duration"] = time_duration
            
            # Log result
            status = validation_result.get("status", "unknown")
            severity = validation_result.get("severity_score", 0)
            logger.info(f"✅ Validation complete: {status} (severity: {severity}/10)")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"❌ Validation failed: {str(e)}", exc_info=True)
            return {
                "mode": "validate",
                "status": "monitor",
                "severity_score": 5,
                "safety": True,
                "timeline": "this_week",
                "explanation": f"Unable to validate condition: {str(e)}. Recommend professional assessment.",
                "next_steps": ["Consult a professional for accurate assessment"],
                "professional_needed": True,
                "watch_for": ["Any changes in the condition"],
                "confidence": 0.0,
                "error": str(e)
            }


# Singleton instance
fix_repair_service = FixRepairService()
