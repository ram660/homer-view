"""
Product recommendation service for finding tools and materials with buy links.
Provides mock data initially, ready for real API integration later.
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class ProductService:
    """Service for finding purchasable products for DIY projects."""
    
    RETAILER_PRIORITIES = ["Home Depot", "Lowe's", "Amazon", "Ace Hardware"]
    
    def __init__(self):
        """Initialize product service."""
        logger.info("Product recommendation service initialized")
    
    async def find_tools(self, tool_names: List[str], project_type: str) -> List[Dict]:
        """
        Find purchasable tools with prices and buy links.
        
        Args:
            tool_names: List of tool names needed
            project_type: Type of project for context
            
        Returns:
            List of tool product dictionaries
        """
        products = []
        
        for tool_name in tool_names:
            # Mock product data - TODO: Replace with real API calls
            product = self._get_mock_tool_product(tool_name, project_type)
            products.append(product)
        
        logger.info(f"Found {len(products)} tool products")
        return products
    
    async def find_materials(self, material_names: List[str], project_type: str) -> List[Dict]:
        """
        Find purchasable materials with prices and buy links.
        
        Args:
            material_names: List of material names needed
            project_type: Type of project for context
            
        Returns:
            List of material product dictionaries
        """
        products = []
        
        for material_name in material_names:
            # Mock product data - TODO: Replace with real API calls
            product = self._get_mock_material_product(material_name, project_type)
            products.append(product)
        
        logger.info(f"Found {len(products)} material products")
        return products
    
    def _get_mock_tool_product(self, tool_name: str, project_type: str) -> Dict:
        """Generate mock tool product data."""
        # Realistic pricing based on common tools
        tool_prices = {
            "drill": 79.99,
            "jigsaw": 89.99,
            "tape measure": 12.99,
            "level": 19.99,
            "screwdriver set": 24.99,
            "paint roller": 8.99,
            "paint brush set": 14.99,
            "wire stripper": 18.99,
            "voltage tester": 22.99,
            "pipe wrench": 24.99,
            "utility knife": 9.99,
            "hammer": 16.99,
            "circular saw": 129.99,
        }
        
        # Find best match for tool name
        tool_lower = tool_name.lower()
        price = 24.99  # default
        for key, val in tool_prices.items():
            if key in tool_lower:
                price = val
                break
        
        return {
            "name": tool_name,
            "price": price,
            "buy_url": f"https://www.homedepot.com/s/{tool_name.replace(' ', '%20')}",
            "retailer": "Home Depot",
            "image_url": f"https://via.placeholder.com/200x200?text={tool_name.replace(' ', '+')}",
            "rating": 4.5,
            "review_count": 1234,
            "in_stock": True,
            "rental_available": price > 50,  # Expensive tools can be rented
            "rental_price_per_day": round(price * 0.1, 2) if price > 50 else None
        }
    
    def _get_mock_material_product(self, material_name: str, project_type: str) -> Dict:
        """Generate mock material product data."""
        # Realistic pricing for common materials
        material_prices = {
            "paint": 34.99,
            "primer": 24.99,
            "tape": 7.99,
            "screws": 8.99,
            "sandpaper": 6.99,
            "caulk": 5.99,
            "grout": 12.99,
            "tile": 2.99,  # per sqft
            "wood": 15.99,  # per board
            "drywall": 12.99,  # per sheet
        }
        
        # Find best match
        material_lower = material_name.lower()
        price = 15.99  # default
        unit = "each"
        
        for key, val in material_prices.items():
            if key in material_lower:
                price = val
                if key == "tile":
                    unit = "sqft"
                elif key == "wood":
                    unit = "board"
                elif key == "drywall":
                    unit = "sheet"
                break
        
        # Extract quantity if present in name
        quantity = "1"
        if "gallon" in material_lower:
            quantity = "1 gallon"
        elif "quart" in material_lower:
            quantity = "1 quart"
        elif "box" in material_lower:
            quantity = "1 box"
        elif "roll" in material_lower:
            quantity = "1 roll"
        
        return {
            "name": material_name,
            "quantity": quantity,
            "price": price,
            "unit": unit,
            "buy_url": f"https://www.homedepot.com/s/{material_name.replace(' ', '%20')}",
            "retailer": "Home Depot",
            "image_url": f"https://via.placeholder.com/200x200?text={material_name.replace(' ', '+')}",
            "rating": 4.3,
            "review_count": 856,
            "in_stock": True,
            "alternatives": [
                {
                    "retailer": "Lowe's",
                    "price": round(price * 1.05, 2),  # Slightly different pricing
                    "buy_url": f"https://www.lowes.com/search?searchTerm={material_name.replace(' ', '+')}"
                }
            ]
        }


# Singleton instance
_product_service: Optional[ProductService] = None


def get_product_service() -> ProductService:
    """Get or create product service singleton."""
    global _product_service
    
    if _product_service is None:
        _product_service = ProductService()
    
    return _product_service
