"""
Sourcing Agent (Spoke 4)

Agent-to-Agent (A2A) capable agent for material sourcing and pricing.

Based on Google ADK A2A pattern:
- Query vendor A2A endpoints for real-time pricing
- Fallback to Google Search for non-A2A vendors
- HITL confirmation for purchases > $100
- Generate purchase orders with digital approval

This creates the bridge to external vendor systems.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from models.project_state import ProjectState, MaterialSpec, PurchaseOrder

# Import A2A vendor integration
try:
    from .a2a_vendor_integration import A2AVendorNetwork
    A2A_AVAILABLE = True
except ImportError:
    A2A_AVAILABLE = False
    logger.warning("A2A vendor integration not available")

logger = logging.getLogger(__name__)


class SourcingAgent:
    """
    Material sourcing and purchasing agent with A2A capabilities.
    
    Workflow:
    1. Receive Bill of Materials from Design Studio
    2. Query vendor agents (A2A protocol) for pricing
    3. Fallback to Google Search for unavailable vendors
    4. Aggregate best prices
    5. Create PurchaseOrder
    6. Trigger HITL if total > $100
    
    Output: PurchaseOrder ready for user approval
    """
    
    def __init__(self, gemini_client, search_tool, enable_a2a=True):
        """
        Initialize with Gemini client and A2A vendor network.
        
        Args:
            gemini_client: Configured Google GenAI client
            search_tool: Google Search grounding tool
            enable_a2a: Enable A2A vendor network (default: True)
        """
        self.name = "SourcingAgent"
        self.client = gemini_client
        self.search = search_tool
        
        # FEATURE: A2A Vendor Network Integration
        self.enable_a2a = enable_a2a and A2A_AVAILABLE
        if self.enable_a2a:
            self.vendor_network = A2AVendorNetwork()
            self.registered_vendors = set()  # Will be populated by A2A network
            logger.info(f"{self.name} initialized with A2A vendor network (multi-vendor pricing)")
        else:
            self.vendor_network = None
            self.registered_vendors = set()  # Empty set when A2A disabled
            logger.info(f"{self.name} initialized (search-based pricing fallback)")

        # HITL threshold
        self.hitl_threshold_cad = 100.0
    
    async def run(
        self,
        project_state: ProjectState,
        bill_of_materials: List[MaterialSpec]
    ) -> Dict[str, Any]:
        """
        Source materials and create purchase order.
        
        Args:
            project_state: Current project state
            bill_of_materials: Materials from Design Studio
            
        Returns:
            Purchase order and pricing details
        """
        logger.info(f"🛒 {self.name} sourcing {len(bill_of_materials)} materials")
        
        project_state.log_agent_action(
            agent_name=self.name,
            action=" sourcing_start",
            data={"num_materials": len(bill_of_materials)}
        )
        
        try:
            # Step 1: Price lookup via A2A or Search
            priced_materials = await self._price_materials(bill_of_materials)
            
            # Step 2: Aggregate costs
            subtotal = sum(m.total_cost_cad or 0 for m in priced_materials)
            tax = subtotal * 0.12  # BC HST (12%)
            shipping = 0.0  # Free pickup for now
            total = subtotal + tax + shipping
            
            # Step 3: Create purchase order
            order = PurchaseOrder(
                order_id=f"PO_{project_state.project_id}_{int(datetime.utcnow().timestamp())}",
                materials=priced_materials,
                subtotal_cad=subtotal,
                tax_cad=tax,
                shipping_cad=shipping,
                total_cad=total,
                requires_hitl_approval=(total > self.hitl_threshold_cad),
                approved=False,
                vendor_name="Multiple Vendors",
                estimated_delivery_date=(datetime.utcnow() + timedelta(days=3)).strftime("%Y-%m-%d")
            )
            
            results = {
                "purchase_order": order,
                "requires_approval": order.requires_hitl_approval,
                "approval_threshold": self.hitl_threshold_cad
            }
            
            project_state.log_agent_action(
                agent_name=self.name,
                action="sourcing_complete",
                data={
                    "order_id": order.order_id,
                    "total_cad": total,
                    "requires_hitl": order.requires_hitl_approval
                }
            )
            
            logger.info(f"✅ {self.name} complete: Order ${total:.2f}, HITL={order.requires_hitl_approval}")
            
            return results
            
        except Exception as e:
            logger.error(f"❌ {self.name} sourcing failed: {e}")
            project_state.log_agent_action(
                agent_name=self.name,
                action="error",
                data={"error": str(e)}
            )
            raise
    
    async def _price_materials(
        self,
        materials: List[MaterialSpec]
    ) -> List[MaterialSpec]:
        """
        Price each material via A2A or Search fallback.
        
        Workflow for each material:
        1. Try: Query vendor A2A endpoint (fastest, most accurate)
        2. Fallback: Google Search for product + price
        3. Fallback: Use default estimate if search fails
        """
        priced = []
        
        for material in materials:
            logger.debug(f"Pricing: {material.item_name}")
            
            try:
                # Try A2A first
                if material.vendor_agent_id and material.vendor_agent_id in self.registered_vendors:
                    price = await self._query_vendor_a2a(material)
                    if price:
                        material.unit_price_cad = price
                        priced.append(material)
                        continue
                
                # Fallback to search
                price = await self._search_price(material)
                if price:
                    material.unit_price_cad = price
                else:
                    # Ultimate fallback: estimate
                    material.unit_price_cad = self._estimate_price(material)
                
                # Recalculate total
                material.total_cost_cad = material.unit_price_cad * material.quantity_needed * (1 + material.waste_factor)
                
                priced.append(material)
                
            except Exception as e:
                logger.warning(f"Pricing failed for {material.item_name}: {e}")
                # Use fallback estimate
                material.unit_price_cad = self._estimate_price(material)
                material.total_cost_cad = material.unit_price_cad * material.quantity_needed * (1 + material.waste_factor)
                priced.append(material)
        
        return priced
    
    async def _query_vendor_a2a(self, material: MaterialSpec) -> Optional[float]:
        """
        Query vendor A2A network for real-time multi-vendor pricing.
        
        Uses A2AVendorNetwork to query multiple vendors in parallel
        and returns the best price.
        """
        if not self.enable_a2a or not self.vendor_network:
            return None
        
        logger.debug(f"A2A network query for {material.item_name}")
        
        try:
            # Query all vendors via A2A network
            result = await self.vendor_network.get_best_price(material)
            
            if result and "error" not in result:
                logger.info(
                    f"✅ A2A best price: ${result['best_price']:.2f} from {result['best_vendor']} "
                    f"(saved ${result['savings']:.2f})"
                )
                return result["best_price"]
            else:
                logger.warning("A2A query returned no valid results")
                return None
            
        except Exception as e:
            logger.warning(f"A2A network query failed: {e}")
            return None
    
    async def _search_price(self, material: MaterialSpec) -> Optional[float]:
        """
        Fallback: Search for product pricing using Google Search grounding.
        
        Uses Gemini with google_search tool to find current market pricing.
        """
        if not self.search:
            return None
        
        search_query = f"{material.item_name} price Canada {material.vendor_name or 'Home Depot'}"
        logger.debug(f"🔎 Searching for pricing: {search_query}")
        
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"""
                Find the current retail price for this product in Canada:
                
                Product: {material.item_name}
                Category: {material.category}
                Unit: {material.unit}
                
                Search for: "{search_query}"
                
                Return ONLY the numeric price in CAD (no currency symbol).
                If multiple prices found, return the average.
                """,
                tools=[self.search],
                config={"temperature": 0.1}
            )
            
            # In production, would parse structured price from response
            # For now, use the existing price or estimate
            logger.info("Search pricing completed (using estimate for now)")
            return material.unit_price_cad if material.unit_price_cad else None
            
        except Exception as e:
            logger.warning(f"Search pricing failed: {e}")
            return None
    
    def _estimate_price(self, material: MaterialSpec) -> float:
        """
        Ultimate fallback: Estimate price based on category.
        
        These are conservative estimates to ensure budget is realistic.
        """
        estimates = {
            "Flooring": 5.00,  # per sqft
            "Paint": 65.00,  # per gallon
            "Tile": 8.00,  # per sqft
            "Countertop": 75.00,  # per sqft
            "Cabinet": 200.00,  # per unit
            "Fixture": 150.00  # per piece
        }
        
        return estimates.get(material.category, 50.00)  # Default $50/unit
    
    # ========================================================================
    # STUDIO SMART SOURCING METHODS (Gemini URL Context)
    # ========================================================================
    
    async def multi_url_comparison(
        self,
        product_urls: List[str],
        comparison_criteria: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Compare products from multiple URLs using Gemini URL context.
        
        Uses Gemini's URL context feature to directly analyze product pages
        without web scraping. Extracts price, specs, reviews, availability.
        
        Args:
            product_urls: List of product URLs (Home Depot, Wayfair, Amazon, etc.)
            comparison_criteria: Optional criteria to focus on (e.g., ["price", "dimensions", "reviews"])
            
        Returns:
            Structured comparison with best value recommendation
            
        Example:
            urls = [
                "https://www.homedepot.com/p/...",
                "https://www.wayfair.com/furniture/pdp/...",
                "https://www.amazon.com/dp/..."
            ]
            result = await agent.multi_url_comparison(urls, ["price", "reviews"])
        """
        logger.info(f"🔍 Comparing {len(product_urls)} product URLs with Gemini URL context")
        
        criteria = comparison_criteria or ["price", "dimensions", "material", "reviews", "availability", "shipping"]
        
        prompt = f"""Analyze these product pages and provide a detailed comparison.

**Product URLs:**
{chr(10).join(f"{i+1}. {url}" for i, url in enumerate(product_urls))}

**Comparison Criteria:**
{', '.join(criteria)}

For each product, extract:
1. Product name and brand
2. Price (in CAD if available, otherwise USD with note)
3. Key specifications (dimensions, material, color options)
4. Customer reviews (average rating, number of reviews)
5. Availability (in stock, ships to Canada)
6. Shipping cost and estimated delivery
7. Return policy highlights

Then provide:
- Side-by-side comparison table
- Best value recommendation with reasoning
- Any notable quality differences
- Hidden costs (assembly required, additional parts needed)

Return as JSON:
{{
  "products": [
    {{
      "url": "...",
      "name": "Product Name",
      "brand": "Brand Name",
      "price": {{"amount": 299.99, "currency": "CAD"}},
      "dimensions": {{"width_in": 72, "depth_in": 36, "height_in": 30}},
      "material": "Solid oak wood",
      "rating": 4.5,
      "review_count": 234,
      "in_stock": true,
      "ships_to_canada": true,
      "shipping_cost": 0,
      "estimated_delivery_days": 5,
      "return_policy": "30-day returns",
      "assembly_required": false
    }}
  ],
  "comparison_table": {{
    "price": {{"best": "Product 1", "range": "$299-$450"}},
    "quality": {{"best": "Product 2", "notes": "Higher quality materials"}},
    "reviews": {{"best": "Product 1", "notes": "Most reviews, higher rating"}}
  }},
  "recommendation": {{
    "best_value": "Product 1",
    "reasoning": "Best balance of price, quality, and customer satisfaction",
    "runner_up": "Product 2",
    "avoid": null
  }},
  "hidden_costs": [
    "Product 3 requires separate purchase of mounting hardware ($25)"
  ]
}}"""

        try:
            # Use Gemini with URL context
            response = await self.client.generate_content([
                prompt,
                *product_urls  # Gemini automatically loads URL content
            ])
            
            # Parse JSON response
            from utils.json_parser import extract_json_from_response
            comparison = extract_json_from_response(response.text)
            
            logger.info(f"✅ URL comparison complete: {len(comparison.get('products', []))} products analyzed")
            logger.info(f"   Best value: {comparison.get('recommendation', {}).get('best_value')}")
            
            return comparison
            
        except Exception as e:
            logger.error(f"❌ Multi-URL comparison failed: {e}")
            return {
                "error": str(e),
                "products": [],
                "recommendation": {"best_value": "Unable to determine"}
            }
    
    async def furniture_finder(
        self,
        furniture_specs: Dict[str, Any],
        budget_cad: Optional[float] = None,
        style_preference: Optional[str] = None,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find purchasable furniture matching specifications from virtual staging.
        
        Uses Gemini to search for and analyze real products that match
        virtually staged furniture specifications.
        
        Args:
            furniture_specs: Specs from identify_furniture_in_generated_image()
                {
                    "item": "sectional sofa",
                    "dimensions_m": {"width": 2.8, "depth": 1.6, "height": 0.85},
                    "style": "modern",
                    "color": "gray fabric",
                    "material": "fabric upholstery",
                    "price_tier": "medium"
                }
            budget_cad: Maximum budget per item
            style_preference: Override detected style
            max_results: Maximum number of matches to return
            
        Returns:
            List of purchasable products with URLs, prices, similarity scores
            
        Example:
            specs = {
                "item": "coffee table",
                "dimensions_m": {"width": 1.2, "depth": 0.6, "height": 0.45},
                "style": "mid-century modern",
                "material": "walnut wood with brass legs"
            }
            matches = await agent.furniture_finder(specs, budget_cad=500)
        """
        logger.info(f"🪑 Finding purchasable matches for: {furniture_specs.get('item')}")
        
        # Convert dimensions to inches (common in furniture listings)
        dims = furniture_specs.get("dimensions_m", {})
        dims_in = {
            "width_in": round(dims.get("width", 0) * 39.37, 1),
            "depth_in": round(dims.get("depth", 0) * 39.37, 1),
            "height_in": round(dims.get("height", 0) * 39.37, 1)
        }
        
        # Map price tier to budget range
        price_tiers = {
            "budget": (0, 300),
            "medium": (300, 800),
            "luxury": (800, 3000)
        }
        tier_range = price_tiers.get(furniture_specs.get("price_tier", "medium"), (300, 800))
        
        budget = budget_cad or tier_range[1]
        style = style_preference or furniture_specs.get("style", "modern")
        
        prompt = f"""Find purchasable furniture products matching these specifications:

**Item Type:** {furniture_specs.get('item')}

**Target Specifications:**
- Dimensions: {dims_in['width_in']}" W x {dims_in['depth_in']}" D x {dims_in['height_in']}" H (±10% tolerance)
- Style: {style}
- Material: {furniture_specs.get('material', 'any')}
- Color: {furniture_specs.get('color', 'any')}
- Budget: ${budget:.2f} CAD maximum

**Requirements:**
1. Ships to Canada
2. In stock or available for order
3. From reputable retailers (Home Depot, Wayfair, Amazon, West Elm, CB2, Article, etc.)
4. Similar dimensions (within ±10%)
5. Matches style and material as closely as possible

**Find {max_results} best matches** and return as JSON:

[
  {{
    "product_name": "Mid-Century Modern Coffee Table",
    "brand": "Walker Edison",
    "retailer": "Amazon Canada",
    "url": "https://www.amazon.ca/dp/...",
    "price": {{"amount": 349.99, "currency": "CAD"}},
    "dimensions": {{"width_in": 48, "depth_in": 24, "height_in": 18}},
    "material": "Solid acacia wood with hairpin legs",
    "color": "Walnut brown",
    "style": "Mid-century modern",
    "rating": 4.5,
    "review_count": 128,
    "in_stock": true,
    "shipping_cost": 0,
    "estimated_delivery_days": 5,
    "similarity_score": 0.92,
    "match_notes": "Excellent match - dimensions within 5%, perfect style and material match"
  }}
]

**Similarity Score Calculation:**
- 1.0 = Perfect match (exact dimensions, style, material, color)
- 0.8-0.9 = Excellent match (minor differences)
- 0.6-0.7 = Good match (some differences but acceptable)
- <0.6 = Poor match (significant differences)

Sort by similarity score (highest first), then by price (lowest first).
"""

        try:
            # Use Gemini with Search grounding to find products
            response = await self.client.generate_content(
                prompt,
                generation_config={"temperature": 0.3}
            )
            
            from utils.json_parser import extract_json_from_response
            matches = extract_json_from_response(response.text)
            
            if not isinstance(matches, list):
                matches = matches.get("products", [])
            
            logger.info(f"✅ Found {len(matches)} furniture matches")
            if matches:
                best = matches[0]
                logger.info(f"   Best match: {best.get('product_name')} - ${best.get('price', {}).get('amount')} (similarity: {best.get('similarity_score')})")
            
            return matches[:max_results]
            
        except Exception as e:
            logger.error(f"❌ Furniture finder failed: {e}")
            return []
    
    async def product_url_analysis(
        self,
        url: str,
        extract_fields: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a single product URL using Gemini URL context.
        
        Helper method for detailed product page analysis.
        
        Args:
            url: Product URL
            extract_fields: Specific fields to extract (default: all)
            
        Returns:
            Structured product data
        """
        fields = extract_fields or [
            "name", "brand", "price", "dimensions", "material", 
            "color_options", "rating", "reviews", "availability",
            "shipping", "warranty", "return_policy", "images"
        ]
        
        prompt = f"""Analyze this product page and extract detailed information:

**URL:** {url}

**Extract these fields:**
{', '.join(fields)}

Return as JSON with all available information. If a field is not found on the page, set to null.

{{
  "name": "...",
  "brand": "...",
  "price": {{"amount": 0.0, "currency": "CAD"}},
  "dimensions": {{"width_in": 0, "depth_in": 0, "height_in": 0}},
  "material": "...",
  "color_options": ["...", "..."],
  "rating": 0.0,
  "review_count": 0,
  "in_stock": true,
  "shipping_cost": 0,
  "estimated_delivery_days": 0,
  "warranty": "...",
  "return_policy": "...",
  "product_images": ["url1", "url2"]
}}"""

        try:
            response = await self.client.generate_content([prompt, url])
            
            from utils.json_parser import extract_json_from_response
            product_data = extract_json_from_response(response.text)
            
            logger.info(f"✅ Product analysis: {product_data.get('name')} - ${product_data.get('price', {}).get('amount')}")
            
            return product_data
            
        except Exception as e:
            logger.error(f"❌ Product URL analysis failed: {e}")
            return {"error": str(e), "url": url}


# ============================================================================
# HITL (Human-in-the-Loop) Tool
# ============================================================================

class PurchaseApprovalTool:
    """
    Tool wrapper for purchase approval with HITL.
    
    Based on Google ADK safety-plugins sample:
    - Requires user confirmation for purchases > threshold
    - Suspends agent execution until approval
    - Presents formatted purchase order
    """
    
    def __init__(self, threshold_cad: float = 100.0):
        self.threshold = threshold_cad
        self.name = "purchase_approval"
    
    def requires_confirmation(self, purchase_order: PurchaseOrder) -> bool:
        """Check if this purchase requires HITL"""
        return purchase_order.total_cad > self.threshold
    
    def format_confirmation_request(self, purchase_order: PurchaseOrder) -> Dict[str, Any]:
        """
        Format purchase order for user approval UI.
        
        Returns:
            {
                "type": "hitl_confirmation",
                "action": "purchase_approval",
                "data": {formatted order details},
                "options": ["approve", "reject", "modify"]
            }
        """
        return {
            "type": "hitl_confirmation",
            "action": "purchase_approval",
            "data": {
                "order_id": purchase_order.order_id,
                "vendor": purchase_order.vendor_name,
                "items": [
                    {
                        "name": m.item_name,
                        "quantity": f"{m.quantity_needed:.1f} {m.unit}",
                        "unit_price": f"${m.unit_price_cad:.2f}",
                        "total": f"${m.total_cost_cad:.2f}"
                    }
                    for m in purchase_order.materials
                ],
                "subtotal": f"${purchase_order.subtotal_cad:.2f}",
                "tax": f"${purchase_order.tax_cad:.2f}",
                "shipping": f"${purchase_order.shipping_cad:.2f}",
                "total": f"${purchase_order.total_cad:.2f}",
                "delivery": purchase_order.estimated_delivery_date
            },
            "options": ["approve", "reject", "modify"],
            "message": f"Please review and approve this ${purchase_order.total_cad:.2f} purchase order."
        }


# ============================================================================
# Testing
# ============================================================================

# ============================================================================
# Singleton Instance
# ============================================================================

# Global singleton instance
_sourcing_agent: Optional[SourcingAgent] = None


def get_sourcing_agent() -> SourcingAgent:
    """
    Get or create the singleton sourcing agent instance.

    Returns:
        SourcingAgent instance
    """
    global _sourcing_agent

    if _sourcing_agent is None:
        from adk_config import get_gemini_client
        from services.search_grounding_service import get_search_grounding_service

        gemini_client = get_gemini_client()
        search_tool = get_search_grounding_service(enabled=True)

        _sourcing_agent = SourcingAgent(
            gemini_client=gemini_client,
            search_tool=search_tool,
            enable_a2a=False  # A2A not yet implemented
        )
        logger.info("✅ Sourcing agent singleton initialized")

    return _sourcing_agent


# Create singleton instance for easy import
sourcing_agent = get_sourcing_agent()


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    import asyncio
    from models.project_state import ProjectState, ProjectPhase

    async def test_sourcing_agent():
        """Test the Sourcing Agent"""

        # Mock project state
        project = ProjectState(
            project_id="test-sourcing",
            session_id="session-sourcing",
            user_id="user-test",
            project_type="kitchen",
            user_prompt="Modern kitchen remodel",
            current_phase=ProjectPhase.SOURCING
        )

        # Mock BOM from Design Studio
        bom = [
            MaterialSpec(
                category="Flooring",
                item_name="Luxury Vinyl Plank - Modern Oak",
                sku="LVP-OAK-001",
                quantity_needed=120.0,
                unit="sqft",
                waste_factor=0.10
            ),
            MaterialSpec(
                category="Paint",
                item_name="Benjamin Moore Regal - White",
                quantity_needed=3.0,
                unit="gallon",
                waste_factor=0.05
            )
        ]

        # Initialize agent
        agent = SourcingAgent(gemini_client=None, search_tool=None, enable_a2a=False)  # Mock

        # Run sourcing
        results = await agent.run(project_state=project, bill_of_materials=bom)

        order = results["purchase_order"]

        print("Purchase Order Results:")
        print(f"  Order ID: {order.order_id}")
        print(f"  Materials: {len(order.materials)}")
        print(f"  Subtotal: ${order.subtotal_cad:.2f}")
        print(f"  Tax: ${order.tax_cad:.2f}")
        print(f"  Total: ${order.total_cad:.2f}")
        print(f"  Requires Approval: {order.requires_hitl_approval}")

        if order.requires_hitl_approval:
            approval_tool = PurchaseApprovalTool()
            confirmation = approval_tool.format_confirmation_request(order)
            print(f"\nHITL Confirmation Required:")
            print(f"  {confirmation['message']}")

    asyncio.run(test_sourcing_agent())
