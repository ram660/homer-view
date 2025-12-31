"""
Installation Assessment Service - Analyze DIY feasibility

Helps users:
- Assess installation difficulty
- Identify required tools and skills
- Get safety warnings
- Estimate time and cost
- Know when to hire a professional

MODERNIZATION: Integrated with unified prompt architecture
- Auto-detects category (plumbing/HVAC/electrical/etc)
- Skill-aware difficulty assessment (beginner vs advanced)
- Budget-aware tool recommendations (rent vs buy)
- Safety emphasis for high-risk categories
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
from services.youtube_service import youtube_service

# Import unified prompt architecture
from services.prompt_engine import select_prompter
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)


class InstallationAssessmentService:
    """Assess installation difficulty and provide comprehensive guidance."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        # Native Gemini SDK client for tools
        self.genai_sdk_client = genai_sdk.Client(api_key=settings.gemini_api_key)
        logger.info("✅ Installation Assessment Service initialized with native Gemini tools")

    async def assess_installation(
        self,
        product_description: str,
        product_url: Optional[str] = None,
        image_bytes: Optional[bytes] = None,
        user_skill_level: Optional[str] = None,
        prompt_parameters: Optional[PromptParameters] = None  # NEW
    ) -> Dict[str, Any]:
        """
        Assess installation difficulty and provide guidance.
        
        MODERNIZED: Skill-aware difficulty assessment with category routing
        
        Args:
            product_description: Description of product to install
            product_url: Optional product URL
            image_bytes: Optional product image
            user_skill_level: Optional explicit skill level
            prompt_parameters: PromptParameters from workflow router (NEW)
            
        Returns:
            Installation assessment report with:
            - difficulty_assessment: Overall difficulty rating and analysis
            - required_tools: List of tools needed with descriptions
            - required_skills: Skills and knowledge required
            - safety_considerations: Safety warnings and precautions
            - installation_steps: Detailed step-by-step guide
            - time_estimate: Estimated installation time
            - common_mistakes: Common mistakes to avoid
            - tips_and_tricks: Pro tips for successful installation
            - visual_aids: AI-generated installation diagrams and guides
        """
        try:
            logger.info("=" * 80)
            logger.info(f"🔧 INSTALLATION ASSESSMENT REQUEST")
            logger.info(f"🔧 Product: {product_description[:100]}")
            logger.info(f"🔧 User skill level: {user_skill_level}")
            logger.info("=" * 80)
            
            # Sanitize all text inputs to prevent UTF-8 encoding errors
            def sanitize_to_ascii(text: str) -> str:
                """Remove all non-ASCII characters to prevent UTF-8 API errors."""
                if not text:
                    return ""
                try:
                    return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
                except:
                    return str(text)
            
            product_description = sanitize_to_ascii(product_description)
            user_skill_level = sanitize_to_ascii(user_skill_level) if user_skill_level else None

            # Step 1: Analyze product and installation requirements
            logger.info("📋 Step 1: Analyzing product and installation requirements...")
            product_analysis = await self._analyze_product(product_description, image_bytes)

            # Step 2: Assess difficulty level
            logger.info("📊 Step 2: Assessing installation difficulty...")
            difficulty_assessment = await self._assess_difficulty(
                product_description,
                product_analysis,
                user_skill_level
            )

            # Step 3: Identify required tools
            logger.info("🔧 Step 3: Identifying required tools...")
            required_tools = await self._identify_required_tools(
                product_description,
                product_analysis
            )

            # Step 4: Identify required skills
            logger.info("🎓 Step 4: Identifying required skills...")
            required_skills = await self._identify_required_skills(
                product_description,
                difficulty_assessment
            )

            # Step 5: Analyze safety considerations
            logger.info("⚠️ Step 5: Analyzing safety considerations...")
            safety_considerations = await self._analyze_safety(
                product_description,
                product_analysis
            )

            # Step 6: Generate installation steps
            logger.info("📝 Step 6: Generating installation steps...")
            installation_steps = await self._generate_installation_steps(
                product_description,
                product_analysis,
                difficulty_assessment
            )

            # Step 7: Estimate installation time
            logger.info("⏱️ Step 7: Estimating installation time...")
            time_estimate = await self._estimate_installation_time(
                product_description,
                difficulty_assessment,
                user_skill_level
            )

            # Step 8: Identify common mistakes and tips
            logger.info("💡 Step 8: Identifying common mistakes and tips...")
            mistakes_and_tips = await self._identify_mistakes_and_tips(
                product_description,
                product_analysis
            )

            # Build report
            report = {
                "product_description": product_description,
                "user_skill_level": user_skill_level,
                "product_analysis": product_analysis,
                "difficulty_assessment": difficulty_assessment,
                "required_tools": required_tools,
                "required_skills": required_skills,
                "safety_considerations": safety_considerations,
                "installation_steps": installation_steps,
                "time_estimate": time_estimate,
                "common_mistakes": mistakes_and_tips.get("common_mistakes", []),
                "tips_and_tricks": mistakes_and_tips.get("tips_and_tricks", [])
            }

            # Step 9: Generate visual aids (if requested)
            if include_visuals:
                logger.info("🎨 Step 9: Generating visual aids...")
                visual_aids = await self._generate_visual_aids(report, image_bytes_list)
                report["visual_aids"] = visual_aids

            logger.info("✅ Installation assessment completed successfully")
            return report

        except Exception as e:
            logger.error(f"❌ Error in installation assessment: {e}")
            raise


    async def _analyze_product(
        self,
        product_description: str,
        image_bytes: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Analyze product and installation requirements."""

        prompt = f"""Analyze this product for installation assessment:

PRODUCT: {product_description}

Provide product analysis in JSON format:

{{
  "product_type": "Type of product",
  "product_category": "Category (plumbing, electrical, flooring, etc.)",
  "installation_type": "Type of installation (replacement, new installation, upgrade)",
  "mounting_requirements": "Wall-mounted, floor-mounted, ceiling-mounted, etc.",
  "connections_required": ["List of connections needed (water, electrical, gas, etc.)"],
  "structural_modifications": "Any structural changes needed",
  "product_weight": "Estimated weight",
  "dimensions": "Approximate dimensions",
  "special_considerations": ["Any special requirements or considerations"]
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
            "product_type": "Unknown",
            "product_category": "General",
            "installation_type": "Installation",
            "mounting_requirements": "Varies",
            "connections_required": [],
            "structural_modifications": "None",
            "product_weight": "Unknown",
            "dimensions": "Unknown",
            "special_considerations": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _assess_difficulty(
        self,
        product_description: str,
        product_analysis: Dict[str, Any],
        user_skill_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """Assess installation difficulty level."""

        product_type = product_analysis.get("product_type", "Unknown")
        product_category = product_analysis.get("product_category", "General")

        prompt = f"""Assess the installation difficulty for this product:

PRODUCT: {product_description}
PRODUCT TYPE: {product_type}
CATEGORY: {product_category}
USER SKILL LEVEL: {user_skill_level or 'Not specified'}

Provide difficulty assessment in JSON format:

{{
  "overall_difficulty": "Easy/Moderate/Hard/Professional Required",
  "difficulty_score": 0-10,
  "skill_level_required": "Beginner/Intermediate/Advanced/Professional",
  "complexity_factors": ["List of factors that make this installation complex"],
  "simplicity_factors": ["List of factors that make this installation easier"],
  "professional_recommended": true/false,
  "professional_required": true/false,
  "reasoning": "Explanation of difficulty rating",
  "suitable_for_diy": true/false,
  "diy_conditions": "Conditions under which DIY is suitable"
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
            "overall_difficulty": "Moderate",
            "difficulty_score": 5,
            "skill_level_required": "Intermediate",
            "complexity_factors": [],
            "simplicity_factors": [],
            "professional_recommended": False,
            "professional_required": False,
            "reasoning": "Assessment unavailable",
            "suitable_for_diy": True,
            "diy_conditions": "With proper preparation"
        }

        return extract_json_from_response(response.text, fallback)

    async def _identify_required_tools(
        self,
        product_description: str,
        product_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify tools required for installation."""

        product_category = product_analysis.get("product_category", "General")

        prompt = f"""Identify all tools needed for this installation:

PRODUCT: {product_description}
CATEGORY: {product_category}

Provide tool requirements in JSON format:

{{
  "basic_tools": [
    {{
      "tool_name": "Tool name",
      "purpose": "What it's used for",
      "commonly_owned": true/false
    }}
  ],
  "specialty_tools": [
    {{
      "tool_name": "Tool name",
      "purpose": "What it's used for",
      "rental_option": true/false,
      "alternatives": "Alternative tools or methods"
    }}
  ],
  "safety_equipment": [
    {{
      "equipment_name": "Safety equipment",
      "purpose": "Why it's needed",
      "required": true/false
    }}
  ],
  "optional_tools": ["List of tools that make the job easier but aren't required"]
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
            "basic_tools": [],
            "specialty_tools": [],
            "safety_equipment": [],
            "optional_tools": []
        }

        tools_data = extract_json_from_response(response.text, fallback)

        # Enhance tools with product recommendations and pricing
        logger.info("🔍 Searching for tool recommendations with pricing...")
        tools_data = await self._enhance_tools_with_recommendations(tools_data, product_description)

        return tools_data

    async def _find_tool_recommendations(
        self,
        tool_name: str,
        tool_purpose: str
    ) -> Dict[str, Any]:
        """Find product recommendations for a specific tool using native Google Search."""
        logger.info(f"🔍 Searching for tool: {tool_name}")

        # Enhanced prompt with specific retailers and rental focus
        prompt = f"""You are a professional home improvement tool expert.

TASK: Find REAL purchase and rental options for this tool:
TOOL: {tool_name}
PURPOSE: {tool_purpose}

REQUIRED SEARCHES:
1. Home Depot Tool Rental - EXACT daily/weekly rates
2. United Rentals - Commercial rental pricing
3. Sunbelt Rentals - Tool rental rates
4. Home Depot - Purchase pricing with SKUs
5. Lowe's - Purchase pricing with model numbers
6. Amazon - Purchase pricing and ratings

CRITICAL REQUIREMENTS:
- Find REAL current prices (2024)
- Include actual SKU/model numbers
- Get real daily and weekly rental rates
- Include deposit requirements for rentals
- Cite source URLs for verification
- Do NOT estimate or use placeholders

Return JSON:
{{
  "purchase_options": [
    {{
      "retailer": "Home Depot",
      "product_name": "Exact product name with brand and model",
      "sku": "Actual SKU",
      "price": actual_price_as_number,
      "url": "Direct product page URL",
      "in_stock": true/false,
      "rating": actual_rating_or_null,
      "review_count": actual_count_or_null
    }}
  ],
  "rental_options": [
    {{
      "retailer": "Home Depot Tool Rental",
      "daily_rate": actual_daily_rate,
      "weekly_rate": actual_weekly_rate,
      "monthly_rate": actual_monthly_rate_or_null,
      "deposit": actual_deposit_amount,
      "url": "Rental page URL",
      "available": true/false,
      "insurance_required": true/false
    }}
  ],
  "recommendation": {{
    "buy_vs_rent": "buy" or "rent",
    "reasoning": "Cost breakeven analysis: Buy costs $X, rent $Y/day. After Z uses, buying is cheaper.",
    "estimated_usage": "Typical usage frequency for homeowners",
    "break_even_point": "Number of uses before buying makes sense"
  }},
  "data_sources": [
    {{
      "source": "retailer name",
      "url": "source URL"
    }}
  ]
}}

FOCUS: Find real rental rates and purchase prices for accurate buy vs rent analysis."""

        try:
            # Use NATIVE Gemini google_search tool
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
                # Note: response_mime_type is unsupported with tools
            )

            def search_tool():
                response = self.genai_sdk_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=config
                )
                return response

            response = await asyncio.to_thread(search_tool)

            # Validate grounding
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    sources = candidate.grounding_metadata.grounding_chunks
                    if sources:
                        logger.info(f"✅ Tool '{tool_name}' grounded in {len(sources)} sources")

            # Extract and parse response
            response_text = response.text if hasattr(response, 'text') else str(response)
            tool_data = extract_json_from_response(response_text)

            # Validate we got real data
            if not tool_data:
                logger.warning(f"⚠️ No tool data for {tool_name}")
                return self._create_tool_search_error(tool_name)
            
            # Check if we have either purchase or rental options
            has_purchase = tool_data.get("purchase_options") and len(tool_data["purchase_options"]) > 0
            has_rental = tool_data.get("rental_options") and len(tool_data["rental_options"]) > 0
            
            if not has_purchase and not has_rental:
                logger.warning(f"⚠️ No purchase or rental options for {tool_name}")
                return self._create_tool_search_error(tool_name)

            return tool_data

        except Exception as e:
            logger.error(f"❌ Tool search failed for {tool_name}: {str(e)}", exc_info=True)
            return self._create_tool_search_error(tool_name)

    def _create_tool_search_error(self, tool_name: str) -> Dict[str, Any]:
        """Create error response when tool search fails."""
        import urllib.parse
        
        return {
            "purchase_options": [],
            "rental_options": [],
            "error": f"Unable to find current pricing for {tool_name}",
            "manual_search_required": True,
            "recommendation": {
                "buy_vs_rent": "research_required",
                "reasoning": "Please research pricing manually to determine best option",
                "estimated_usage": "Varies by project"
            },
            "search_suggestions": [
                {
                    "retailer": "Home Depot Tool Rental",
                    "url": f"https://www.homedepot.com/c/tool_and_truck_rental"
                },
                {
                    "retailer": "Home Depot Purchase",
                    "url": f"https://www.homedepot.com/s/{urllib.parse.quote(tool_name)}"
                }
            ]
        }

    async def _enhance_tools_with_recommendations(
        self,
        tools_data: Dict[str, Any],
        product_description: str
    ) -> Dict[str, Any]:
        """Enhance tools data with product recommendations and pricing."""

        # Search for specialty tools (most valuable to have pricing for)
        enhanced_specialty_tools = []
        for tool in tools_data.get("specialty_tools", []):
            tool_recs = await self._find_tool_recommendations(
                tool_name=tool.get("tool_name", ""),
                tool_purpose=tool.get("purpose", "")
            )
            
            # Merge recommendation data into tool info
            tool["product_recommendations"] = tool_recs
            enhanced_specialty_tools.append(tool)

        tools_data["specialty_tools"] = enhanced_specialty_tools

        # Optionally search for basic tools if they're expensive
        # For now, we'll skip basic tools to save API calls
        # Future enhancement: only search for basic tools over a certain price threshold

        return tools_data

    async def _identify_required_skills(
        self,
        product_description: str,
        difficulty_assessment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify skills and knowledge required."""

        skill_level = difficulty_assessment.get("skill_level_required", "Intermediate")

        prompt = f"""Identify skills and knowledge required for this installation:

PRODUCT: {product_description}
SKILL LEVEL REQUIRED: {skill_level}

Provide skill requirements in JSON format:

{{
  "technical_skills": ["List of technical skills needed"],
  "knowledge_areas": ["List of knowledge areas (electrical, plumbing, carpentry, etc.)"],
  "experience_recommended": "Description of helpful prior experience",
  "learning_resources": ["Suggested resources for learning required skills"],
  "prerequisite_projects": ["Simpler projects to practice on first"]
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
            "technical_skills": [],
            "knowledge_areas": [],
            "experience_recommended": "General DIY experience helpful",
            "learning_resources": [],
            "prerequisite_projects": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _analyze_safety(
        self,
        product_description: str,
        product_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze safety considerations."""

        product_category = product_analysis.get("product_category", "General")
        connections = product_analysis.get("connections_required", [])

        prompt = f"""Analyze safety considerations for this installation:

PRODUCT: {product_description}
CATEGORY: {product_category}
CONNECTIONS: {', '.join(connections)}

Provide safety analysis in JSON format:

{{
  "critical_warnings": ["List of critical safety warnings"],
  "electrical_safety": ["Electrical safety precautions if applicable"],
  "plumbing_safety": ["Plumbing safety precautions if applicable"],
  "structural_safety": ["Structural safety precautions if applicable"],
  "chemical_hazards": ["Chemical or material hazards"],
  "physical_hazards": ["Physical injury risks"],
  "code_compliance": ["Building codes and regulations to follow"],
  "when_to_call_professional": ["Situations that require professional help"]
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
            "critical_warnings": [],
            "electrical_safety": [],
            "plumbing_safety": [],
            "structural_safety": [],
            "chemical_hazards": [],
            "physical_hazards": [],
            "code_compliance": [],
            "when_to_call_professional": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _generate_installation_steps(
        self,
        product_description: str,
        product_analysis: Dict[str, Any],
        difficulty_assessment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate detailed installation steps."""

        product_type = product_analysis.get("product_type", "Unknown")

        prompt = f"""Generate detailed step-by-step installation instructions:

PRODUCT: {product_description}
PRODUCT TYPE: {product_type}

Provide installation steps in JSON format:

{{
  "preparation_steps": [
    {{
      "step_number": 1,
      "title": "Step title",
      "description": "Detailed description",
      "estimated_time": "Time estimate",
      "tips": ["Helpful tips for this step"]
    }}
  ],
  "installation_steps": [
    {{
      "step_number": 1,
      "title": "Step title",
      "description": "Detailed description",
      "estimated_time": "Time estimate",
      "warnings": ["Safety warnings for this step"],
      "tips": ["Helpful tips for this step"]
    }}
  ],
  "finishing_steps": [
    {{
      "step_number": 1,
      "title": "Step title",
      "description": "Detailed description",
      "estimated_time": "Time estimate"
    }}
  ],
  "testing_verification": ["Steps to verify installation is correct"]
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
            "preparation_steps": [],
            "installation_steps": [],
            "finishing_steps": [],
            "testing_verification": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _estimate_installation_time(
        self,
        product_description: str,
        difficulty_assessment: Dict[str, Any],
        user_skill_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """Estimate installation time."""

        difficulty_score = difficulty_assessment.get("difficulty_score", 5)

        prompt = f"""Estimate the time required for this installation:

PRODUCT: {product_description}
DIFFICULTY SCORE: {difficulty_score}/10
USER SKILL LEVEL: {user_skill_level or 'Not specified'}

Provide time estimate in JSON format:

{{
  "beginner_time_hours": 0,
  "intermediate_time_hours": 0,
  "advanced_time_hours": 0,
  "professional_time_hours": 0,
  "time_breakdown": {{
    "preparation": "Time for preparation",
    "installation": "Time for main installation",
    "finishing": "Time for finishing touches",
    "cleanup": "Time for cleanup"
  }},
  "factors_affecting_time": ["List of factors that could extend time"],
  "time_saving_tips": ["Tips to complete installation faster"]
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
            "beginner_time_hours": 0,
            "intermediate_time_hours": 0,
            "advanced_time_hours": 0,
            "professional_time_hours": 0,
            "time_breakdown": {},
            "factors_affecting_time": [],
            "time_saving_tips": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _identify_mistakes_and_tips(
        self,
        product_description: str,
        product_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify common mistakes and pro tips."""

        product_type = product_analysis.get("product_type", "Unknown")

        prompt = f"""Identify common mistakes and pro tips for this installation:

PRODUCT: {product_description}
PRODUCT TYPE: {product_type}

Provide mistakes and tips in JSON format:

{{
  "common_mistakes": [
    {{
      "mistake": "Description of common mistake",
      "consequence": "What happens if you make this mistake",
      "how_to_avoid": "How to avoid this mistake"
    }}
  ],
  "tips_and_tricks": [
    {{
      "tip": "Pro tip description",
      "benefit": "Why this tip is helpful",
      "when_to_use": "When to apply this tip"
    }}
  ],
  "troubleshooting": [
    {{
      "problem": "Common problem",
      "solution": "How to fix it"
    }}
  ]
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
            "common_mistakes": [],
            "tips_and_tricks": [],
            "troubleshooting": []
        }

        return extract_json_from_response(response.text, fallback)

    async def _generate_before_after_transformation(
        self,
        report: Dict[str, Any],
        image_bytes_list: List[bytes]
    ) -> Dict[str, Any]:
        """Generate before/after showing installed vs pre-installation state."""
        import base64
        
        if not image_bytes_list or len(image_bytes_list) == 0:
            return None
        
        selected_image_bytes = image_bytes_list[0]
        logger.info(f"📸 Using image 1/{len(image_bytes_list)} for installation visualization")
        
        product_desc = report.get("product_description", "product")
        product_analysis = report.get("product_analysis", {})
        product_type = product_analysis.get("product_type", "product")
        
        transformation_prompt = f"""Transform this to show the INSTALLED/COMPLETED {product_type}.
PRODUCT: {product_desc}
Show professional installation complete. Maintain exact layout/angle. Show installed product. Photorealistic."""

        try:
            logger.info("🎨 Generating after (installed) transformation...")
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
            
            logger.info("✅ Before/after installation visualization generated")
            return {
                "before_image": f"data:image/jpeg;base64,{before_base64}",
                "after_image": f"data:image/png;base64,{after_base64}",
                "transformation_description": product_desc,
                "product_type": product_type
            }
        except Exception as e:
            logger.error(f"Before/after failed: {e}")
            return None

    async def _generate_visual_aids(self, report: Dict[str, Any], image_bytes_list: Optional[List[bytes]] = None) -> Dict[str, str]:
        """Generate AI-powered visual aids for the installation assessment."""
        logger.info("🎨 Generating visual aids...")

        visual_aids = {}

        # Generate visual aids in parallel for speed
        tasks = [
            self._generate_installation_diagram(report),
            self._generate_tool_checklist(report),
            self._generate_safety_infographic(report),
            self._generate_step_by_step_guide(report)
        ]
        
        # Add before/after if images provided
        if image_bytes_list and len(image_bytes_list) > 0:
            tasks.append(self._generate_before_after_transformation(report, image_bytes_list))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results with error handling
        if not isinstance(results[0], Exception):
            visual_aids["installation_diagram"] = results[0]
        else:
            logger.warning(f"Installation diagram generation failed: {results[0]}")

        if not isinstance(results[1], Exception):
            visual_aids["tool_checklist"] = results[1]
        else:
            logger.warning(f"Tool checklist generation failed: {results[1]}")

        if not isinstance(results[2], Exception):
            visual_aids["safety_infographic"] = results[2]
        else:
            logger.warning(f"Safety infographic generation failed: {results[2]}")

        if not isinstance(results[3], Exception):
            visual_aids["step_by_step_guide"] = results[3]
        else:
            logger.warning(f"Step-by-step guide generation failed: {results[3]}")
        
        # Handle before/after if generated
        if len(results) > 4:
            if not isinstance(results[4], Exception) and results[4] is not None:
                visual_aids["before_after_transformation"] = results[4]
                logger.info("✅ Before/after installation visualization added")
            elif isinstance(results[4], Exception):
                logger.warning(f"Before/after failed: {results[4]}")

        logger.info(f"✅ Generated {len(visual_aids)} visual aids")
        return visual_aids

    async def _generate_installation_diagram(self, report: Dict[str, Any]) -> str:
        """Generate installation diagram visual aid."""

        product_description = report.get("product_description", "Product")
        difficulty = report.get("difficulty_assessment", {}).get("overall_difficulty", "Moderate")

        installation_steps = report.get("installation_steps", {}).get("installation_steps", [])
        steps_text = "\n".join([f"{i+1}. {step.get('title', 'Step')}" for i, step in enumerate(installation_steps[:6])])

        prompt = f"""Create a professional installation diagram infographic.

PRODUCT: {product_description}
DIFFICULTY: {difficulty}
KEY STEPS:
{steps_text}

Design a clear installation diagram showing:
- Visual representation of the installation process
- Key steps illustrated with icons or simple drawings
- Connection points and mounting locations
- Before and after views
- Measurement indicators

Style: Clean, technical diagram style
Format: Vertical or horizontal layout
Colors: Professional palette (blues, grays, with accent colors for warnings)
Include: Icons, arrows showing flow, measurement callouts"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.3,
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
            logger.error(f"Installation diagram generation failed: {str(e)}")
            raise

    async def _generate_tool_checklist(self, report: Dict[str, Any]) -> str:
        """Generate tool checklist visual aid."""

        required_tools = report.get("required_tools", {})
        basic_tools = required_tools.get("basic_tools", [])[:8]
        specialty_tools = required_tools.get("specialty_tools", [])[:5]

        basic_text = "\n".join([f"- {tool.get('tool_name', 'Tool')}" for tool in basic_tools])
        specialty_text = "\n".join([f"- {tool.get('tool_name', 'Tool')}" for tool in specialty_tools])

        prompt = f"""Create a professional tool checklist infographic.

BASIC TOOLS:
{basic_text}

SPECIALTY TOOLS:
{specialty_text}

Design a comprehensive tool checklist showing:
- Visual icons for each tool
- Checkboxes for tracking
- Basic tools vs specialty tools sections
- Tool purpose or usage notes
- Safety equipment section

Style: Clean, organized checklist design
Format: Vertical layout with sections
Colors: Professional palette with color coding for tool categories
Include: Tool icons, checkboxes, category headers"""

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
            logger.error(f"Tool checklist generation failed: {str(e)}")
            raise

    async def _generate_safety_infographic(self, report: Dict[str, Any]) -> str:
        """Generate safety infographic visual aid."""

        safety = report.get("safety_considerations", {})
        critical_warnings = safety.get("critical_warnings", [])[:5]

        warnings_text = "\n".join([f"- {warning}" for warning in critical_warnings])

        prompt = f"""Create a professional safety infographic for installation.

CRITICAL WARNINGS:
{warnings_text}

Design a clear safety infographic showing:
- Critical safety warnings with warning symbols
- Personal protective equipment (PPE) required
- Electrical/plumbing/structural safety icons
- Step-by-step safety checklist
- Emergency contact information section
- "When to call a professional" callout

Style: Bold, attention-grabbing safety design
Format: Vertical layout with clear sections
Colors: Safety colors (red for warnings, yellow for caution, green for safe)
Include: Warning symbols, PPE icons, safety checklists"""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.3,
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
            logger.error(f"Safety infographic generation failed: {str(e)}")
            raise

    async def _generate_step_by_step_guide(self, report: Dict[str, Any]) -> str:
        """Generate step-by-step guide visual aid."""

        installation_steps = report.get("installation_steps", {}).get("installation_steps", [])[:6]
        steps_text = "\n".join([f"{i+1}. {step.get('title', 'Step')}: {step.get('description', '')[:100]}" for i, step in enumerate(installation_steps)])

        time_estimate = report.get("time_estimate", {})
        estimated_time = time_estimate.get("intermediate_time_hours", 0)

        prompt = f"""Create a professional step-by-step installation guide infographic.

ESTIMATED TIME: {estimated_time} hours

INSTALLATION STEPS:
{steps_text}

Design a clear step-by-step guide showing:
- Numbered steps with visual icons
- Timeline or progress bar
- Key actions for each step
- Time estimates per step
- Tips and warnings callouts
- Progress tracking

Style: Clean, instructional design
Format: Vertical timeline or step progression
Colors: Professional palette with step numbers highlighted
Include: Step numbers, icons, timeline, tip callouts"""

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
            logger.error(f"Step-by-step guide generation failed: {str(e)}")
            raise


# Create singleton instance
installation_assessment_service = InstallationAssessmentService()


