"""
Product Comparison Service - Compare multiple products side-by-side

Enables users to compare 2-3 products with comprehensive data including:
- Pricing from multiple retailers (Home Depot, Lowes, Amazon, Walmart, Menards)
- Customer ratings and review summaries
- Stock availability across retailers
- Product specifications and features
- Side-by-side comparison with AI-powered recommendations

MODERNIZATION: Integrated with unified prompt architecture
- Uses PromptSelector for category-aware comparisons
- Comparison_mode enables split-screen visual comparisons
- Budget-tier filtering for product recommendations
- Category-specific visual generation (plumbing/hvac/etc)
"""

import logging
import asyncio
import httpx
from typing import Dict, Any, Optional, List
from google import genai as genai_sdk
from google.genai import types
import google.generativeai as genai
from adk_config import get_gemini_client
from config import settings
from services.image_generation_service import image_generation_service
from services.youtube_helper import add_product_compare_videos
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config
from prompts import product_comparison_prompts

# Import unified prompt architecture
from services.prompt_engine import select_prompter
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)

# Supported retailers for product comparison
RETAILERS = ["Home Depot", "Lowes", "Amazon", "Walmart", "Menards"]


class ProductComparisonService:
    """Compare multiple products side-by-side with comprehensive data."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        # Native Gemini SDK client for tools
        self.genai_sdk_client = genai_sdk.Client(api_key=settings.gemini_api_key)
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("✅ Product Comparison Service initialized with native Gemini tools")

    async def compare_products(
        self,
        products: List[Dict[str, str]],
        comparison_criteria: Optional[str] = None,
        image_bytes_list: Optional[List[bytes]] = None,
        include_visuals: bool = True,
        progress_callback: Optional[callable] = None,
        prompt_parameters: Optional[PromptParameters] = None  # NEW: From workflow router
    ) -> Dict[str, Any]:
        """
        Compare 2-3 products side-by-side.
        
        MODERNIZED: Category-aware visual comparisons with budget filtering

        Args:
            products: List of 2-3 products, each with:
                - name: Product name
                - url: Optional product URL
                - image_url: Optional product image URL
            comparison_criteria: Optional criteria (e.g., "best value", "highest quality")
            include_visuals: Whether to generate AI-powered comparison visuals
            progress_callback: Optional callback for streaming progress updates
            prompt_parameters: PromptParameters with category/budget context (NEW)

        Returns:
            Comprehensive comparison report with:
            - product_details: Detailed info for each product
            - price_comparison: Pricing across all retailers for all products
            - feature_comparison: Side-by-side feature matrix
            - ratings_comparison: Customer ratings and review summaries
            - pros_cons: Pros and cons for each product
            - ai_recommendation: AI-powered recommendation
            - visual_aids: Category-specific comparison charts (NEW)
        """
        logger.info(f"🔍 Comparing {len(products)} products")

        if not 2 <= len(products) <= 3:
            raise ValueError("Product comparison requires 2-3 products")

        # STEP 0: Auto-detect category and parameters if not provided
        if prompt_parameters is None:
            # Build question from products for detection
            product_names = [p.get('name', '') for p in products if p.get('name')]
            question = f"Compare {' vs '.join(product_names[:2])}"
            logger.info("🎯 Auto-detecting category with PromptSelector...")
            prompter, prompt_parameters = select_prompter(question)
            logger.info(f"✅ Detected: {prompt_parameters.detected_category} | Budget: {prompt_parameters.budget_tier}")
        
        # Enable comparison mode
        prompt_parameters.comparison_mode = True
        prompt_parameters.show_alternatives = True

        try:
            # Step 1: Research each product in parallel
            if progress_callback:
                await progress_callback({
                    "phase": "product_fetching",
                    "status": "in_progress",
                    "message": f"Researching {len(products)} products..."
                })
            
            logger.info("📊 Researching products...")
            product_research_tasks = [
                self._research_product(product)
                for product in products
            ]
            product_details = await asyncio.gather(*product_research_tasks)
            
            if progress_callback:
                await progress_callback({
                    "phase": "product_fetching",
                    "status": "complete",
                    "data": {"product_count": len(product_details)}
                })

            # Step 1.5: Analyze space if image provided (for feasibility)
            space_context = {}
            if image_bytes_list:
                logger.info("🏠 Analyzing space for feasibility...")
                space_context = await self._analyze_space_constraints(image_bytes_list[0])

            # Step 1.6: Calculate Feasibility Scores (Deep Research 4-Pillar Algorithm)
            logger.info("🧮 Calculating feasibility scores...")
            for product in product_details:
                product["feasibility"] = await self._calculate_feasibility(
                    product, space_context.get("description", "Standard home space"), 
                    space_context.get("constraints", "None detected")
                )

            # Step 2: Generate comprehensive comparison analysis (Battle Card)
            if progress_callback:
                await progress_callback({
                    "phase": "comparison_analysis",
                    "status": "in_progress",
                    "message": "Generating Battle Card analysis..."
                })
            
            logger.info("⚖️ Generating comparison analysis...")
            comparison_analysis = await self._generate_comparison_analysis(
                product_details=product_details,
                comparison_criteria=comparison_criteria,
                space_description=space_context.get("description", "")
            )
            
            if progress_callback:
                await progress_callback({
                    "phase": "comparison_analysis",
                    "status": "complete",
                    "data": {
                        "recommended_product": comparison_analysis.get("recommendation", {}).get("selected_product")
                    }
                })

            # Step 3: Build comparison report
            report = {
                "product_details": product_details,
                "battle_card": comparison_analysis.get("battle_card", {}),
                "key_differentiators": comparison_analysis.get("key_differentiators", []),
                "recommendation": comparison_analysis.get("recommendation", {}),
                "decision_support": comparison_analysis.get("decision_support", {}),
                "comparison_criteria": comparison_criteria or "overall value",
                
                # NEW: Include parameter context for frontend
                "detected_category": prompt_parameters.detected_category,
                "budget_tier": prompt_parameters.budget_tier
            }

            # Step 4: Generate AI-powered visual aids (AR Overlays)
            if include_visuals and image_bytes_list:
                if progress_callback:
                    await progress_callback({
                        "phase": "visuals",
                        "status": "in_progress",
                        "message": "Generating category-specific visualizations..."
                    })
                
                logger.info(f"🎨 Generating {prompt_parameters.detected_category} comparison visuals...")
                visual_aids = await self._generate_category_visuals(
                    product_details, 
                    image_bytes_list[0], 
                    report["recommendation"],
                    prompt_parameters  # NEW: Category-aware visuals
                )
                report["visual_aids"] = visual_aids
                
                if progress_callback:
                    await progress_callback({
                        "phase": "visuals",
                        "status": "complete",
                        "data": visual_aids
                    })

            # Add YouTube product comparison/review videos
            try:
                product_names = [p.get('basic_info', {}).get('name', '') for p in product_details if p.get('basic_info', {}).get('name')]
                product_names = product_names[:2]  # Use first 2 products
                if product_names:
                    logger.info(f"🎥 Adding comparison videos for {product_names}")
                    report = await add_product_compare_videos(report, product_names)
            except Exception as e:
                logger.warning(f"Failed to add YouTube videos: {e}")

            logger.info("✅ Product comparison completed")
            return report

        except Exception as e:
            logger.error(f"❌ Product comparison failed: {str(e)}", exc_info=True)
            raise


    async def _research_product(self, product: Dict[str, str]) -> Dict[str, Any]:
        """
        Research a single product comprehensively.

        Gathers:
        - Basic product info (name, brand, model)
        - Pricing from all retailers
        - Customer ratings and reviews
        - Stock availability
        - Product specifications
        """
        product_name = product.get("name", "").strip()
        product_url = product.get("url", "").strip()

        # If name is missing but URL is present, use URL to identify product
        display_name = product_name or f"Product from URL: {product_url[:50]}..."
        logger.info(f"🔍 Researching: {display_name}")

        # Build search queries for comprehensive research
        if product_name:
            search_queries = [
                f"{product_name} price Home Depot Lowes Amazon Walmart",
                f"{product_name} reviews ratings customer feedback",
                f"{product_name} specifications features",
                f"{product_name} stock availability in stock",
                f"{product_name} brand model number"
            ]
        elif product_url:
            # Extract candidate name from URL for better searching
            url_query = self._get_search_query_from_url(product_url)
            search_queries = [
                f"{product_url} details specifications",
                f"{url_query} price Home Depot Lowes Amazon Walmart",
                f"{url_query} reviews ratings",
                f"{url_query} specifications features"
            ]
        else:
            logger.warning("⚠️ No product name or URL provided for research")
            return self._generate_fallback_product_data("Unknown Product")

        # Research prompt - adapt based on what we have
        if product_name:
            research_target = f"this product: {product_name}"
            if product_url:
                research_target += f" (URL: {product_url})"
        else:
            research_target = f"the product at this URL: {product_url}"

        research_prompt = f"""Research {research_target} comprehensively.
PRIORITY: If a product URL is provided, use your search tools to visit that URL and extract complete specifications.
If the product name is not provided, identify it from the URL.
Do NOT leave dimensions, material, or weight as Unknown - extract from the product page or estimate based on category.


Provide detailed information in JSON format:
{{
  "basic_info": {{
    "name": "Full product name (EXTRACT FROM URL/SEARCH IF MISSING)",
    "brand": "Brand name",
    "model": "Model number",
    "category": "Product category",
    "image_url": "Real URL of product image (start with http/https)"
  }},
  "pricing": {{
    "home_depot": {{"price": 0.00, "url": "product URL", "in_stock": true}},
    "lowes": {{"price": 0.00, "url": "product URL", "in_stock": true}},
    "amazon": {{"price": 0.00, "url": "product URL", "in_stock": true}},
    "walmart": {{"price": 0.00, "url": "product URL", "in_stock": false}},
    "menards": {{"price": 0.00, "url": "product URL", "in_stock": false}}
  }},
  "ratings": {{
    "average_rating": 4.5,
    "total_reviews": 1234,
    "rating_breakdown": {{"5_star": 60, "4_star": 25, "3_star": 10, "2_star": 3, "1_star": 2}},
    "review_summary": "Brief summary of customer feedback"
  }},
  "specifications": {{
    "key_features": ["Feature 1", "Feature 2", "Feature 3"],
    "dimensions": "Exact dimensions from product page (e.g., 8.7in W x 47.6in L x 6.5mm thick)",
    "weight": "weight per unit or case",
    "material": "specific material (e.g., luxury vinyl plank, waterproof LVP)",
    "color_options": ["color/finish options"],
    "warranty": "warranty duration and coverage"
  }},
  "availability": {{
    "overall_stock_status": "In Stock / Limited / Out of Stock",
    "estimated_delivery": "delivery timeframe"
  }}
}}

Do not use placeholder text like "Main product image URL" - if a URL is not found, use null or empty string.
"""
        try:
            # Use NATIVE Gemini google_search tool
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )

            # Run in thread since SDK is synchronous
            def search_product():
                response = self.genai_sdk_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=research_prompt,
                    config=config
                )
                return response

            response = await asyncio.to_thread(search_product)

            # Extract and parse response
            response_text = response.text if hasattr(response, 'text') else str(response)
            product_data = extract_json_from_response(response_text)

            if not product_data:
                logger.warning(f"⚠️ No data found for {product_name}, using fallback")
                product_data = self._generate_fallback_product_data(product_name, product_url)

            # Add original input data and grounding sources
            product_data["input"] = product
            
            # Extract sources from grounding metadata
            sources = []
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    grounding_chunks = candidate.grounding_metadata.grounding_chunks
                    if grounding_chunks:
                        sources = [
                            {"title": chunk.web.title if hasattr(chunk, 'web') else "Source",
                             "uri": chunk.web.uri if hasattr(chunk, 'web') else "#"}
                            for chunk in grounding_chunks
                        ]
                        logger.info(f"✅ Product '{display_name}' grounded in {len(grounding_chunks)} sources")
            
            product_data["sources"] = sources

            logger.info(f"✅ Research completed for {product_name}")
            return product_data

        except Exception as e:
            logger.error(f"❌ Product research failed for {product_name}: {str(e)}")
            return self._generate_fallback_product_data(product_name, product_url)

    def _generate_fallback_product_data(self, product_name: str, product_url: str = "") -> Dict[str, Any]:
        """Generate fallback product data when research fails."""
        import urllib.parse

        search_query = urllib.parse.quote(product_name)

        return {
            "basic_info": {
                "name": product_name,
                "brand": "Unknown",
                "model": "Unknown",
                "category": "home improvement"
            },
            "pricing": {
                "home_depot": {
                    "price": None,
                    "url": f"https://www.homedepot.com/s/{search_query}",
                    "in_stock": None
                },
                "lowes": {
                    "price": None,
                    "url": f"https://www.lowes.com/search?searchTerm={search_query}",
                    "in_stock": None
                },
                "amazon": {
                    "price": None,
                    "url": f"https://www.amazon.com/s?k={search_query}",
                    "in_stock": None
                },
                "walmart": {
                    "price": None,
                    "url": f"https://www.walmart.com/search?q={search_query}",
                    "in_stock": None
                },
                "menards": {
                    "price": None,
                    "url": f"https://www.menards.com/main/search.html?search={search_query}",
                    "in_stock": None
                }
            },
            "ratings": {
                "average_rating": None,
                "total_reviews": 0,
                "rating_breakdown": {},
                "review_summary": "No reviews available"
            },
            "specifications": {
                "key_features": [],
                "dimensions": "Unknown",
                "weight": "Unknown",
                "material": "Unknown",
                "color_options": [],
                "warranty": "Unknown"
            },
            "availability": {
                "overall_stock_status": "Unknown",
                "estimated_delivery": "Unknown"
            },
            "input": {"name": product_name, "url": product_url},
            "sources": []
        }

    async def _calculate_feasibility(self, product: Dict[str, Any], space_desc: str, constraints: str) -> Dict[str, Any]:
        """Calculate 4-Pillar Feasibility Score."""
        product_name = product.get("basic_info", {}).get("name", "Product")
        specs = product.get("specifications", {})
        
        prompt = product_comparison_prompts.get_feasibility_prompt(
            product_name=product_name,
            product_details=f"Specs: {specs}",
            space_description=space_desc,
            user_constraints=constraints
        )
        
        try:
            response = await asyncio.to_thread(
                self.gemini_client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
                config=build_generate_config(temperature=0.2)
            )
            try:
                # Handle Markdown code block indicators
                text = response.text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.endswith("```"):
                    text = text[:-3]
                return extract_json_from_response(text, {"feasibility_score": 50})
            except Exception:
                return extract_json_from_response(response.text, {"feasibility_score": 50})
        except Exception as e:
            logger.error(f"Feasibility calc failed: {e}")
            return {"feasibility_score": 50, "error": str(e)}

    async def _analyze_space_constraints(self, image_bytes: bytes) -> Dict[str, str]:
        """Analyze image for spatial constraints."""
        prompt = "Analyze this room for renovation. Describe space (sq ft est), logic constraints (plumbing, doors), and style."
        try:
             # Use Gemini Vision
            from PIL import Image
            from io import BytesIO
            image = Image.open(BytesIO(image_bytes))
            
            response = await asyncio.to_thread(
                self.model.generate_content,
                [prompt, image],
                generation_config={'temperature': 0.1}
            )
            return {
                "description": response.text,
                "constraints": "Derived from visual analysis"
            }
        except Exception as e:
            logger.error(f"Space analysis failed: {e}")
            return {"description": "Unknown space", "constraints": "None"}

    async def _generate_comparison_analysis(
        self,
        product_details: List[Dict[str, Any]],
        comparison_criteria: Optional[str] = None,
        space_description: str = ""
    ) -> Dict[str, Any]:
        """Generate Battle Card comparison."""
        products_summary = []
        for p in product_details:
             products_summary.append(f"{p.get('basic_info',{}).get('name')}: {p.get('pricing',{}).get('home_depot',{}).get('price')}")
             
        prompt = product_comparison_prompts.get_battle_card_prompt(
            products_summary="\n".join(products_summary),
            comparison_criteria=comparison_criteria,
            space_description=space_description
        )

        try:
            response = await asyncio.to_thread(
                self.gemini_client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
                config=build_generate_config(temperature=0.2)
            )
            result = extract_json_from_response(response.text)
            if isinstance(result, list) and result:
                result = result[0]
            if not isinstance(result, dict):
                logger.warning(f"⚠️ Invalid format for Battle Card: {type(result)}")
                return {}
            return result
        except Exception as e:
            logger.error(f"Battle Card generation failed: {e}")
            return {}

    async def _download_image(self, url: str) -> Optional[bytes]:
        """Download image from URL."""
        if not url:
            return None
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0, follow_redirects=True)
                if response.status_code == 200:
                    return response.content
        except Exception as e:
            logger.warning(f"Failed to download image from {url}: {e}")
        return None

    async def _generate_category_visuals(
        self, 
        products, 
        bg_image_bytes, 
        recommendation,
        prompt_parameters: PromptParameters
    ):
        """
        Generate category-specific AR overlays for top products.
        
        MODERNIZED: Uses category-specific prompters for accurate visualization
        """
        visuals = {}

        if not bg_image_bytes:
            return visuals
            
        # 1. Identify best product to visualize (Recommended)
        target_name = recommendation.get("selected_product")
        target_product = next((p for p in products if p.get("basic_info", {}).get("name") == target_name), None)
        
        if not target_product and products:
            target_product = products[0]
            
        if not target_product:
            return visuals

        # 2. Get product image
        image_url = target_product.get("basic_info", {}).get("image_url")
        if not image_url or image_url == "Unknown" or "Main product image URL" in image_url:
            return visuals
        
        product_name = target_product.get('basic_info', {}).get('name')
        category = prompt_parameters.detected_category
        logger.info(f"🎨 Generating {category}-specific AR overlay for {product_name}")
        
        try:
            # 3. Download product image
            product_image = await self._download_image(image_url)
            if not product_image:
                logger.warning("Could not download product image for AR")
                return visuals

            # 4. Build category-specific transformation prompt
            if category == "plumbing":
                # Use PlumbingPrompter logic for accurate pipe visualization
                prompt = f"""Renovate this room by installing {product_name}.
Show realistic plumbing installation:
- Accurate pipe routing and connections
- Proper mounting and support brackets
- Code-compliant installation
- Professional finish
Use the reference image for product style. Keep room perspective and lighting."""
            elif category == "hvac":
                # HVAC-specific installation
                prompt = f"""Install {product_name} in this space.
Show professional HVAC installation:
- Proper duct routing and connections
- Correct mounting location
- Adequate clearances
- Professional installation quality
Reference the product image. Maintain room layout."""
            else:
                # General installation
                prompt = f"""Renovate this room by installing {product_name}. 
Use the reference image for the product style, material, and look. 
Keep the room's perspective and lighting."""
            
            result = await image_generation_service.generate_room_transformation(
                input_image_bytes=bg_image_bytes,
                transformation_prompt=prompt,
                reference_images=[product_image],
                creativity=0.5, # Lower creativity to stay faithful to room and product
                use_grounding=True
            )
            
            if result.get("image_urls"):
                visuals["ar_overlays"] = {
                    "recommended": result["image_urls"][0],
                    "category": category,
                    "product_name": product_name
                }
                logger.info(f"✅ {category.title()}-specific AR Overlay generated")
                
        except Exception as e:
            logger.error(f"AR generation failed: {e}")

        return visuals

    async def _generate_comparison_visuals(
        self,
        product_details: List[Dict[str, Any]],
        comparison_analysis: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate AI-powered comparison visuals.

        Creates:
        - Side-by-side comparison chart
        - Price comparison graph
        - Feature comparison matrix
        - Ratings visualization
        """
        logger.info("🎨 Generating comparison visuals...")

        visual_aids = {}

        try:
            # Generate visuals in parallel
            tasks = [
                self._generate_side_by_side_chart(product_details, comparison_analysis),
                self._generate_price_comparison_graph(product_details),
                self._generate_feature_matrix_visual(product_details, comparison_analysis),
                self._generate_ratings_visual(product_details)
            ]

            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Process results
            visual_names = ["side_by_side_chart", "price_comparison_graph", "feature_matrix", "ratings_chart"]
            for idx, (name, result) in enumerate(zip(visual_names, results)):
                if not isinstance(result, Exception) and result:
                    visual_aids[name] = result
                    logger.info(f"✅ Generated {name}")
                else:
                    logger.warning(f"⚠️ {name} generation failed: {result if isinstance(result, Exception) else 'No result'}")

            return visual_aids

        except Exception as e:
            logger.error(f"❌ Visual generation failed: {str(e)}")
            return visual_aids

    async def _generate_side_by_side_chart(
        self,
        product_details: List[Dict[str, Any]],
        comparison_analysis: Dict[str, Any]
    ) -> str:


        # Build product summaries
        product_summaries = []
        for product in product_details:
            basic_info = product.get("basic_info", {})
            ratings = product.get("ratings", {})
            pricing = product.get("pricing", {})

            # Get best price
            prices = [r.get("price") for r in pricing.values() if r.get("price")]
            best_price = f"${min(prices):.2f}" if prices else "N/A"

            product_summaries.append(
                f"- {basic_info.get('name', 'Unknown')}\n"
                f"  Brand: {basic_info.get('brand', 'Unknown')}\n"
                f"  Price: {best_price}\n"
                f"  Rating: {ratings.get('average_rating', 'N/A')}/5\n"
            )

        recommendation = comparison_analysis.get("ai_recommendation", {})

        prompt = (
            "Create a professional side-by-side product comparison infographic.\n\n"
            f"Products to compare:\n{chr(10).join(product_summaries)}\n\n"
            f"Recommended: {recommendation.get('recommended_product', 'N/A')}\n"
            f"Reasoning: {recommendation.get('reasoning', 'N/A')[:100]}\n\n"
            "Design requirements:\n"
            f"- Side-by-side layout with {len(product_details)} columns\n"
            "- Each product in its own column with clear separation\n"
            "- Include product name, brand, price, and rating\n"
            "- Highlight the recommended product with a badge or border\n"
            "- Use icons for ratings (stars), price (dollar signs)\n"
            "- Professional color scheme (blues, greens, grays)\n"
            "- Clean, modern infographic style\n"
            "- Include 'RECOMMENDED' badge on best choice\n\n"
            "Style: Modern comparison chart, professional, easy to read\n"
            "Format: Horizontal layout, equal column widths\n"
            "Colors: Professional palette with accent color for recommended product"
        )

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.5,
            resolution="1792x1024"
        )

        # Convert to base64 data URL
        if result.get("generated_images"):
            image_bytes = result["generated_images"][0]
            import base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        return ""

    async def _generate_price_comparison_graph(self, product_details: List[Dict[str, Any]]) -> str:


        # Build pricing data
        pricing_summary = []
        for product in product_details:
            basic_info = product.get("basic_info", {})
            pricing = product.get("pricing", {})

            retailer_prices = []
            for retailer, data in pricing.items():
                if data.get("price"):
                    retailer_prices.append(f"{retailer.replace('_', ' ').title()}: ${data['price']:.2f}")

            pricing_summary.append(
                f"{basic_info.get('name', 'Unknown')}:\n"
                f"{chr(10).join(retailer_prices) if retailer_prices else '  No pricing data'}\n"
            )

        prompt = (
            "Create a price comparison bar chart or graph.\n\n"
            f"Pricing data:\n{chr(10).join(pricing_summary)}\n\n"
            "Design requirements:\n"
            "- Bar chart or grouped bar chart format\n"
            "- X-axis: Retailers (Home Depot, Lowes, Amazon, Walmart, Menards)\n"
            "- Y-axis: Price in USD\n"
            "- Different color for each product\n"
            "- Clear legend showing which color represents which product\n"
            "- Grid lines for easy price reading\n"
            "- Highlight the lowest price for each product\n"
            "- Professional, clean design\n\n"
            "Style: Modern data visualization, business chart\n"
            "Format: Horizontal bar chart or grouped bars\n"
            "Colors: Distinct colors for each product, professional palette"
        )

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.4,
            resolution="1792x1024"
        )

        # Convert to base64 data URL
        if result.get("generated_images"):
            image_bytes = result["generated_images"][0]
            import base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        return ""

    async def _generate_feature_matrix_visual(
        self,
        product_details: List[Dict[str, Any]],
        comparison_analysis: Dict[str, Any]
    ) -> str:


        # Build feature matrix
        feature_comp = comparison_analysis.get("feature_comparison", {})
        feature_matrix = feature_comp.get("feature_matrix", [])

        if not feature_matrix:
            # Build basic feature matrix from product specs
            all_features = set()
            for product in product_details:
                features = product.get("specifications", {}).get("key_features", [])
                all_features.update(features)

            feature_matrix = [
                {
                    "feature": feature,
                    **{f"product_{i+1}": feature in product.get("specifications", {}).get("key_features", [])
                       for i, product in enumerate(product_details)}
                }
                for feature in list(all_features)[:10]  # Limit to 10 features
            ]

        # Format for prompt
        matrix_text = []
        for row in feature_matrix[:10]:  # Limit to 10 features
            feature_name = row.get("feature", "Unknown")
            product_checks = [
                "Yes" if row.get(f"product_{i+1}", False) else "No"
                for i in range(len(product_details))
            ]
            matrix_text.append(f"{feature_name}: {' | '.join(product_checks)}")

        product_names = [p.get("basic_info", {}).get("name", f"Product {i+1}") for i, p in enumerate(product_details)]

        prompt = (
            "Create a feature comparison matrix table.\n\n"
            f"Products: {' vs '.join(product_names)}\n\n"
            f"Features comparison:\n{chr(10).join(matrix_text)}\n\n"
            "Design requirements:\n"
            "- Table/matrix format with features as rows\n"
            "- Product names as column headers\n"
            "- Checkmarks (Yes) for features present\n"
            "- X marks (No) for features absent\n"
            "- Color coding: green for Yes, red for No\n"
            "- Clean grid lines\n"
            "- Professional typography\n"
            "- Easy to scan and compare\n\n"
            "Style: Professional comparison table, clean and organized\n"
            "Format: Matrix/table layout\n"
            "Colors: Green for yes, red for no, neutral background"
        )

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.3,
            resolution="1792x1024"
        )

        # Convert to base64 data URL
        if result.get("generated_images"):
            image_bytes = result["generated_images"][0]
            import base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        return ""

    async def _generate_ratings_visual(self, product_details: List[Dict[str, Any]]) -> str:


        # Build ratings data
        ratings_data = []
        for product in product_details:
            basic_info = product.get("basic_info", {})
            ratings = product.get("ratings", {})

            avg_rating = ratings.get("average_rating", 0)
            total_reviews = ratings.get("total_reviews", 0)

            ratings_data.append(
                f"{basic_info.get('name', 'Unknown')}:\n"
                f"- Average Rating: {avg_rating} / 5.0\n"
                f"- Total Reviews: {total_reviews:,}\n"
                f"- 5-star: {ratings.get('rating_breakdown', {}).get('5_star', 0)}%\n"
                f"- 4-star: {ratings.get('rating_breakdown', {}).get('4_star', 0)}%\n"
                f"- 3-star: {ratings.get('rating_breakdown', {}).get('3_star', 0)}%\n"
            )

        prompt = (
            "Create a customer ratings comparison visualization.\n\n"
            f"Ratings data:\n{chr(10).join(ratings_data)}\n\n"
            "Design requirements:\n"
            "- Star rating visualization for each product\n"
            "- Bar chart showing rating breakdown\n"
            "- Total review count displayed prominently\n"
            "- Clear product labels\n"
            "- Professional, trustworthy design\n\n"
            "Style: Modern ratings visualization\n"
            "Format: Star display and bar chart\n"
            "Colors: Green to yellow to red gradient"
        )

        result = await image_generation_service.generate_from_text(
            text_prompt=prompt,
            creativity=0.4,
            resolution="1792x1024"
        )

        # Convert to base64 data URL
        if result.get("generated_images"):
            image_bytes = result["generated_images"][0]
            import base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        return ""

    def _get_search_query_from_url(self, url: str) -> str:
        """Extract a usable search query from a product URL."""
        import urllib.parse
        try:
            parsed = urllib.parse.urlparse(url)
            path = parsed.path
            # Most retailers put product names in the URL path (e.g., /p/moen-arbor-faucet/12345)
            # Remove common extensions and segments
            parts = path.split('/')
            name_part = ""
            
            # Heuristics for common retailers (domain-agnostic)
            if "homedepot" in parsed.netloc:
                # Home Depot URLs: /p/product-name/ID or /product/product-name/ID
                if len(parts) > 2: name_part = parts[-2]
            elif "lowes" in parsed.netloc:
                # Lowe's URLs: /pd/product-name/ID
                if len(parts) > 1: name_part = parts[-1]
            elif "amazon" in parsed.netloc:
                # Amazon URLs: /Product-Name/dp/ID
                if len(parts) > 1: name_part = parts[1]
            else:
                # Fallback: find the longest segment that looks like a name
                candidates = [p for p in parts if len(p) > 5 and '-' in p]
                if candidates:
                    name_part = candidates[0]
                else:
                    name_part = parts[-1] or parts[-2] if len(parts) > 1 else ""

            # Clean up the name part: replace dashes/underscores with spaces
            query = name_part.replace('-', ' ').replace('_', ' ').strip()
            
            # Remove common non-name terms
            for term in ['p', 'dp', 'product', 'buy', 'shop']:
                query = query.replace(f" {term} ", " ").strip()
            
            return query or url
        except Exception:
            return url


# Create singleton instance
product_comparison_service = ProductComparisonService()


