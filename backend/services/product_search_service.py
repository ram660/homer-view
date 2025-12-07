"""
Product Search Service
Uses Google Search to find product purchase links
"""

import logging
from typing import List, Dict, Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


class ProductSearchService:
    """Service to find product purchase links using Google Search"""
    
    def __init__(self):
        """Initialize product search service"""
        from config import settings
        self.settings = settings
        self.client = genai.Client(api_key=settings.gemini_api_key)
        logger.info("Product Search Service initialized")
    
    async def search_product_links(
        self,
        materials_needed: List[Dict[str, Any]],
        location: str = "Vancouver, BC"
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Generate instant product purchase links for each material
        
        Args:
            materials_needed: List of materials from cost analysis
            location: User location for local retailers
            
        Returns:
            Dictionary mapping material names to product links
        """
        try:
            product_links = {}
            
            for material in materials_needed[:10]:  # Limit to avoid too many links
                material_name = material.get('material', '')
                
                logger.info(f"Generating product links for: {material_name}")
                
                # Generate instant links (no API calls!)
                links = self._generate_instant_product_links(material_name, location)
                product_links[material_name] = links
            
            logger.info(f"Generated product links for {len(product_links)} materials")
            return product_links
            
        except Exception as e:
            logger.error(f"Product link generation error: {str(e)}")
            return {}
    
    def _generate_instant_product_links(
        self,
        material_name: str,
        location: str
    ) -> List[Dict[str, Any]]:
        """Generate product links instantly without API calls"""
        import urllib.parse
        
        # URL-encode the material name
        encoded = urllib.parse.quote(material_name)
        # Format for Lowe's (replace spaces with dashes)
        lowes_format = material_name.replace(' ', '-').lower()
        # Format for Rona (replace spaces with dashes)
        rona_format = material_name.replace(' ', '-').lower()
        
        return [
            {
                'url': f"https://www.homedepot.ca/search?q={encoded}#!q={encoded}",
                'title': f"{material_name}",
                'retailer': 'Home Depot'
            },
            {
                'url': f"https://www.rona.ca/webapp/wcs/stores/servlet/RonaAjaxCatalogSearchView?urlLangId=-1&catalogId=10051&searchKey=RonaEN&langId=-1&storeId=10151&keywords={rona_format}",
                'title': f"{material_name}",
                'retailer': 'Rona'
            },
            {
                'url': f"https://www.lowes.com/search?searchTerm={lowes_format}",
                'title': f"{material_name}",
                'retailer': "Lowe's"
            },
            {
                'url': f"https://www.amazon.ca/s?k={encoded}",
                'title': f"{material_name}",
                'retailer': 'Amazon'
            }
        ]


# Singleton instance
product_search_service = ProductSearchService()
