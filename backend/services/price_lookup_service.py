"""
Price Lookup Service - Web Search Based
Uses web search to get general price ranges for materials
More reliable than web scraping which gets blocked
"""

import logging
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)


class SupplierLink:
    """Product link from a specific supplier"""
    def __init__(self, name: str, url: str, price: Optional[float] = None, 
                 in_stock: bool = False, logo_url: Optional[str] = None):
        self.name = name
        self.url = url
        self.price = price
        self.in_stock = in_stock
        self.logo_url = logo_url or f"/logos/{name.lower().replace(' ', '')}.png"
    
    def dict(self):
        return {
            "name": self.name,
            "url": self.url,
            "price": self.price,
            "in_stock": self.in_stock,
            "logo_url": self.logo_url
        }


class PriceSource:
    """Price information from a specific source"""
    def __init__(self, retailer: str, url: str, price: float, timestamp: datetime):
        self.retailer = retailer
        self.url = url
        self.price = price
        self.timestamp = timestamp
    
    def dict(self):
        return {
            "retailer": self.retailer,
            "url": self.url,
            "price": self.price,
            "timestamp": self.timestamp.isoformat()
        }


class MaterialPriceResult:
    """Complete pricing result for a material"""
    def __init__(self, material_name: str, quantity: str):
        self.material_name = material_name
        self.quantity = quantity
        self.actual_price_range: Optional[Dict[str, float]] = None
        self.supplier_links: List[SupplierLink] = []
        self.price_sources: List[PriceSource] = []
        self.last_updated: datetime = datetime.now()
        self.availability: str = "Unknown"
        self.estimated_price: Optional[float] = None  # Best estimate
    
    def dict(self):
        return {
            "material_name": self.material_name,
            "quantity": self.quantity,
            "actual_price_range": self.actual_price_range,
            "supplier_links": [s.dict() for s in self.supplier_links],
            "price_sources": [p.dict() for p in self.price_sources],
            "last_updated": self.last_updated.isoformat(),
            "availability": self.availability,
            "estimated_price": self.estimated_price
        }


class PriceLookupService:
    """Service for looking up material prices using web search"""
    
    def __init__(self):
        self.price_cache: Dict[str, MaterialPriceResult] = {}
        self.cache_ttl = timedelta(hours=24)
        # Import here to avoid circular dependency
        try:
            from tools.search_web import search_web
            self.search_web = search_web
        except:
            logger.warning("search_web tool not available, price lookup will use estimates")
            self.search_web = None
    
    async def lookup_material_price(
        self,
        material_name: str,
        quantity: str = "",
        location: str = "Vancouver, BC Canada"
    ) -> MaterialPriceResult:
        """
        Look up price estimate for a material using web search.
        
        Args:
            material_name: Name of the material (e.g., "laminate flooring")
            quantity: Quantity needed (optional)
            location: Location for pricing (default: Vancouver, BC)
        
        Returns:
            MaterialPriceResult with estimated prices and links
        """
        cache_key = f"{material_name}:{location}"
        
        # Check cache
        if cache_key in self.price_cache:
            cached = self.price_cache[cache_key]
            if datetime.now() - cached.last_updated < self.cache_ttl:
                logger.info(f"✅ Using cached price for {material_name}")
                return cached
        
        logger.info(f"🔍 Looking up prices for: {material_name}")
        
        result = MaterialPriceResult(material_name, quantity)
        
        # Use web search to get general pricing info
        if self.search_web:
            try:
                search_query = f"buy {material_name} price {location} Home Depot Lowes Rona"
                search_results = await self._search_for_prices(search_query)
                
                if search_results:
                    # Extract price estimates from search summary
                    prices = self._extract_prices_from_text(search_results)
                    
                    if prices:
                        result.actual_price_range = {
                            "min": min(prices),
                            "max": max(prices),
                            "avg": sum(prices) / len(prices)
                        }
                        result.estimated_price = result.actual_price_range["avg"]
                        result.availability = "Check local stores"
                        
                        # Add generic supplier links
                        result.supplier_links = [
                            SupplierLink("Home Depot", f"https://www.homedepot.ca/search?q={material_name}", None, False),
                            SupplierLink("Lowe's", f"https://www.lowes.ca/search?q={material_name}", None, False),
                            SupplierLink("Rona", f"https://www.rona.ca/en/search/{material_name}", None, False)
                        ]
                        
                        if result.actual_price_range:
                            logger.info(f"✅ Price range ${result.actual_price_range.get('min', 0):.2f} - ${result.actual_price_range.get('max', 0):.2f}")
                    else:
                        result.availability = "Price estimate unavailable"
                        logger.warning(f"⚠️ Could not extract prices for {material_name}")
            except Exception as e:
                logger.error(f"❌ Error in web search: {str(e)}")
                result.availability = "Price lookup failed"
        else:
            # Fallback: provide generic estimates
            result.estimated_price = self._get_fallback_estimate(material_name)
            result.availability = "Estimate only - check stores"
        
        # Cache result
        self.price_cache[cache_key] = result
        
        return result
    
    async def _search_for_prices(self, query: str) -> Optional[str]:
        """Use web search to find pricing information"""
        try:
            # This will use the agent's search_web capability
            # We'll need to call this through an agent context
            # For now, return None and we'll implement proper integration
            return None
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return None
    
    def _extract_prices_from_text(self, text: str) -> List[float]:
        """Extract price values from text"""
        prices = []
        
        # Find patterns like $123.99, $1,234.56, CAD $123, etc.
        price_patterns = [
            r'\$(\d{1,3}(?:,\d{3})*\.?\d{0,2})',  # $1,234.56
            r'(?:CAD|USD)\s*\$?(\d{1,3}(?:,\d{3})*\.?\d{0,2})',  # CAD $123
            r'(\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*(?:CAD|dollars?)',  # 123 CAD
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    clean_price = float(match.replace(',', ''))
                    # Filter realistic prices
                    if 5 < clean_price < 50000:
                        prices.append(clean_price)
                except ValueError:
                    continue
        
        return prices[:10]  # Top 10 prices found
    
    def _get_fallback_estimate(self, material_name: str) -> Optional[float]:
        """Provide rough fallback estimates based on material type"""
        material_lower = material_name.lower()
        
        # Common material categories and typical price ranges
        estimates = {
            'lumber': 50.0,
            'flooring': 3.5,  # per sq ft
            'tile': 4.0,  # per sq ft
            'carpet': 25.0,  # per sq yard
            'paint': 45.0,  # per gallon
            'drywall': 12.0,  # per sheet
            'insulation': 15.0,  # per bag
            'cement': 8.0,  # per bag
            'grout': 15.0,  # per bag
            'adhesive': 25.0,  # per container
        }
        
        for category, price in estimates.items():
            if category in material_lower:
                return price
        
        return None  # No estimate available
    
    async def batch_lookup_prices(
        self,
        materials: List[Dict[str, str]],
        location: str = "Vancouver, BC Canada"
    ) -> List[MaterialPriceResult]:
        """
        Look up prices for multiple materials concurrently.
        
        Args:
            materials: List of dicts with 'item' and 'quantity' keys
            location: Location for pricing
        
        Returns:
            List of MaterialPriceResult objects
        """
        tasks = []
        for material in materials:
            tasks.append(self.lookup_material_price(
                material_name=material.get('item', ''),
                quantity=material.get('quantity', ''),
                location=location
            ))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = []
        for result in results:
            if isinstance(result, MaterialPriceResult):
                valid_results.append(result)
            else:
                logger.error(f"Error in batch lookup: {result}")
        
        return valid_results


# Global service instance
price_lookup_service = PriceLookupService()
