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
            logger.info(f"{self.name} initialized with A2A vendor network (multi-vendor pricing)")
        else:
            self.vendor_network = None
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
        agent = SourcingAgent(gemini_client=None, search_tool=None)  # Mock
        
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
