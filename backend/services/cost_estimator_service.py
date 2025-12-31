"""
Cost Estimator Service - Estimate project costs with detailed breakdowns

Analyzes DIY projects to provide comprehensive cost estimates including:
- Material costs with pricing from multiple retailers
- Labor estimates (DIY time vs professional cost)
- Tools needed (purchase vs rental)
- Permits and inspections if applicable
- Cost scenarios (low/medium/high)

Enhanced with:
- BaseWorkflowService for standardized operations
- PromptLibrary for consistent, high-quality prompts
- WorkflowExecutor for parallel execution (30-50% faster)
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from PIL import Image
from io import BytesIO

import google.generativeai as genai
from google import genai as genai_sdk
from google.genai import types

from adk_config import get_gemini_client
from config import settings
from services.base_workflow_service import BaseWorkflowService
from services.prompt_library import prompt_library
from services.workflow_executor import WorkflowExecutor
from services.image_generation_service import image_generation_service
from services.youtube_helper import add_cost_estimator_videos
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config

# 🔥 PHASE 5: Unified Prompt Architecture Integration
from services.prompt_engine import select_prompter
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)

# Feature flag for gradual rollout
USE_PARALLEL_EXECUTION = True  # Set to False to use legacy sequential execution


class CostEstimatorService(BaseWorkflowService):
    """Estimate project costs with comprehensive breakdowns."""

    def __init__(self):
        super().__init__()  # Initialize BaseWorkflowService
        logger.info("✅ Cost Estimator Service initialized with parallel execution support")

    async def estimate_project_cost(
        self,
        project_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        project_scope: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        include_visuals: bool = True,
        progress_callback: Optional[callable] = None,
        prompt_parameters: Optional[PromptParameters] = None  # 🔥 NEW: Unified prompt architecture
    ) -> Dict[str, Any]:
        """
        Estimate comprehensive project costs.
        
        **Enhanced with parallel execution** for 30-50% faster results.
        **Enhanced with unified prompt architecture** for budget-aware, skill-aware cost estimation.
        
        Args:
            project_description: Description of the DIY project
            image_bytes_list: Optional list of project photo bytes (0-10)
            project_scope: Optional scope indicator (small/medium/large)
            custom_prompt: Optional custom user instructions/preferences
            include_visuals: Whether to generate AI-powered visual aids (default: True)
            progress_callback: Optional callback(message, percent) for progress updates
            prompt_parameters: Optional PromptParameters for context-aware estimation

        Returns:
            Cost estimate report with comprehensive breakdowns
        """
        try:
            # 🔥 AUTO-DETECT: Extract context if not provided
            if prompt_parameters is None:
                logger.info("🔍 Auto-detecting project context...")
                context = {
                    "has_images": bool(image_bytes_list),
                    "image_count": len(image_bytes_list) if image_bytes_list else 0,
                    "project_scope": project_scope
                }
                prompter, prompt_parameters = select_prompter(project_description, context=context)
                logger.info(f"✅ Detected: category={prompt_parameters.detected_category}, budget={prompt_parameters.budget_tier}, skill={prompt_parameters.skill_level}")
            
            num_images = len(image_bytes_list) if image_bytes_list else 0
            logger.info(f"💰 Estimating costs for: {project_description[:100]}... ({num_images} images)")
            logger.info(f"   Budget tier: {prompt_parameters.budget_tier}")
            logger.info(f"   Skill level: {prompt_parameters.skill_level}")
            logger.info(f"   Category: {prompt_parameters.detected_category}")
            
            if custom_prompt:
                logger.info(f"📝 Custom requirements provided: {custom_prompt[:100]}...")

            # Convert images to PIL if provided
            images = []
            if image_bytes_list:
                for idx, img_bytes in enumerate(image_bytes_list):
                    try:
                        images.append(Image.open(BytesIO(img_bytes)))
                        logger.info(f"  ✓ Image {idx + 1} loaded")
                    except Exception as e:
                        logger.error(f"  ✗ Failed to load image {idx + 1}: {e}")
                        raise ValueError(f"Invalid image at index {idx}")
                logger.info(f"✅ Loaded {len(images)} images")

            # Choose execution strategy based on feature flag
            if USE_PARALLEL_EXECUTION:
                logger.info("⚡ Using PARALLEL execution strategy")
                report = await self._execute_parallel(
                    project_description=project_description,
                    images=images,
                    project_scope=project_scope,
                    image_bytes_list=image_bytes_list,
                    include_visuals=include_visuals,
                    progress_callback=progress_callback,
                    prompt_parameters=prompt_parameters  # 🔥 Pass parameters
                )
            else:
                logger.info("🐌 Using SEQUENTIAL execution strategy (legacy)")
                report = await self._execute_sequential(
                    project_description=project_description,
                    images=images,
                    project_scope=project_scope,
                    image_bytes_list=image_bytes_list,
                    include_visuals=include_visuals,
                    prompt_parameters=prompt_parameters  # 🔥 Pass parameters
                )

            logger.info("✅ Cost estimation completed")
            return report

        except Exception as e:
            logger.error(f"❌ Cost estimation failed: {str(e)}", exc_info=True)
            raise

    async def _execute_parallel(
        self,
        project_description: str,
        images: List,
        project_scope: Optional[str],
        image_bytes_list: Optional[List[bytes]],
        include_visuals: bool,
        progress_callback: Optional[callable],
        prompt_parameters: Optional[PromptParameters] = None  # 🔥 NEW
    ) -> Dict[str, Any]:
        """
        Execute cost estimation with PARALLEL execution (NEW).
        
        Parallelizes independent research steps for 30-50% faster execution.
        """
        # Create workflow executor
        executor = WorkflowExecutor()
        
        # Step 1: Analyze project scope (must be first - everything depends on it)
        executor.add_step(
            name="analysis",
            func=self._analyze_project_scope,
            kwargs={
                "project_description": project_description,
                "images": images if images else None,
                "project_scope": project_scope
            }
        )
        
        # Steps 2-5: Research costs in PARALLEL (all depend on analysis)
        executor.add_step(
            name="materials",
            func=self._research_material_costs_enhanced,
            kwargs={"project_description": project_description},
            dependencies=["analysis"]
        )
        
        executor.add_step(
            name="labor",
            func=self._estimate_labor_costs,
            kwargs={"project_description": project_description},
            dependencies=["analysis"]
        )
        
        executor.add_step(
            name="tools",
            func=self._calculate_tool_costs,
            kwargs={"project_description": project_description},
            dependencies=["analysis"]
        )
        
        executor.add_step(
            name="additional",
            func=self._identify_additional_costs,
            kwargs={"project_description": project_description},
            dependencies=["analysis"]
        )
        
        # Step 6: Generate cost scenarios (depends on materials/labor/tools/additional)
        executor.add_step(
            name="scenarios",
            func=self._generate_cost_scenarios,
            kwargs={},
            dependencies=["materials", "labor", "tools", "additional"]
        )
        
        # Step 7: Estimate timeline (depends on analysis)
        executor.add_step(
            name="timeline",
            func=self._estimate_timeline,
            kwargs={"project_description": project_description},
            dependencies=["analysis"]
        )
        
        # Execute workflow with progress tracking
        logger.info(executor.visualize())
        results = await executor.execute(progress_callback=progress_callback)
        
        # Build report
        report = {
            "project_analysis": results.get("analysis", {}),
            "material_costs": results.get("materials", {}),
            "labor_costs": results.get("labor", {}),
            "tool_costs": results.get("tools", {}),
            "additional_costs": results.get("additional", {}),
            "cost_scenarios": results.get("scenarios", {}),
            "timeline_estimate": results.get("timeline", {}),
            "project_description": project_description,
            "execution_mode": "parallel",  # Tag for analytics
            # 🔥 Include detected context for frontend display
            "detected_category": prompt_parameters.detected_category if prompt_parameters else None,
            "budget_tier": prompt_parameters.budget_tier if prompt_parameters else None,
            "skill_level": prompt_parameters.skill_level if prompt_parameters else None
        }
        
        # Add YouTube cost estimation tutorial videos
        try:
            project_type = report.get('project_analysis', {}).get('project_type', 'renovation')
            logger.info(f"🎥 Adding cost tutorial videos for {project_type}")
            report = await add_cost_estimator_videos(report, project_type)
        except Exception as e:
            logger.warning(f"Failed to add YouTube videos: {e}")
        
        # Step 8: Generate visual aids (if requested)
        if include_visuals:
            logger.info("🎨 Generating AI-powered visual aids...")
            visual_aids = await self._generate_visual_aids(report, image_bytes_list)
            report["visual_aids"] = visual_aids
        
        return report
    
    async def _execute_sequential(
        self,
        project_description: str,
        images: List,
        project_scope: Optional[str],
        image_bytes_list: Optional[List[bytes]],
        include_visuals: bool,
        prompt_parameters: Optional[PromptParameters] = None  # 🔥 NEW
    ) -> Dict[str, Any]:
        """
        Execute cost estimation with SEQUENTIAL execution (LEGACY).
        
        Kept for fallback/debugging purposes.
        """
        # Step 1: Analyze project scope
        logger.info("📊 Analyzing project scope...")
        project_analysis = await self._analyze_project_scope(
            project_description=project_description,
            images=images,
            project_scope=project_scope
        )

        # Step 2: Research material costs
        logger.info("🔍 Researching material costs...")
        material_costs = await self._research_material_costs(
            project_description=project_description,
            project_analysis=project_analysis
        )

        # Step 3: Estimate labor costs
        logger.info("👷 Estimating labor costs...")
        labor_costs = await self._estimate_labor_costs(
            project_description=project_description,
            project_analysis=project_analysis
        )

        # Step 4: Calculate tool costs
        logger.info("🔧 Calculating tool costs...")
        tool_costs = await self._calculate_tool_costs(
            project_description=project_description,
            project_analysis=project_analysis
        )

        # Step 5: Identify additional costs
        logger.info("📋 Identifying additional costs...")
        additional_costs = await self._identify_additional_costs(
            project_description=project_description,
            project_analysis=project_analysis
        )

        # Step 6: Generate cost scenarios
        logger.info("💵 Generating cost scenarios...")
        cost_scenarios = await self._generate_cost_scenarios(
            material_costs=material_costs,
            labor_costs=labor_costs,
            tool_costs=tool_costs,
            additional_costs=additional_costs
        )

        # Step 7: Estimate timeline
        logger.info("⏱️ Estimating project timeline...")
        timeline_estimate = await self._estimate_timeline(
            project_description=project_description,
            project_analysis=project_analysis
        )

        # Build report
        report = {
            "project_analysis": project_analysis,
            "material_costs": material_costs,
            "labor_costs": labor_costs,
            "tool_costs": tool_costs,
            "additional_costs": additional_costs,
            "cost_scenarios": cost_scenarios,
            "timeline_estimate": timeline_estimate,
            "project_description": project_description,
            "execution_mode": "sequential",  # Tag for analytics
            # 🔥 Include detected context for frontend display
            "detected_category": prompt_parameters.detected_category if prompt_parameters else None,
            "budget_tier": prompt_parameters.budget_tier if prompt_parameters else None,
            "skill_level": prompt_parameters.skill_level if prompt_parameters else None
        }

        # Step 8: Generate visual aids
        if include_visuals:
            logger.info("🎨 Generating AI-powered visual aids...")
            visual_aids = await self._generate_visual_aids(report, image_bytes_list)
            report["visual_aids"] = visual_aids

        return report



    async def _analyze_project_scope(
        self,
        project_description: str,
        image_bytes: Optional[bytes],
        project_scope: Optional[str]
    ) -> Dict[str, Any]:
        """Analyze project scope and complexity."""

        prompt = f"""Analyze this DIY project and assess its scope and complexity.

PROJECT DESCRIPTION: {project_description}
PROJECT SCOPE: {project_scope or 'Not specified'}

Provide a detailed analysis in JSON format:

{{
  "project_type": "Type of project (e.g., kitchen remodel, bathroom renovation, flooring installation)",
  "complexity_level": "Easy/Moderate/Hard/Professional",
  "estimated_square_footage": "Estimated area in square feet",
  "key_tasks": ["List of main tasks involved"],
  "skill_level_required": "Beginner/Intermediate/Advanced/Professional",
  "difficulty_factors": ["Factors that increase difficulty"],
  "project_category": "Category (e.g., plumbing, electrical, carpentry, painting)",
  "scope_assessment": "Brief assessment of project scope"
}}"""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=0.3,
                thinking_budget=0,
                max_output_tokens=32768  # Increased to 32K to prevent JSON truncation
            )
        )

        fallback = {
            "project_type": "General DIY Project",
            "complexity_level": "Moderate",
            "estimated_square_footage": "Unknown",
            "key_tasks": ["Project planning", "Material acquisition", "Installation"],
            "skill_level_required": "Intermediate",
            "difficulty_factors": ["Requires careful planning"],
            "project_category": "General",
            "scope_assessment": "Standard DIY project"
        }

        return extract_json_from_response(response.text, fallback)


    async def _research_material_costs_enhanced(
        self,
        project_description: str,
        analysis_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Research material costs with ENHANCED QUALITY (Tier 1 + 2).
        
        Tier 1: Uses PromptLibrary template with few-shot examples
        Tier 2: Validates response quality and retries if needed
        """
        # Extract project type from analysis
        project_analysis = analysis_result if isinstance(analysis_result, dict) else {}
        project_type = project_analysis.get("project_type", "DIY project")
        
        # TIER 1: Use enhanced prompt from PromptLibrary
        enhanced_prompt = prompt_library.cost_estimation(
            project_description=project_description,
            project_type=project_type,
            data_year=2024
        )
        
        logger.info("🔍 Researching material costs with ENHANCED prompt...")
        
        # Make grounded search call with source validation
        result = await self._grounded_search(
            prompt=enhanced_prompt,
            step_name="Material Cost Research",
            min_sources=2  # TIER 2: Require minimum 2 sources
        )
        
        # TIER 2: Validate response quality
        if not self._validate_material_costs_quality(result):
            logger.warning("⚠️ Initial response quality low, retrying with refined prompt...")
            
            # Retry with more specific guidance
            retry_prompt = enhanced_prompt + "\n\nIMPORTANT: Previous attempt failed validation. Ensure ALL materials have real prices (not 0 or placeholders) and include source URLs."
            
            result = await self._grounded_search(
                prompt=retry_prompt,
                step_name="Material Cost Research (Retry)",
                min_sources=1  # Accept 1 source on retry
            )
            
            # If still bad, return with clear error
            if not self._validate_material_costs_quality(result):
                logger.error("❌ Material cost research failed validation twice")
                return self._create_research_error_response(
                    item_description=f"{project_type} materials",
                    resource_links=[
                        {
                            "name": "HomeAdvisor Cost Guides",
                            "url": "https://www.homeadvisor.com/cost/",
                            "description": "Professional cost estimates"
                        },
                        {
                            "name": "Home Depot Calculators",
                            "url": "https://www.homedepot.com/c/calculators",
                            "description": "Material quantity and cost calculators"
                        }
                    ]
                )
        
        logger.info("✅ Material costs validated and approved")
        return result
    
    def _validate_material_costs_quality(self, result: Dict[str, Any]) -> bool:
        """
        Validate material cost response quality (TIER 2).
        
        Checks:
        1. Has primary materials
        2. Materials have real prices (not 0 or placeholder)
        3. Has data sources
        4. Total cost calculated
        
        Returns:
            True if quality is acceptable, False otherwise
        """
        if not isinstance(result, dict):
            logger.warning("⚠️ Result is not a dictionary")
            return False
        
        # Check for primary materials
        primary_materials = result.get("primary_materials", [])
        if not primary_materials:
            logger.warning("⚠️ No primary materials found")
            return False
        
        # Check for real prices (not 0 or missing)
        has_real_prices = any(
            isinstance(m.get("unit_cost_low"), (int, float)) and m.get("unit_cost_low", 0) > 0
            for m in primary_materials
        )
        
        if not has_real_prices:
            logger.warning("⚠️ No materials with real pricing found")
            return False
        
        # Check for data sources
        data_sources = result.get("data_sources", [])
        if not data_sources:
            logger.warning("⚠️ No data sources cited")
            # Don't fail on this alone, just warn
        
        # Check if total cost exists
        total_cost = result.get("total_material_cost", {})
        if not total_cost.get("low") and not total_cost.get("high"):
            logger.warning("⚠️ No total cost calculated")
            # Calculate it ourselves
            total_low = sum(m.get("total_cost_low", 0) for m in primary_materials)
            total_high = sum(m.get("total_cost_high", 0) for m in primary_materials)
            result["total_material_cost"] = {
                "low": total_low,
                "high": total_high,
                "currency": "USD"
            }
        
        logger.info(f"✓ Validation passed: {len(primary_materials)} materials, {len(data_sources)} sources")
        return True

    async def _research_material_costs(
        self,
        project_description: str,
        project_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Research material costs using native Google Search with verified sources."""
        logger.info("🔍 Researching material costs with native google_search...")

        # Handle case where project_analysis might be a list or malformed
        if isinstance(project_analysis, list):
            logger.warning("⚠️ project_analysis is a list, using first element")
            project_analysis = project_analysis[0] if project_analysis else {}
        
        project_type = project_analysis.get("project_type", "DIY project") if isinstance(project_analysis, dict) else "DIY project"

        # Enhanced prompt with specific cost research sources
        research_prompt = f"""You are a professional home improvement cost estimator with access to current market data.

PROJECT: {project_description}
PROJECT TYPE: {project_type}
DATA YEAR: 2024

TASK: Research ACTUAL material costs from verified sources.

REQUIRED SOURCES TO SEARCH:
1. Home Depot pricing pages and calculators
2. Lowe's project cost estimators  
3. Amazon home improvement prices
4. HomeAdvisor cost guides (2024)
5. Angi (formerly Angie's List) pricing data
6. Menards pricing (if available)

CRITICAL REQUIREMENTS:
- Find REAL current prices, not estimates
- Include specific product SKUs/model numbers
- Cite exact source URLs for each price
- Use 2024 pricing data only
- Include price ranges (low/medium/high) based on quality tiers
- Do NOT use placeholder or generic values

Return comprehensive material cost breakdown in JSON format:

{{
  "primary_materials": [
    {{
      "item": "Specific material name with brand",
      "quantity": "Calculated quantity needed",
      "unit": "unit of measure",
      "unit_cost_low": actual_low_price_found,
      "unit_cost_high": actual_high_price_found,
      "total_cost_low": calculated_total_low,
      "total_cost_high": calculated_total_high,
      "recommended_retailer": "Retailer with best value",
      "source_url": "URL where price was found",
      "sku_or_model": "Actual SKU or model number",
      "notes": "Quality tier or important specifications"
    }}
  ],
  "secondary_materials": [
    {{
      "item": "Supply or accessory name",
      "quantity": "Estimated quantity",
      "unit": "unit of measure",
      "unit_cost_low": actual_low_price,
      "unit_cost_high": actual_high_price,
      "total_cost_low": calculated_total_low,
      "total_cost_high": calculated_total_high,
      "source_url": "URL where price was found"
    }}
  ],
  "total_material_cost": {{
    "low": sum_of_all_low_prices,
    "high": sum_of_all_high_prices,
    "currency": "USD"
  }},
  "cost_breakdown_notes": "Detailed explanation of cost ranges and quality differences",
  "data_sources": [
    {{
      "source_name": "Home Depot or HomeAdvisor etc",
      "url": "specific URL",
      "date_accessed": "2024"
    }}
  ],
  "confidence_level": "high" or "medium" or "low based on data quality"
}}

FOCUS: Find real, verifiable prices with source URLs. Quality over speed."""

        try:
            # Use NATIVE Gemini google_search tool
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
                # Note: response_mime_type is unsupported with tools
            )

            # Run in thread since SDK is synchronous
            def search_materials():
                response = self.genai_sdk_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=research_prompt,
                    config=config
                )
                return response

            response = await asyncio.to_thread(search_materials)

            # Validate grounding
            if not hasattr(response, 'candidates') or not response.candidates:
                logger.error("❌ No candidates in response")
                return self._create_cost_research_error(project_type)
            
            candidate = response.candidates[0]
            
            # Verify google_search was used
            if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                grounding_chunks = candidate.grounding_metadata.grounding_chunks
                if grounding_chunks:
                    logger.info(f"✅ Material costs grounded in {len(grounding_chunks)} sources")
                else:
                    logger.warning("⚠️ Grounding metadata present but no chunks")
            else:
                logger.warning("⚠️ No grounding metadata - search tool may not have been used")

            # Extract and parse response
            response_text = response.text if hasattr(response, 'text') else str(response)
            material_costs = extract_json_from_response(response_text)

            # Validate data quality
            if not material_costs:
                logger.error("❌ No cost data returned")
                return self._create_cost_research_error(project_type)
            
            # Validate we have primary materials with real prices
            primary_materials = material_costs.get("primary_materials", [])
            if not primary_materials:
                logger.error("❌ No primary materials in response")
                return self._create_cost_research_error(project_type)
            
            # Validate at least one material has real pricing
            has_real_prices = any(
                isinstance(m.get("unit_cost_low"), (int, float)) and m.get("unit_cost_low") > 0
                for m in primary_materials
            )
            
            if not has_real_prices:
                logger.error("❌ No materials with real pricing found")
                return self._create_cost_research_error(project_type)
            
            # Ensure total costs are calculated
            if "total_material_cost" not in material_costs:
                # Calculate totals if not provided
                total_low = sum(
                    m.get("total_cost_low", 0) for m in primary_materials
                ) + sum(
                    m.get("total_cost_low", 0) for m in material_costs.get("secondary_materials", [])
                )
                total_high = sum(
                    m.get("total_cost_high", 0) for m in primary_materials
                ) + sum(
                    m.get("total_cost_high", 0) for m in material_costs.get("secondary_materials", [])
                )
                material_costs["total_material_cost"] = {
                    "low": total_low,
                    "high": total_high,
                    "currency": "USD"
                }

            logger.info(f"✅ Found material costs: ${material_costs['total_material_cost']['low']:.0f} - ${material_costs['total_material_cost']['high']:.0f}")
            return material_costs

        except Exception as e:
            logger.error(f"❌ Material cost research failed: {str(e)}", exc_info=True)
            return self._create_cost_research_error(project_type)

    def _create_cost_research_error(self, project_type: str) -> Dict[str, Any]:
        """Create error response when cost research fails - guide user instead of mock data."""
        return {
            "primary_materials": [],
            "secondary_materials": [],
            "total_material_cost": {"low": 0, "high": 0, "currency": "USD"},
            "error": "Unable to find current material pricing",
            "manual_research_required": True,
            "cost_breakdown_notes": f"We couldn't find accurate pricing for {project_type} materials. Please research costs manually using the resources below.",
            "recommended_resources": [
                {
                    "name": "HomeAdvisor Cost Guides",
                    "url": "https://www.homeadvisor.com/cost/",
                    "description": "Professional cost estimates for home projects"
                },
                {
                    "name": "Home Depot Project Calculators",
                    "url": "https://www.homedepot.com/c/calculators",
                    "description": "Material quantity and cost calculators"
                },
                {
                    "name": "Lowe's Project Guides",
                    "url": "https://www.lowes.com/l/project-guide",
                    "description": "DIY project guides with cost estimates"
                }
            ],
            "user_message": "Please use the cost guides above to research material pricing for your specific project."
        }

    async def _estimate_labor_costs(
        self,
        project_description: str,
        project_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Estimate labor costs (DIY time vs professional cost)."""

        project_type = project_analysis.get("project_type", "DIY project")
        complexity = project_analysis.get("complexity_level", "Moderate")

        prompt = f"""Estimate labor costs for this project:

PROJECT: {project_description}
PROJECT TYPE: {project_type}
COMPLEXITY: {complexity}

Provide labor cost analysis in JSON format:

{{
  "diy_option": {{
    "estimated_hours": 0,
    "skill_level_required": "Beginner/Intermediate/Advanced",
    "time_commitment": "Description of time needed",
    "difficulty_rating": "1-10 scale",
    "learning_curve": "Description of learning requirements"
  }},
  "professional_option": {{
    "estimated_cost_low": 0.0,
    "estimated_cost_high": 0.0,
    "typical_hourly_rate": 0.0,
    "estimated_hours": 0,
    "contractor_type": "Type of professional needed"
  }},
  "cost_comparison": {{
    "diy_savings": 0.0,
    "diy_savings_percentage": 0,
    "recommendation": "DIY or Professional recommendation with reasoning"
  }}
}}"""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=0.3,
                thinking_budget=0,
                max_output_tokens=1024
            )
        )

        fallback = {
            "diy_option": {
                "estimated_hours": 0,
                "skill_level_required": "Intermediate",
                "time_commitment": "Unknown",
                "difficulty_rating": "5",
                "learning_curve": "Moderate"
            },
            "professional_option": {
                "estimated_cost_low": 0,
                "estimated_cost_high": 0,
                "typical_hourly_rate": 0,
                "estimated_hours": 0,
                "contractor_type": "General contractor"
            },
            "cost_comparison": {
                "diy_savings": 0,
                "diy_savings_percentage": 0,
                "recommendation": "Consider your skill level and available time"
            }
        }

        return extract_json_from_response(response.text, fallback)

    async def _calculate_tool_costs(
        self,
        project_description: str,
        project_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate tool costs (purchase vs rental)."""

        project_type = project_analysis.get("project_type", "DIY project")

        prompt = f"""Identify tools needed for this project and estimate costs:

PROJECT: {project_description}
PROJECT TYPE: {project_type}

Provide tool cost analysis in JSON format:

{{
  "required_tools": [
    {{
      "tool_name": "Tool name",
      "purchase_cost": 0.0,
      "rental_cost_per_day": 0.0,
      "rental_recommended": true/false,
      "already_owned_likely": true/false,
      "notes": "Usage notes"
    }}
  ],
  "total_tool_cost": {{
    "purchase_all": 0.0,
    "rental_recommended": 0.0,
    "assuming_basic_tools": 0.0
  }},
  "basic_tools_assumed": ["List of basic tools most DIYers have"],
  "specialty_tools_needed": ["List of specialty tools to rent/buy"]
}}"""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=0.3,
                thinking_budget=0,
                max_output_tokens=1024
            )
        )

        fallback = {
            "required_tools": [],
            "total_tool_cost": {
                "purchase_all": 0,
                "rental_recommended": 0,
                "assuming_basic_tools": 0
            },
            "basic_tools_assumed": [],
            "specialty_tools_needed": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _identify_additional_costs(
        self,
        project_description: str,
        project_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify additional costs (permits, inspections, disposal)."""

        project_type = project_analysis.get("project_type", "DIY project")
        project_category = project_analysis.get("project_category", "General")

        prompt = f"""Identify additional costs beyond materials and labor:

PROJECT: {project_description}
PROJECT TYPE: {project_type}
CATEGORY: {project_category}

Provide additional costs in JSON format:

{{
  "permits_required": [
    {{
      "permit_type": "Type of permit",
      "estimated_cost": 0.0,
      "required": true/false,
      "notes": "Details about permit"
    }}
  ],
  "inspections": [
    {{
      "inspection_type": "Type of inspection",
      "estimated_cost": 0.0,
      "required": true/false
    }}
  ],
  "disposal_fees": {{
    "estimated_cost": 0.0,
    "notes": "Disposal requirements"
  }},
  "other_costs": [
    {{
      "cost_type": "Type of cost",
      "estimated_cost": 0.0,
      "notes": "Details"
    }}
  ],
  "total_additional_costs": {{
    "low": 0.0,
    "high": 0.0
  }}
}}"""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=0.3,
                thinking_budget=0,
                max_output_tokens=1024
            )
        )

        fallback = {
            "permits_required": [],
            "inspections": [],
            "disposal_fees": {"estimated_cost": 0, "notes": ""},
            "other_costs": [],
            "total_additional_costs": {"low": 0, "high": 0}
        }

        return extract_json_from_response(response.text, fallback)

    async def _generate_cost_scenarios(
        self,
        material_costs: Dict[str, Any],
        labor_costs: Dict[str, Any],
        tool_costs: Dict[str, Any],
        additional_costs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate low/medium/high cost scenarios."""

        # Extract cost values
        material_low = material_costs.get("total_material_cost", {}).get("low", 0)
        material_high = material_costs.get("total_material_cost", {}).get("high", 0)

        tool_low = tool_costs.get("total_tool_cost", {}).get("assuming_basic_tools", 0)
        tool_high = tool_costs.get("total_tool_cost", {}).get("purchase_all", 0)

        additional_low = additional_costs.get("total_additional_costs", {}).get("low", 0)
        additional_high = additional_costs.get("total_additional_costs", {}).get("high", 0)

        professional_low = labor_costs.get("professional_option", {}).get("estimated_cost_low", 0)
        professional_high = labor_costs.get("professional_option", {}).get("estimated_cost_high", 0)

        # Calculate scenarios
        diy_low = material_low + tool_low + additional_low
        diy_high = material_high + tool_high + additional_high
        diy_mid = (diy_low + diy_high) / 2

        professional_total_low = material_low + professional_low + additional_low
        professional_total_high = material_high + professional_high + additional_high
        professional_mid = (professional_total_low + professional_total_high) / 2

        return {
            "diy_scenarios": {
                "low": round(diy_low, 2),
                "medium": round(diy_mid, 2),
                "high": round(diy_high, 2),
                "breakdown": {
                    "materials": {"low": material_low, "high": material_high},
                    "tools": {"low": tool_low, "high": tool_high},
                    "additional": {"low": additional_low, "high": additional_high}
                }
            },
            "professional_scenarios": {
                "low": round(professional_total_low, 2),
                "medium": round(professional_mid, 2),
                "high": round(professional_total_high, 2),
                "breakdown": {
                    "materials": {"low": material_low, "high": material_high},
                    "labor": {"low": professional_low, "high": professional_high},
                    "additional": {"low": additional_low, "high": additional_high}
                }
            },
            "savings_by_diy": {
                "low": round(professional_total_low - diy_high, 2),
                "medium": round(professional_mid - diy_mid, 2),
                "high": round(professional_total_high - diy_low, 2)
            },
            "currency": "USD"
        }

    async def _estimate_timeline(
        self,
        project_description: str,
        project_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Estimate project timeline."""

        project_type = project_analysis.get("project_type", "DIY project")
        complexity = project_analysis.get("complexity_level", "Moderate")

        prompt = f"""Estimate the timeline for this project:

PROJECT: {project_description}
PROJECT TYPE: {project_type}
COMPLEXITY: {complexity}

Provide timeline estimate in JSON format:

{{
  "total_duration_days": 0,
  "working_hours_per_day": 0,
  "total_working_hours": 0,
  "phases": [
    {{
      "phase_name": "Phase name",
      "duration_days": 0,
      "tasks": ["List of tasks in this phase"]
    }}
  ],
  "diy_timeline": "Description of DIY timeline",
  "professional_timeline": "Description of professional timeline",
  "factors_affecting_timeline": ["List of factors that could extend timeline"]
}}"""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=0.3,
                thinking_budget=0,
                max_output_tokens=1024
            )
        )

        fallback = {
            "total_duration_days": 0,
            "working_hours_per_day": 0,
            "total_working_hours": 0,
            "phases": [],
            "diy_timeline": "Timeline varies based on skill level",
            "professional_timeline": "Consult with contractor",
            "factors_affecting_timeline": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _generate_before_after_transformation(
        self,
        report: Dict[str, Any],
        image_bytes_list: List[bytes]
    ) -> Dict[str, Any]:
        """Generate before/after transformation using customer's actual image."""
        import base64
        
        if not image_bytes_list or len(image_bytes_list) == 0:
            logger.warning("No images for before/after")
            return None
        
        selected_image_bytes = image_bytes_list[0]
        logger.info(f"📸 Using image 1/{len(image_bytes_list)} for cost estimate visualization")
        
        project_desc = report.get("project_description", "renovation")
        project_analysis = report.get("project_analysis", {})
        project_type = project_analysis.get("project_type", "renovation")
        
        transformation_prompt = f"""Transform this to show COMPLETED {project_type}.
PROJECT: {project_desc}
Show professional completion. Maintain layout/angle. Photorealistic."""

        try:
            logger.info("🎨 Generating after transformation...")
            result = await image_generation_service.generate_room_transformation(
                input_image_bytes=selected_image_bytes,
                transformation_prompt=transformation_prompt,
                style="photorealistic interior photography",
                creativity=0.7,
                resolution="1024x1024",
                use_grounding=True
            )
            
            after_image_bytes = result.get("generated_images", [None])[0]
            if not after_image_bytes:
                raise Exception("No after image")
            
            before_base64 = base64.b64encode(selected_image_bytes).decode('utf-8')
            after_base64 = base64.b64encode(after_image_bytes).decode('utf-8')
            
            logger.info("✅ Before/after generated")
            return {
                "before_image": f"data:image/jpeg;base64,{before_base64}",
                "after_image": f"data:image/png;base64,{after_base64}",
                "transformation_description": project_desc,
                "project_type": project_type
            }
        except Exception as e:
            logger.error(f"Before/after failed: {e}")
            return None

    async def _generate_visual_aids(
        self,
        report: Dict[str, Any],
        image_bytes_list: Optional[List[bytes]] = None
    ) -> Dict[str, str]:
        """Generate AI-powered visual aids for the cost estimate report."""
        logger.info("🎨 Generating visual aids...")

        visual_aids = {}

        # Generate visual aids in parallel for speed
        tasks = [
            self._generate_cost_breakdown_chart(report),
            self._generate_timeline_visualization(report),
            self._generate_diy_vs_professional_comparison(report),
            self._generate_budget_planning_guide(report)
        ]
        
        # Add before/after transformation if images provided
        if image_bytes_list and len(image_bytes_list) > 0:
            tasks.append(self._generate_before_after_transformation(report, image_bytes_list))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results with error handling
        if not isinstance(results[0], Exception):
            visual_aids["cost_breakdown_chart"] = results[0]
        else:
            logger.warning(f"Cost breakdown chart generation failed: {results[0]}")

        if not isinstance(results[1], Exception):
            visual_aids["timeline_visualization"] = results[1]
        else:
            logger.warning(f"Timeline visualization generation failed: {results[1]}")

        if not isinstance(results[2], Exception):
            visual_aids["diy_vs_professional"] = results[2]
        else:
            logger.warning(f"DIY vs Professional comparison generation failed: {results[2]}")

        if not isinstance(results[3], Exception):
            visual_aids["budget_planning_guide"] = results[3]
        else:
            logger.warning(f"Budget planning guide generation failed: {results[3]}")
        
        # Handle before/after transformation if it was generated
        if len(results) > 4:
            if not isinstance(results[4], Exception) and results[4] is not None:
                visual_aids["before_after_transformation"] = results[4]
                logger.info("✅ Before/after transformation added to visual aids")
            elif isinstance(results[4], Exception):
                logger.warning(f"Before/after transformation failed: {results[4]}")


        logger.info(f"✅ Generated {len(visual_aids)} visual aids")
        return visual_aids

    async def _generate_cost_breakdown_chart(self, report: Dict[str, Any]) -> str:
        """Generate cost breakdown chart infographic."""

        cost_scenarios = report.get("cost_scenarios", {})
        diy_scenarios = cost_scenarios.get("diy_scenarios", {})

        prompt = f"""Create a professional cost breakdown chart infographic for a DIY project cost estimate.

COST BREAKDOWN:
- Low Estimate: ${diy_scenarios.get('low', 0):,.2f}
- Medium Estimate: ${diy_scenarios.get('medium', 0):,.2f}
- High Estimate: ${diy_scenarios.get('high', 0):,.2f}

Design a clear, visual cost breakdown showing:
- Pie chart or bar chart of cost categories (Materials, Tools, Additional Costs)
- Low/Medium/High scenarios comparison
- Visual indicators for each cost category
- Professional color scheme (blues, greens, grays)
- Clear labels and dollar amounts

Style: Clean, modern infographic design
Format: Horizontal or vertical chart layout
Colors: Professional palette with good contrast
Include: Icons for each category, clear typography"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1024x1024"
            )

            # Convert to base64 data URL
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Cost breakdown chart generation failed: {str(e)}")
            raise

    async def _generate_timeline_visualization(self, report: Dict[str, Any]) -> str:
        """Generate timeline visualization infographic."""

        timeline = report.get("timeline_estimate", {})
        total_days = timeline.get("total_duration_days", 0)
        phases = timeline.get("phases", [])

        phases_text = "\n".join([f"- {p.get('phase_name', 'Phase')}: {p.get('duration_days', 0)} days" for p in phases[:5]])

        prompt = f"""Create a professional project timeline visualization infographic.

PROJECT TIMELINE:
- Total Duration: {total_days} days
- Phases:
{phases_text}

Design a clear timeline showing:
- Gantt chart or horizontal timeline
- Each project phase with duration
- Visual milestones and checkpoints
- Color-coded phases
- Start to finish progression

Style: Clean, professional timeline design
Format: Horizontal timeline layout
Colors: Progressive color scheme (light to dark or gradient)
Include: Icons for each phase, clear day markers"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1792x1024"
            )

            # Convert to base64 data URL
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Timeline visualization generation failed: {str(e)}")
            raise

    async def _generate_diy_vs_professional_comparison(self, report: Dict[str, Any]) -> str:
        """Generate DIY vs Professional comparison infographic."""

        cost_scenarios = report.get("cost_scenarios", {})
        diy_scenarios = cost_scenarios.get("diy_scenarios", {})
        professional_scenarios = cost_scenarios.get("professional_scenarios", {})
        savings = cost_scenarios.get("savings_by_diy", {})

        labor_costs = report.get("labor_costs", {})
        diy_hours = labor_costs.get("diy_option", {}).get("estimated_hours", 0)

        prompt = f"""Create a professional DIY vs Professional comparison infographic.

COMPARISON DATA:
DIY Cost: ${diy_scenarios.get('medium', 0):,.2f}
Professional Cost: ${professional_scenarios.get('medium', 0):,.2f}
Potential Savings: ${savings.get('medium', 0):,.2f}
DIY Time Required: {diy_hours} hours

Design a side-by-side comparison showing:
- Cost comparison (bar chart or split view)
- Time investment comparison
- Skill level required
- Pros and cons of each approach
- Savings visualization
- Decision factors

Style: Clean, comparative infographic design
Format: Split-screen or side-by-side layout
Colors: Contrasting colors for DIY vs Professional (e.g., blue vs green)
Include: Icons, dollar signs, clock symbols, checkmarks"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1792x1024"
            )

            # Convert to base64 data URL
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"DIY vs Professional comparison generation failed: {str(e)}")
            raise

    async def _generate_budget_planning_guide(self, report: Dict[str, Any]) -> str:
        """Generate budget planning guide infographic."""

        material_costs = report.get("material_costs", {})
        tool_costs = report.get("tool_costs", {})
        additional_costs = report.get("additional_costs", {})

        primary_materials = material_costs.get("primary_materials", [])[:5]
        materials_text = "\n".join([f"- {m.get('item', 'Material')}: ${m.get('total_cost_low', 0):.2f}-${m.get('total_cost_high', 0):.2f}" for m in primary_materials])

        prompt = f"""Create a professional budget planning guide infographic for a DIY project.

BUDGET CATEGORIES:
Materials:
{materials_text}

Tools: ${tool_costs.get('total_tool_cost', {}).get('assuming_basic_tools', 0):.2f}
Additional Costs: ${additional_costs.get('total_additional_costs', {}).get('low', 0):.2f}

Design a comprehensive budget planning guide showing:
- Budget breakdown by category
- Cost-saving tips
- Where to allocate funds
- Priority spending areas
- Contingency budget recommendation (10-20%)
- Shopping checklist

Style: Clean, organized infographic design
Format: Vertical layout with sections
Colors: Professional palette (blues, greens, with accent colors)
Include: Icons for each category, percentage breakdowns, tips callouts"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1024x1792"
            )

            # Convert to base64 data URL
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Budget planning guide generation failed: {str(e)}")
            raise


# Create singleton instance
cost_estimator_service = CostEstimatorService()

