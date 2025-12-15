"""
A2A (Agent-to-Agent) Vendor Integration - Proof of Concept

Demonstrates how to integrate with vendor A2A servers for real-time pricing,
inventory, and ordering capabilities.

Based on A2A Protocol: https://a2a-protocol.org/latest/
"""

import logging
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import datetime

from models.project_state import MaterialSpec, PurchaseOrder

logger = logging.getLogger(__name__)


class A2AClient:
    """
    Generic A2A client for communicating with vendor agents.
    
    A2A Protocol provides standardized way to:
    - Query product catalogs
    - Check real-time inventory
    - Get current pricing
    - Create purchase orders
    """
    
    def __init__(self, endpoint_url: str, api_key: Optional[str] = None):
        """
        Initialize A2A client for a vendor.
        
        Args:
            endpoint_url: Vendor's A2A server endpoint
            api_key: Optional API key for authentication
        """
        self.endpoint = endpoint_url
        self.api_key = api_key
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, *args):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def query_product(
        self,
        sku: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Query vendor for product information.
        
        Args:
            sku: Product SKU if known
            description: Natural language product description
            category: Product category (e.g., "flooring", "paint")
            
        Returns:
            A2A response with product details, pricing, availability
        """
        payload = {
            "action": "query_product",
            "params": {
                "sku": sku,
                "description": description,
                "category": category,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            async with self.session.post(
                f"{self.endpoint}/query",
                json=payload,
                headers=headers
            ) as response:
                response.raise_for_status()
                return await response.json()
        
        except aiohttp.ClientError as e:
            logger.error(f"A2A query failed for {self.endpoint}: {e}")
            return {"error": str(e), "status": "failed"}
    
    async def check_inventory(self, sku: str, location: str) -> Dict[str, Any]:
        """
        Check real-time inventory at specific location.
        
        Args:
            sku: Product SKU
            location: Store location / zip code
            
        Returns:
            {
                "in_stock": bool,
                "quantity_available": int,
                "next_shipment_date": str,
                "location": str
            }
        """
        payload = {
            "action": "check_inventory",
            "params": {
                "sku": sku,
                "location": location,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            async with self.session.post(
                f"{self.endpoint}/inventory",
                json=payload,
                headers=headers
            ) as response:
                response.raise_for_status()
                return await response.json()
        
        except aiohttp.ClientError as e:
            logger.error(f"A2A inventory check failed: {e}")
            return {"in_stock": False, "error": str(e)}


class A2AVendorNetwork:
    """
    Manages connections to multiple vendor A2A servers.
    
    Benefits:
    - Parallel price comparison across vendors
    - Real-time inventory aggregation
    - Fallback if one vendor is down
    """
    
    def __init__(self):
        """Initialize vendor network"""
        self.vendors = {}
        self._register_vendors()
    
    def _register_vendors(self):
        """
        Register known vendor A2A endpoints.
        
        NOTE: These are EXAMPLE endpoints. In production:
        1. Check if vendor has published A2A endpoint
        2. Obtain API keys via vendor developer portal
        3. Handle vendor-specific authentication
        """
        # Example: Home Depot (hypothetical A2A endpoint)
        self.vendors["home_depot"] = {
            "name": "Home Depot",
            "endpoint": "https://api.homedepot.com/a2a/v1",
            "api_key": None,  # Would come from config/env
            "categories": ["flooring", "paint", "tools", "lumber"],
        }
        
        # Example: Lowe's (hypothetical)
        self.vendors["lowes"] = {
            "name": "Lowe's",
            "endpoint": "https://api.lowes.com/a2a/v1",
            "api_key": None,
            "categories": ["flooring", "paint", "appliances"],
        }
        
        # Example: Rona (Canadian, hypothetical)
        self.vendors["rona"] = {
            "name": "Rona",
            "endpoint": "https://api.rona.ca/a2a/v1",
            "api_key": None,
            "categories": ["flooring", "paint", "hardware"],
        }
        
        logger.info(f"Registered {len(self.vendors)} A2A vendor endpoints")
    
    async def get_best_price(
        self,
        material_spec: MaterialSpec,
query_vendors: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Query multiple vendors in parallel and return best price.
        
        Args:
            material_spec: Material specification to price
            location: Delivery/pickup location (zip code)
            query_vendors: Optional list of vendor IDs to query (default: all)
            
        Returns:
            {
                "best_vendor": str,
                "best_price": float,
                "in_stock": bool,
                "all_prices": List[Dict],
                "savings": float  # vs highest price
            }
        """
        import asyncio
        
        vendors_to_query = query_vendors or list(self.vendors.keys())
        logger.info(f"🔍 Querying {len(vendors_to_query)} vendors for: {material_spec.item_name}")
        
        # Create A2A query tasks for all vendors
        tasks = []
        for vendor_id in vendors_to_query:
            vendor_config = self.vendors[vendor_id]
            task = self._query_vendor(vendor_id, vendor_config, material_spec)
            tasks.append(task)
        
        # Execute all queries in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter successful results
        valid_results = [
            r for r in results 
            if not isinstance(r, Exception) and "error" not in r
        ]
        
        if not valid_results:
            logger.warning("No vendor responded successfully")
            return {
                "error": "No vendors available",
                "best_vendor": material_spec.vendor_name,
                "best_price": material_spec.unit_price_cad or 0.0,
                "in_stock": False
            }
        
        # Find best price
        best_result = min(valid_results, key=lambda x: x.get("price", float('inf')))
        highest_price = max(r.get("price", 0) for r in valid_results)
        
        savings = highest_price - best_result.get("price", 0)
        
        return {
            "best_vendor": best_result.get("vendor"),
            "best_price": best_result.get("price"),
            "in_stock": best_result.get("in_stock", False),
            "all_prices": valid_results,
            "savings": savings,
            "savings_pct": (savings / highest_price * 100) if highest_price > 0 else 0
        }
    
    async def _query_vendor(
        self,
        vendor_id: str,
        vendor_config: Dict,
        material_spec: MaterialSpec
    ) -> Dict[str, Any]:
        """Query a single vendor via A2A"""
        try:
            async with A2AClient(
                vendor_config["endpoint"],
                vendor_config.get("api_key")
            ) as client:
                
                # Query product
                result = await client.query_product(
                    sku=material_spec.sku,
                    description=material_spec.item_name,
                    category=material_spec.category
                )
                
                # Check inventory
                if "product" in result and material_spec.zip_code:
                    inventory = await client.check_inventory(
                        result["product"]["sku"],
                        material_spec.zip_code
                    )
                    result["inventory"] = inventory
                
                # Normalize response
                return {
                    "vendor": vendor_config["name"],
                    "vendor_id": vendor_id,
                    "price": result.get("product", {}).get("price", 0.0),
                    "in_stock": result.get("inventory", {}).get("in_stock", False),
                    "sku": result.get("product", {}).get("sku"),
                    "url": result.get("product", {}).get("url"),
                }
        
        except Exception as e:
            logger.error(f"Failed to query {vendor_id}: {e}")
            return {"error": str(e), "vendor": vendor_config["name"]}


# ============================================================================
# Example Usage
# ============================================================================

async def demo_a2a_pricing():
    """
    Demonstration of A2A vendor network for price comparison.
    
    In production, this would be called by SourcingAgent.
    """
    from models.project_state import MaterialSpec
    
    # Sample material to price
    material = MaterialSpec(
        category="Flooring",
        item_name="Luxury Vinyl Plank - Modern Oak",
        sku="LVP-OAK-001",
        quantity_needed=120.0,
        unit="sqft",
        waste_factor=0.10,
        vendor_name="Unknown",
        zip_code="V6B 1A1"  # Vancouver
    )
    
    # Initialize A2A network
    network = A2AVendorNetwork()
    
    # Get best price across all vendors
    result = await network.get_best_price(material)
    
    print("\n🏆 A2A Price Comparison Results:")
    print(f"  Best Vendor: {result['best_vendor']}")
    print(f"  Best Price: ${result['best_price']:.2f}/sqft")
    print(f"  In Stock: {result['in_stock']}")
    print(f"  Savings: ${result['savings']:.2f} ({result['savings_pct']:.1f}% vs highest)")
    print(f"\n  All Vendors:")
    for vendor_result in result.get("all_prices", []):
        print(f"    - {vendor_result['vendor']}: ${vendor_result['price']:.2f}/sqft")


if __name__ == "__main__":
    import asyncio
    asyncio.run(demo_a2a_pricing())
