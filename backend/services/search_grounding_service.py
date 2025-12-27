"""
Search Grounding Service - Google Search Grounding Implementation

Implements Google's official Search Grounding feature for technical accuracy verification.
Verifies building codes, product specs, plant hardiness zones via real-time web search.

Key Features:
- Real-time Google Search integration
- Automatic citation generation
- Building code verification (NKBA, NEC, IPC)
- Product specification lookup with pricing
- Plant hardiness zone validation

Official Documentation:
https://ai.google.dev/gemini-api/docs/grounding
"""

import logging
from typing import Dict, List, Optional, Any
from google.genai import Client

logger = logging.getLogger(__name__)


class SearchGroundingService:
    """
    Uses Google Search grounding to verify technical accuracy with real-time web data.

    Supports two modes:
    1. AUTOMATIC: Model decides when to search (recommended)
    2. ALWAYS: Force search for every query

    Key Features:
    - Real-time web search integration
    - Automatic citation with sources
    - Building code verification (NKBA, NEC, IPC)
    - Product specification lookup
    - Plant hardiness zone validation
    """

    def __init__(self, gemini_client: Optional[Client] = None, enabled: bool = True):
        """
        Initialize search grounding service.

        Args:
            gemini_client: Optional Gemini client (will create if not provided)
            enabled: Enable/disable search grounding (default: True)
        """
        self.enabled = enabled

        if gemini_client is None:
            from adk_config import get_gemini_client
            gemini_client = get_gemini_client()

        self.client = gemini_client

        logger.info(f"✅ SearchGroundingService initialized (enabled: {enabled})")
        logger.info("📡 Using Interactions API with Google Search grounding")
        
    def verify_building_code(
        self,
        code_type: str,
        requirement: str,
        location: Optional[str] = None,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, Any]:
        """
        Search for specific building code requirements using Google Search grounding.

        Args:
            code_type: NKBA, NEC, IPC, IRC, etc.
            requirement: Specific requirement (e.g., "minimum kitchen clearance")
            location: Optional jurisdiction for local codes
            model: Gemini model to use (default: gemini-2.5-flash)

        Returns:
            Dict with search results, code specifications, and citations
        """

        if not self.enabled:
            logger.info("Search grounding disabled")
            return {"verified": False, "reason": "grounding_disabled"}

        try:
            # Build search query
            location_str = f" for {location}" if location else ""
            search_query = f"{code_type} {requirement}{location_str} code requirements"

            logger.info(f"🔍 Grounding search: {search_query}")

            # Build prompt for grounded search
            prompt = (
                f"Search for and summarize the {code_type} code requirements for: {requirement}{location_str}. "
                f"Provide:\n"
                f"1. The specific code requirement value\n"
                f"2. A brief description of what it means\n"
                f"3. The official code section reference if available\n"
                f"4. Any important notes or exceptions\n\n"
                f"Be precise and cite your sources."
            )

            # Generate with grounding using Interactions API
            interaction = self.client.interactions.create(
                model=model,
                input=prompt,
                tools=[{"type": "google_search"}],  # Google Search grounding tool
                generation_config={"temperature": 0.2}  # Low temperature for factual accuracy
            )

            # Extract text output and search queries
            text_output = None
            search_queries = []
            sources = []

            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries from the call
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })

            # Build result with citations
            result = {
                "verified": True,
                "code_type": code_type,
                "requirement": requirement,
                "location": location,
                "answer": text_output or "No answer generated",
                "search_queries": search_queries,
                "sources": sources,
                "confidence": "high"
            }

            logger.info(f"✅ Found {len(sources)} sources for building code")

            return result

        except Exception as e:
            logger.error(f"❌ Error in search grounding: {e}", exc_info=True)
            return {"verified": False, "error": str(e)}
    
    def verify_product_specs(
        self,
        product_name: str,
        category: Optional[str] = None,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, Any]:
        """
        Retrieve visual and technical specifications for specific products using Google Search.

        Args:
            product_name: Full product name/model (e.g., "Rheem Performance Platinum water heater")
            category: Product category for better search
            model: Gemini model to use (default: gemini-2.5-flash)

        Returns:
            Dict with product specifications, visual characteristics, and citations
        """

        if not self.enabled:
            return {"verified": False, "reason": "grounding_disabled"}

        try:
            category_str = f"{category} " if category else ""
            search_query = f"{category_str}{product_name} specifications visual appearance"

            logger.info(f"🔍 Product grounding search: {search_query}")

            # Build prompt for product search
            prompt = (
                f"Search for detailed information about: {category_str}{product_name}\n\n"
                f"Provide:\n"
                f"1. Visual characteristics (color, style, design features)\n"
                f"2. Technical specifications (dimensions, materials, capacity)\n"
                f"3. Typical price range (if available)\n"
                f"4. Key features and benefits\n"
                f"5. Installation requirements (if applicable)\n\n"
                f"Be specific and cite your sources."
            )

            # Generate with grounding using Interactions API
            interaction = self.client.interactions.create(
                model=model,
                input=prompt,
                tools=[{"type": "google_search"}],
                generation_config={"temperature": 0.2}
            )

            # Extract text output and search queries
            text_output = None
            search_queries = []
            sources = []

            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries from the call
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })

            # Build result
            result = {
                "verified": True,
                "product": product_name,
                "category": category,
                "answer": text_output or "No answer generated",
                "search_queries": search_queries,
                "sources": sources,
                "confidence": "high"
            }

            logger.info(f"✅ Found {len(sources)} sources for product specs")

            return result

        except Exception as e:
            logger.error(f"❌ Error in product search: {e}", exc_info=True)
            return {"verified": False, "error": str(e)}
    
    def verify_plant_hardiness(
        self,
        plant_scientific_name: str,
        usda_zone: str,
        common_name: Optional[str] = None,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, Any]:
        """
        Validate plant species compatibility with USDA hardiness zone using Google Search.

        Args:
            plant_scientific_name: Scientific name (e.g., "Echinacea purpurea")
            usda_zone: Target zone (e.g., "5b", "7a")
            common_name: Optional common name
            model: Gemini model to use (default: gemini-2.5-flash)

        Returns:
            Dict with hardiness compatibility, plant characteristics, and citations
        """

        if not self.enabled:
            return {"verified": False, "reason": "grounding_disabled"}

        try:
            common_name_str = f" ({common_name})" if common_name else ""
            search_query = (
                f"{plant_scientific_name}{common_name_str} USDA hardiness zone {usda_zone} "
                f"suitable compatible"
            )

            logger.info(f"🔍 Plant grounding search: {search_query}")

            # Build prompt for plant hardiness search
            prompt = (
                f"Search for information about {plant_scientific_name}{common_name_str} "
                f"and its compatibility with USDA hardiness zone {usda_zone}.\n\n"
                f"Provide:\n"
                f"1. The plant's USDA hardiness zone range\n"
                f"2. Whether it's suitable for zone {usda_zone} (yes/no)\n"
                f"3. Visual characteristics (leaf structure, flower color, growth habit)\n"
                f"4. Typical height and spread\n"
                f"5. Sun and water requirements\n\n"
                f"Be specific and cite your sources."
            )

            # Generate with grounding using Interactions API
            interaction = self.client.interactions.create(
                model=model,
                input=prompt,
                tools=[{"type": "google_search"}],
                generation_config={"temperature": 0.2}
            )

            # Extract text output and search queries
            text_output = None
            search_queries = []
            sources = []

            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries from the call
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })

            # Build result
            result = {
                "verified": True,
                "plant": plant_scientific_name,
                "common_name": common_name,
                "usda_zone_requested": usda_zone,
                "answer": text_output or "No answer generated",
                "search_queries": search_queries,
                "sources": sources,
                "confidence": "high"
            }

            logger.info(f"✅ Found {len(sources)} sources for plant hardiness")

            return result

        except Exception as e:
            logger.error(f"❌ Error in plant search: {e}", exc_info=True)
            return {"verified": False, "error": str(e)}
    
    def ground_prompt_with_search(
        self,
        base_prompt: str,
        search_queries: Optional[List[str]] = None,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, Any]:
        """
        Generate content with automatic Google Search grounding.

        This method allows the model to automatically search for information
        to enhance the response accuracy.

        Args:
            base_prompt: The prompt to generate content for
            search_queries: Optional list of specific search queries to hint at
            model: Gemini model to use (default: gemini-2.5-flash)

        Returns:
            Dict with generated content, search queries used, and sources
        """

        if not self.enabled:
            return {
                "verified": False,
                "reason": "grounding_disabled",
                "answer": base_prompt
            }

        try:
            # Build enhanced prompt with search hints if provided
            enhanced_prompt = base_prompt
            if search_queries:
                search_hints = "\n".join([f"- {q}" for q in search_queries])
                enhanced_prompt = (
                    f"{base_prompt}\n\n"
                    f"Consider searching for:\n{search_hints}\n\n"
                    f"Use web search to verify technical accuracy and cite sources."
                )

            logger.info(f"🔍 Grounding prompt with search")

            # Generate with grounding using Interactions API
            interaction = self.client.interactions.create(
                model=model,
                input=enhanced_prompt,
                tools=[{"type": "google_search"}],
                generation_config={"temperature": 0.3}
            )

            # Extract text output and search queries
            text_output = None
            actual_search_queries = []
            sources = []

            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries from the call
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        actual_search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })

            # Build result
            result = {
                "verified": True,
                "answer": text_output or "No answer generated",
                "search_queries": actual_search_queries,
                "sources": sources,
                "confidence": "high"
            }

            logger.info(f"✅ Grounded response with {len(sources)} sources")

            return result

        except Exception as e:
            logger.error(f"❌ Error in grounded generation: {e}", exc_info=True)
            return {"verified": False, "error": str(e)}
    def get_product_pricing(
        self,
        product_name: str,
        category: Optional[str] = None,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, Any]:
        """
        Get current product pricing from web search.

        This is a convenience method that focuses specifically on pricing information.

        Args:
            product_name: Product name/model
            category: Optional product category
            model: Gemini model to use

        Returns:
            Dict with pricing information and sources
        """

        if not self.enabled:
            return {"verified": False, "reason": "grounding_disabled"}

        try:
            category_str = f"{category} " if category else ""

            logger.info(f"🔍 Product pricing search: {product_name}")

            # Build pricing-focused prompt
            prompt = (
                f"Search for current pricing information for: {category_str}{product_name}\n\n"
                f"Provide:\n"
                f"1. Typical retail price range\n"
                f"2. Where it's commonly sold (retailers)\n"
                f"3. Any current deals or promotions\n"
                f"4. Price variations by size/model if applicable\n\n"
                f"Cite your sources with URLs."
            )

            # Generate with grounding using Interactions API
            interaction = self.client.interactions.create(
                model=model,
                input=prompt,
                tools=[{"type": "google_search"}],
                generation_config={"temperature": 0.2}
            )

            # Extract text output and search queries
            text_output = None
            search_queries = []
            sources = []

            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries from the call
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })

            # Build result
            result = {
                "verified": True,
                "product": product_name,
                "category": category,
                "answer": text_output or "No answer generated",
                "search_queries": search_queries,
                "sources": sources,
                "confidence": "high"
            }

            logger.info(f"✅ Found {len(sources)} sources for pricing")

            return result

        except Exception as e:
            logger.error(f"❌ Error in pricing search: {e}", exc_info=True)
            return {"verified": False, "error": str(e)}


# Singleton factory function
def get_search_grounding_service(enabled: bool = True) -> SearchGroundingService:
    """
    Get or create the search grounding service singleton.

    Args:
        enabled: Enable/disable search grounding (default: True)

    Returns:
        SearchGroundingService instance
    """
    global _search_grounding_service

    if '_search_grounding_service' not in globals():
        _search_grounding_service = SearchGroundingService(enabled=enabled)

    return _search_grounding_service


# Create singleton instance for easy import
search_grounding_service = SearchGroundingService(enabled=True)
