"""
Buyer Report Service - Generate comprehensive product buyer reports

Creates detailed, visual buyer reports for home improvement products
using web research, product analysis, and structured formatting.
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from google.genai import types
from adk_config import get_gemini_client
from config import settings
from services.search_grounding_service import get_search_grounding_service
from services.image_generation_service import image_generation_service
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config

logger = logging.getLogger(__name__)


class BuyerReportService:
    """Generate comprehensive buyer reports for products."""
    
    def __init__(self):
        self.gemini_client = get_gemini_client()
        self.search_service = get_search_grounding_service(enabled=True)
        logger.info("✅ Buyer Report Service initialized")
    
    async def generate_buyer_report(
        self,
        product_url: str,
        user_preferences: Optional[str] = None,
        include_infographics: bool = True,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive buyer report for a product.

        Args:
            product_url: URL of the product to analyze
            user_preferences: Optional user preferences (e.g., "budget-friendly", "eco-friendly")
            include_infographics: Whether to generate AI-powered visual aids (default: True)
            progress_callback: Optional callback for streaming progress updates

        Returns:
            Structured buyer report with sections:
            - product_overview
            - design_aesthetics
            - installation_compatibility
            - performance_efficiency
            - durability_materials
            - certifications_compliance
            - warranty
            - user_feedback
            - comparison_alternatives
            - final_recommendation
            - visual_aids (if include_infographics=True)
        """
        logger.info(f"📊 Generating buyer report for: {product_url}")

        try:
            # Sanitize all text inputs to prevent UTF-8 encoding errors
            def sanitize_to_ascii(text: str) -> str:
                """Remove all non-ASCII characters to prevent UTF-8 API errors."""
                if not text:
                    return ""
                try:
                    return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
                except:
                    return str(text)
            
            product_url = sanitize_to_ascii(product_url)
            user_preferences = sanitize_to_ascii(user_preferences) if user_preferences else None
            
            # Step 1: Extract product information from URL
            if progress_callback:
                await progress_callback({
                    "phase": "product_info",
                    "status": "in_progress",
                    "message": "Extracting product information..."
                })
            
            product_info = await self._extract_product_info(product_url)
            
            if progress_callback:
                await progress_callback({
                    "phase": "product_info",
                    "status": "complete",
                    "data": product_info
                })

            # Step 2: Conduct web research for comprehensive information
            if progress_callback:
                await progress_callback({
                    "phase": "research",
                    "status": "in_progress",
                    "message": "Conducting product research..."
                })
            
            research_data = await self._conduct_product_research(
                product_name=product_info.get("name", ""),
                product_url=product_url,
                user_preferences=user_preferences
            )
            
            if progress_callback:
                await progress_callback({
                    "phase": "research",
                    "status": "complete",
                    "data": {"sources_count": len(research_data.get("sources", []))}
                })

            # Step 3: Generate structured buyer report
            if progress_callback:
                await progress_callback({
                    "phase": "synthesis",
                    "status": "in_progress",
                    "message": "Synthesizing buyer report..."
                })
            
            buyer_report = await self._synthesize_buyer_report(
                product_info=product_info,
                research_data=research_data,
                user_preferences=user_preferences
            )
            
            if progress_callback:
                await progress_callback({
                    "phase": "synthesis",
                    "status": "complete",
                    "data": {"sections": list(buyer_report.keys())}
                })

            # Step 4: Generate AI-powered infographics (image-first approach)
            if include_infographics:
                if progress_callback:
                    await progress_callback({
                        "phase": "visuals",
                        "status": "in_progress",
                        "message": "Generating AI-powered infographics..."
                    })
                
                logger.info("🎨 Generating AI-powered infographics...")
                visual_aids = await self._generate_report_infographics(
                    product_info=product_info,
                    buyer_report=buyer_report
                )
                buyer_report["visual_aids"] = visual_aids
                
                if progress_callback:
                    await progress_callback({
                        "phase": "visuals",
                        "status": "complete",
                        "data": visual_aids
                    })

            return buyer_report

        except Exception as e:
            logger.error(f"❌ Buyer report generation failed: {e}", exc_info=True)
            raise
    
    async def _extract_product_info(self, product_url: str) -> Dict[str, Any]:
        """Extract basic product information from URL using Gemini."""

        prompt = f"""Analyze this product URL and extract key information:

URL: {product_url}

Extract and provide in JSON format:

{{
  "name": "Full product name",
  "brand": "Brand name",
  "model": "Model number",
  "category": "Product category (e.g., faucet, paint, flooring)",
  "price_estimate": "Estimated price range",
  "retailer": "Retailer name (Home Depot, Lowe's, etc.)"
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

        # Extract JSON with fallback schema
        fallback = {
            "name": "Unknown Product",
            "brand": "Unknown",
            "model": "Unknown",
            "category": "home improvement",
            "price_estimate": "Unknown",
            "retailer": "Unknown"
        }

        # Debug: Log the raw response
        logger.debug(f"Product info response (first 300 chars): {response.text[:300]}")

        result = extract_json_from_response(response.text, fallback_schema=fallback)

        if result is None:
            logger.error(f"Failed to extract product info. Full response: {response.text}")
            return fallback

        logger.info(f"✅ Extracted product info: {result.get('name', 'Unknown')}")
        return result
    
    async def _conduct_product_research(
        self,
        product_name: str,
        product_url: str,
        user_preferences: Optional[str] = None
    ) -> Dict[str, Any]:
        """Conduct comprehensive web research on the product."""
        
        # Build search queries
        search_queries = [
            f"{product_name} review",
            f"{product_name} specifications features",
            f"{product_name} installation guide",
            f"{product_name} vs alternatives comparison",
            f"{product_name} warranty durability",
            f"{product_name} user ratings feedback"
        ]
        
        if user_preferences:
            search_queries.append(f"{product_name} {user_preferences}")
        
        # Use search grounding to gather comprehensive information
        research_prompt = f"""Conduct thorough research on this product:

Product: {product_name}
URL: {product_url}
User Preferences: {user_preferences or "None specified"}

Provide comprehensive information covering:
1. Design & Aesthetics
2. Installation & Compatibility
3. Performance & Efficiency
4. Durability & Materials
5. Certifications & Compliance
6. Warranty Information
7. User Feedback & Reviews
8. Comparison with Alternatives
9. Price & Value Analysis

Focus on factual, detailed information from reliable sources."""

        # Run search grounding in thread pool (it's synchronous)
        research_result = await asyncio.to_thread(
            self.search_service.ground_prompt_with_search,
            base_prompt=research_prompt,
            search_queries=search_queries[:5]  # Limit to 5 queries
        )

        return {
            "research_text": research_result.get("answer", ""),
            "sources": research_result.get("sources", [])
        }
    
    async def _synthesize_buyer_report(
        self,
        product_info: Dict[str, Any],
        research_data: Dict[str, Any],
        user_preferences: Optional[str] = None
    ) -> Dict[str, Any]:
        """Synthesize research into a structured buyer report."""
        
        synthesis_prompt = f"""Create a comprehensive buyer report for this product.

PRODUCT INFORMATION:
{product_info}

RESEARCH DATA:
{research_data.get('research_text', '')}

USER PREFERENCES:
{user_preferences or "None specified"}

Generate a detailed buyer report in JSON format. Return ONLY valid JSON, no markdown formatting.

{{
  "product_overview": {{
    "name": "{product_info.get('name', 'Unknown Product')}",
    "brand": "{product_info.get('brand', 'Unknown')}",
    "model": "{product_info.get('model', 'Unknown')}",
    "category": "{product_info.get('category', 'home improvement')}",
    "price_range": "{product_info.get('price_estimate', 'Unknown')}"
  }},
  "design_aesthetics": "Write 1 concise paragraph (3-4 sentences) about design, finish, and style.",
  "installation_compatibility": "Write 1 concise paragraph (3-4 sentences) about installation ease and compatibility.",
  "performance_efficiency": "Write 1 concise paragraph (3-4 sentences) about performance and efficiency.",
  "durability_materials": "Write 1 concise paragraph (3-4 sentences) about materials and durability.",
  "certifications_compliance": "Write 1 concise paragraph (2-3 sentences) about certifications.",
  "warranty": "Write 1 concise paragraph (2-3 sentences) about warranty coverage.",
  "user_feedback": "Write 1 concise paragraph (3-4 sentences) summarizing user reviews.",
  "comparison_alternatives": "Write 1 concise paragraph (3-4 sentences) comparing to alternatives.",
  "final_recommendation": "Write 1 concise paragraph (4-5 sentences) with final recommendation."
}}

IMPORTANT: Keep responses concise. Return ONLY the JSON object. Do not wrap it in markdown code blocks."""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=synthesis_prompt,
            config=build_generate_config(
                temperature=0.5,
                thinking_budget=settings.gemini_thinking_budget_medium,
                max_output_tokens=32768  # Increased to 32K to prevent JSON truncation
            )
        )

        # Extract JSON with fallback
        fallback = {
            "product_overview": {
                "name": product_info.get("name", "Unknown Product"),
                "brand": product_info.get("brand", "Unknown"),
                "model": product_info.get("model", "Unknown"),
                "category": product_info.get("category", "home improvement"),
                "price_range": product_info.get("price_estimate", "Unknown")
            },
            "design_aesthetics": "Design and aesthetic information is not available for this product.",
            "installation_compatibility": "Installation and compatibility information is not available for this product.",
            "performance_efficiency": "Performance and efficiency information is not available for this product.",
            "durability_materials": "Durability and materials information is not available for this product.",
            "certifications_compliance": "Certification and compliance information is not available for this product.",
            "warranty": "Warranty information is not available for this product.",
            "user_feedback": "User feedback and reviews are not available for this product.",
            "comparison_alternatives": "Product comparison information is not available.",
            "final_recommendation": "Unable to generate a recommendation at this time. Please check the product details manually."
        }

        # Debug: Log the synthesis response
        logger.debug(f"Synthesis response (first 500 chars): {response.text[:500]}")
        logger.debug(f"Synthesis response (last 200 chars): {response.text[-200:]}")
        logger.debug(f"Synthesis response length: {len(response.text)}")

        report_data = extract_json_from_response(response.text, fallback_schema=fallback)

        if report_data is None:
            logger.error(f"Failed to extract report data. Using fallback. Response: {response.text[:500]}")
            report_data = fallback

        # Log what we're returning
        logger.info(f"📊 Report sections: {list(report_data.keys())}")

        # Add sources from research
        if report_data:
            report_data["sources"] = research_data.get("sources", [])

        return report_data

    async def _generate_report_infographics(
        self,
        product_info: Dict[str, Any],
        buyer_report: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate AI-powered infographics for the buyer report.

        Creates visual aids to help customers visualize and understand:
        - Product comparison chart
        - Installation difficulty visualization
        - Feature highlights infographic

        Args:
            product_info: Product information dictionary
            buyer_report: Complete buyer report data

        Returns:
            Dictionary with infographic URLs (base64 or GCS URLs)
        """
        visual_aids = {}

        try:
            # Generate infographics in parallel for speed
            tasks = [
                self._generate_comparison_chart(product_info, buyer_report),
                self._generate_installation_diagram(product_info, buyer_report),
                self._generate_feature_highlights(product_info, buyer_report)
            ]

            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Process results
            if not isinstance(results[0], Exception):
                visual_aids["comparison_chart"] = results[0]
                logger.info("✅ Generated comparison chart")
            else:
                logger.warning(f"⚠️ Comparison chart generation failed: {results[0]}")

            if not isinstance(results[1], Exception):
                visual_aids["installation_diagram"] = results[1]
                logger.info("✅ Generated installation diagram")
            else:
                logger.warning(f"⚠️ Installation diagram generation failed: {results[1]}")

            if not isinstance(results[2], Exception):
                visual_aids["feature_highlights"] = results[2]
                logger.info("✅ Generated feature highlights")
            else:
                logger.warning(f"⚠️ Feature highlights generation failed: {results[2]}")

            logger.info(f"🎨 Generated {len(visual_aids)} infographics")

        except Exception as e:
            logger.error(f"❌ Infographic generation failed: {e}", exc_info=True)

        return visual_aids

    async def _generate_comparison_chart(
        self,
        product_info: Dict[str, Any],
        buyer_report: Dict[str, Any]
    ) -> str:
        """Generate a product comparison chart infographic."""
        product_name = product_info.get("name", "Product")
        comparison_text = buyer_report.get("comparison_alternatives", "")

        prompt = f"""Create a professional product comparison infographic for a buyer report.

PRODUCT: {product_name}
COMPARISON DATA: {comparison_text[:500]}

Design a clean, modern comparison chart showing:
- This product vs 2-3 main alternatives
- Key metrics: Price, Quality, Installation Ease, Durability
- Visual rating bars or icons
- Color-coded for easy reading (green=good, yellow=medium, red=poor)
- Professional typography and layout
- Home improvement/retail style

Style: Clean, modern, infographic design with icons and visual elements
Format: Horizontal comparison chart
Colors: Professional palette (blues, greens, grays)"""

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.6,
            resolution="1024x1024"
        )

        # Save and return URL
        if result.get("generated_images"):
            save_result = await image_generation_service.save_image(
                result["generated_images"][0],
                prefix="buyer_report_comparison"
            )
            return save_result.get("url", "")

        return ""

    async def _generate_installation_diagram(
        self,
        product_info: Dict[str, Any],
        buyer_report: Dict[str, Any]
    ) -> str:
        """Generate an installation difficulty visualization."""
        product_name = product_info.get("name", "Product")
        installation_text = buyer_report.get("installation_compatibility", "")

        prompt = f"""Create a professional installation difficulty infographic for a buyer report.

PRODUCT: {product_name}
INSTALLATION INFO: {installation_text[:500]}

Design a clear, visual installation guide showing:
- Difficulty level (Easy/Medium/Hard) with visual indicator
- Estimated time required
- Required tools (icons)
- Number of steps
- Skill level needed
- Professional vs DIY comparison

Style: Clean instructional diagram with icons and simple illustrations
Format: Vertical infographic layout
Colors: Professional palette with clear visual hierarchy
Include: Icons for tools, clock for time, difficulty meter"""

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.6,
            resolution="1024x1024"
        )

        # Save and return URL
        if result.get("generated_images"):
            save_result = await image_generation_service.save_image(
                result["generated_images"][0],
                prefix="buyer_report_installation"
            )
            return save_result.get("url", "")

        return ""

    async def _generate_feature_highlights(
        self,
        product_info: Dict[str, Any],
        buyer_report: Dict[str, Any]
    ) -> str:
        """Generate a feature highlights infographic."""
        product_name = product_info.get("name", "Product")
        design = buyer_report.get("design_aesthetics", "")
        performance = buyer_report.get("performance_efficiency", "")
        durability = buyer_report.get("durability_materials", "")

        prompt = f"""Create a professional product features infographic for a buyer report.

PRODUCT: {product_name}
DESIGN: {design[:200]}
PERFORMANCE: {performance[:200]}
DURABILITY: {durability[:200]}

Design a visually appealing feature highlights infographic showing:
- Top 5-6 key features with icons
- Visual representation of benefits
- Quality indicators (stars, checkmarks)
- Material/finish highlights
- Performance metrics
- Warranty/certification badges

Style: Modern product marketing infographic
Format: Grid or circular layout with feature icons
Colors: Professional, trust-building palette (blues, greens)
Include: Icons, badges, visual hierarchy"""

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.6,
            resolution="1024x1024"
        )

        # Save and return URL
        if result.get("generated_images"):
            save_result = await image_generation_service.save_image(
                result["generated_images"][0],
                prefix="buyer_report_features"
            )
            return save_result.get("url", "")

        return ""


# Singleton instance
_buyer_report_service: Optional[BuyerReportService] = None

def get_buyer_report_service() -> BuyerReportService:
    """Get or create the singleton buyer report service instance."""
    global _buyer_report_service
    
    if _buyer_report_service is None:
        _buyer_report_service = BuyerReportService()
    
    return _buyer_report_service


# Export singleton
buyer_report_service = get_buyer_report_service()

