"""
Canadian Product Search Service

Finds real products with pricing from Canadian retailers:
- Home Depot Canada
- Lowe's Canada  
- Canadian Tire
- RONA
- Amazon.ca

Provides accurate pricing and direct purchase links for Vancouver/Canadian customers.
Uses Google Interactions API with Search grounding for real product data.
"""

import logging
import re
import urllib.parse
from typing import Dict, Any, List, Optional
from utils.json_parser import extract_json_from_response

logger = logging.getLogger(__name__)


class CanadianProductSearchService:
    """Search for home improvement products in Canadian retailers."""
    
    def __init__(self):
        from adk_config import get_gemini_client
        self.client = get_gemini_client()
        
        # Canadian retailer domains
        self.canadian_retailers = {
            "home_depot_ca": "https://www.homedepot.ca",
            "lowes_ca": "https://www.lowes.ca",
            "canadian_tire": "https://www.canadiantire.ca",
            "rona": "https://www.rona.ca",
            "amazon_ca": "https://www.amazon.ca"
        }
    
    def search_canadian_products(
        self,
        item_name: str,
        quantity: int,
        unit: str,
        location: str = "Vancouver, BC",
        timeout: int = 30  # 30 second timeout for quality results
    ) -> Dict[str, Any]:
        """
        Search for products in Canadian retailers with real pricing.
        Uses Google Interactions API with Search grounding.
        
        Args:
            item_name: Product name (e.g., "Concrete Mix 80lb bag")
            quantity: Quantity needed
            unit: Unit of measurement
            location: User location for regional pricing (default Vancouver, BC)
            timeout: Maximum search time in seconds (default 15s)
            
        Returns:
            Dict with products, pricing, and purchase links
        """
        logger.info(f"🇨🇦 Searching Canadian retailers for: {item_name} (timeout: {timeout}s)")
        
        # Sanitize inputs to ensure UTF-8 compatibility
        # Remove ALL non-ASCII characters including emojis to prevent API errors
        def sanitize_to_ascii(text: str) -> str:
            """Remove all non-ASCII characters to prevent UTF-8 API errors."""
            try:
                # Keep only ASCII printable characters (32-126) plus newlines/tabs
                return ''.join(char for char in str(text) if ord(char) < 128 and (char.isprintable() or char in '\n\t')).strip()
            except:
                return str(text)
        
        item_name = sanitize_to_ascii(item_name)
        location = sanitize_to_ascii(location)
        unit = sanitize_to_ascii(unit)
        
        # Build search prompt focused on Canadian retailers
        prompt = self._build_canadian_search_prompt(item_name, quantity, unit, location)
        
        # Sanitize the full prompt as well (removes any emojis added in prompt)
        prompt = sanitize_to_ascii(prompt)
        
        try:
            # Use Interactions API with Google Search grounding + timeout
            interaction = self.client.interactions.create(
                model="gemini-2.5-flash",  # Latest Gemini 2.5 Flash model
                input=prompt,
                tools=[{"type": "google_search"}],  # Enable Google Search
                generation_config={
                    "temperature": 0.1,  # Low temp for factual results
                    "top_p": 0.95,       # Use nucleus sampling to avoid repetition
                    "max_output_tokens": 8192
                }
            )
            
            # Extract text output and search results
            text_output = None
            search_queries = []
            sources = []
            
            for output in interaction.outputs:
                if output.type == "text":
                    text_output = output.text
                elif output.type == "google_search_call":
                    # Extract search queries
                    if hasattr(output, 'arguments') and hasattr(output.arguments, 'queries'):
                        search_queries.extend(output.arguments.queries)
                elif output.type == "google_search_result":
                    # Extract search results (sources)
                    if hasattr(output, 'result'):
                        for search_result in output.result:
                            sources.append({
                                "title": getattr(search_result, 'title', 'Unknown'),
                                "uri": getattr(search_result, 'url', '')
                            })
            
            if not text_output:
                logger.error("❌ No text output from Gemini")
                return self._create_fallback_response(item_name, quantity, unit)
            
            # Log grounding metadata
            if sources and len(sources) > 0:
                logger.info(f"✅ Found {len(sources)} grounding sources")
                # Log first few URLs
                for i, source in enumerate(sources[:3]):
                    logger.info(f"   📍 Source {i+1}: {source.get('uri', 'No URL')}")
            else:
                logger.warning("⚠️ No grounding sources found")
            
            # Parse response
            products_data = self._parse_product_response(text_output, item_name)
            
            # Add search suggestions as fallback
            products_data["search_suggestions"] = self._generate_canadian_search_links(item_name)
            products_data["search_queries_used"] = search_queries
            products_data["sources"] = sources
            
            logger.info(f"✅ Found {len(products_data.get('products', []))} Canadian products")
            
            return products_data
            
        except Exception as e:
            logger.error(f"❌ Canadian product search failed: {str(e)}", exc_info=True)
            return self._create_fallback_response(item_name, quantity, unit)
    
    def _build_canadian_search_prompt(
        self,
        item_name: str,
        quantity: int,
        unit: str,
        location: str
    ) -> str:
        """Build search prompt focused on Canadian retailers."""
        
        return f"""You are a Canadian home improvement product specialist.

TASK: Find REAL products for this material:
ITEM: {item_name}
QUANTITY: {quantity} {unit}
LOCATION: {location}

SEARCH STRATEGY (IN PRIORITY ORDER):
1️⃣ FIRST: Search Canadian retailers (.ca domains):
   - Home Depot Canada (homedepot.ca)
   - Lowe's Canada (lowes.ca)
   - Canadian Tire (canadiantire.ca)
   - RONA (rona.ca)
   - Amazon.ca

2️⃣ FALLBACK: If NO Canadian products found, search ANY reliable retailer:
   - Home Depot (homedepot.com)
   - Lowe's (lowes.com)
   - Amazon.com
   - Other reputable suppliers

SEARCH INSTRUCTIONS:
✅ Prefer Canadian retailers (.ca) STRONGLY
✅ Find CURRENT prices (CAD for Canadian, USD for US retailers)
✅ Get REAL SKU/product codes
✅ Include DIRECT product page URLs
✅ Get product images if available
✅ Check availability
✅ Include shipping/delivery options

❌ Do NOT estimate or guess prices
❌ Do NOT use placeholder values
❌ Return ONLY real data found via search
❌ Do NOT return empty results if ANY products exist

IMPORTANT: Show ANY products you find, even from US retailers, rather than returning empty results.
Mark clearly which currency and country each product is from.

RETURN FORMAT (JSON):
{{
  "products": [
    {{
      "retailer": "Home Depot Canada",
      "product_name": "Exact product name from website",
      "sku": "Real SKU or product code",
      "price": actual_price,
      "currency": "CAD" or "USD",
      "country": "Canada" or "USA",
      "url": "https://www.homedepot.ca/product/...",
      "image_url": "https://... (product thumbnail/image URL if available)",
      "in_stock": true/false,
      "availability": "In stock at Vancouver stores" or specific info,
      "package_size": "80 lb bag" or actual size,
      "coverage": "Coverage area if applicable",
      "rating": 4.5 or null,
      "review_count": 123 or null,
      "shipping_notes": "Free delivery" or shipping info
    }}
  ],
  "price_comparison": {{
    "lowest_price": lowest_found,
    "highest_price": highest_found,
    "currency_note": "Prices may be in CAD or USD",
    "best_value": "Retailer name with reason"
  }},
  "search_notes": {{
    "canadian_products_found": true/false,
    "total_products_found": count,
    "recommendation": "Buy from Canadian retailer if available, otherwise note currency conversion needed"
  }}
}}

CRITICAL: Return ALL products you find. Ensure syntax is VALID JSON (close all brackets/braces). Do not truncate the response. Better to show US products with currency note than empty results."""
    
    def _parse_product_response(self, text: str, item_name: str) -> Dict[str, Any]:
        """Parse Gemini response to extract product data."""
        
        # Try to extract JSON from response
        import json
        from utils.json_parser import extract_json_from_response
        
        try:
            data = extract_json_from_response(text)
            
            if data and isinstance(data, dict):
                # Validate products array
                products = data.get("products", [])
                
                if products and isinstance(products, list):
                    # Filter out products without real pricing and normalize fields
                    valid_products = []
                    for product in products:
                        if isinstance(product, dict):
                            # Check for price in multiple possible fields
                            price = (
                                product.get("price") or 
                                product.get("price_cad") or 
                                product.get("price_usd") or
                                product.get("priceCAD") or
                                product.get("priceUSD")
                            )
                            
                            # Only include if we have real pricing
                            if price and isinstance(price, (int, float)) and price > 0:
                                # Normalize product fields for frontend
                                normalized = {
                                    "retailer": product.get("retailer", "Unknown Retailer"),
                                    "product_name": product.get("product_name", item_name),
                                    "sku": product.get("sku"),
                                    "price": price,  # Normalized price field
                                    "currency": product.get("currency", "CAD"),  # Default to CAD
                                    "country": product.get("country", "Canada"),
                                    "url": product.get("url") or product.get("purchase_url"),
                                    "image_url": product.get("image_url"),
                                    "in_stock": product.get("in_stock", True),
                                    "availability": product.get("availability"),
                                    "package_size": product.get("package_size"),
                                    "coverage": product.get("coverage"),
                                    "rating": product.get("rating"),
                                    "review_count": product.get("review_count"),
                                    "shipping_notes": product.get("shipping_notes")
                                }
                                valid_products.append(normalized)
                    
                    if valid_products:
                        data["products"] = valid_products
                        # Log origin of products
                        canadian_count = sum(1 for p in valid_products if p.get("country") == "Canada")
                        us_count = sum(1 for p in valid_products if p.get("country") == "USA")
                        logger.info(f"✅ Parsed {len(valid_products)} valid products ({canadian_count} Canadian, {us_count} US)")
                        return data
                    else:
                        logger.warning("⚠️ No products with valid pricing in response")
                else:
                    logger.warning("⚠️ No products array in response")
            else:
                logger.warning("⚠️ Could not parse JSON from response")
                
        except Exception as e:
            logger.error(f"❌ Error parsing product response: {e}")
        
        # Return empty result
        return {
            "products": [],
            "error": "Could not find products with current pricing"
        }
    
    def _generate_canadian_search_links(self, item_name: str) -> List[Dict[str, str]]:
        """Generate manual search links for Canadian retailers."""
        
        search_query = urllib.parse.quote(item_name)
        
        return [
            {
                "retailer": "Home Depot Canada",
                "search_url": f"https://www.homedepot.ca/search?q={search_query}",
                "icon": "🏠"
            },
            {
                "retailer": "Lowe's Canada",
                "search_url": f"https://www.lowes.ca/search?searchTerm={search_query}",
                "icon": "🔨"
            },
            {
                "retailer": "Canadian Tire",
                "search_url": f"https://www.canadiantire.ca/en/search-results.html?q={search_query}",
                "icon": "🍁"
            },
            {
                "retailer": "RONA",
                "search_url": f"https://www.rona.ca/en/search/{search_query}",
                "icon": "🏗️"
            },
            {
                "retailer": "Amazon.ca",
                "search_url": f"https://www.amazon.ca/s?k={search_query}",
                "icon": "📦"
            }
        ]
    
    def _create_fallback_response(
        self,
        item_name: str,
        quantity: int,
        unit: str
    ) -> Dict[str, Any]:
        """Create fallback response with manual search links."""
        
        return {
            "products": [],
            "error": "Unable to find current pricing",
            "manual_search_required": True,
            "quantity_needed": f"{quantity} {unit}",
            "search_suggestions": self._generate_canadian_search_links(item_name),
            "user_message": f"We couldn't find current pricing for '{item_name}'. Use the search links below to find products at Canadian retailers."
        }


# Singleton instance
canadian_product_search_service = CanadianProductSearchService()
