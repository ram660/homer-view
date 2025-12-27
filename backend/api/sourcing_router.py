"""
Smart Sourcing API Router

Handles Studio Utilities tier - Smart Sourcing workflows using Gemini URL context.

Endpoints:
- /sourcing/multi-url-compare: Compare products from multiple URLs
- /sourcing/furniture-finder: Find purchasable furniture matching virtual staging
- /sourcing/product-analyze: Analyze single product URL

Uses Gemini's native URL context feature - no web scraping libraries needed!
"""

from fastapi import APIRouter, HTTPException, Body
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, HttpUrl
import logging
from datetime import datetime

from adk_agents.sourcing_agent import SourcingAgent

# Initialize router
router = APIRouter(prefix="/api/v1/sourcing", tags=["Smart Sourcing"])
logger = logging.getLogger(__name__)

# Initialize sourcing agent (will be properly injected in production)
sourcing_agent = SourcingAgent(gemini_client=None, search_tool=None, enable_a2a=False)


# ========================================================================
# Request/Response Models
# ========================================================================

class MultiURLCompareRequest(BaseModel):
    """Request model for multi-URL comparison"""
    product_urls: List[HttpUrl]
    comparison_criteria: Optional[List[str]] = None
    
    class Config:
        schema_extra = {
            "example": {
                "product_urls": [
                    "https://www.homedepot.com/p/Walker-Edison-Modern-Farmhouse-Coffee-Table/...",
                    "https://www.wayfair.com/furniture/pdp/coffee-table-...",
                    "https://www.amazon.ca/dp/B08..."
                ],
                "comparison_criteria": ["price", "dimensions", "reviews", "shipping"]
            }
        }


class FurnitureFinderRequest(BaseModel):
    """Request model for furniture finder"""
    item: str
    dimensions_m: Dict[str, float]  # {"width": 2.8, "depth": 1.6, "height": 0.85}
    style: Optional[str] = "modern"
    color: Optional[str] = None
    material: Optional[str] = None
    price_tier: Optional[str] = "medium"  # "budget", "medium", "luxury"
    budget_cad: Optional[float] = None
    max_results: Optional[int] = 5
    
    class Config:
        schema_extra = {
            "example": {
                "item": "sectional sofa",
                "dimensions_m": {"width": 2.8, "depth": 1.6, "height": 0.85},
                "style": "modern",
                "color": "gray fabric",
                "material": "fabric upholstery",
                "price_tier": "medium",
                "budget_cad": 1500,
                "max_results": 5
            }
        }


class ProductAnalyzeRequest(BaseModel):
    """Request model for single product analysis"""
    url: HttpUrl
    extract_fields: Optional[List[str]] = None
    
    class Config:
        schema_extra = {
            "example": {
                "url": "https://www.wayfair.com/furniture/pdp/...",
                "extract_fields": ["name", "price", "dimensions", "reviews", "shipping"]
            }
        }


# ========================================================================
# UTILITIES TIER: Smart Sourcing
# ========================================================================

@router.post("/multi-url-compare")
async def multi_url_compare(request: MultiURLCompareRequest):
    """
    **Multi-URL Product Comparison**
    
    Compare products from multiple retailer URLs using Gemini URL context.
    Extracts price, specs, reviews, and provides best value recommendation.
    
    **Supported Retailers:**
    - Home Depot (Canada/US)
    - Wayfair (Canada/US)
    - Amazon (Canada/US)
    - West Elm
    - CB2
    - Article
    - Any product page with structured data
    
    **How It Works:**
    1. Gemini loads each product URL directly (no web scraping)
    2. Extracts structured data: price, dimensions, reviews, availability
    3. Compares across all products
    4. Provides best value recommendation with reasoning
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/sourcing/multi-url-compare \\
      -H "Content-Type: application/json" \\
      -d '{
        "product_urls": [
          "https://www.homedepot.com/p/...",
          "https://www.wayfair.com/furniture/pdp/...",
          "https://www.amazon.ca/dp/..."
        ],
        "comparison_criteria": ["price", "reviews", "shipping"]
      }'
    ```
    
    **Response:**
    ```json
    {
      "products": [
        {
          "url": "https://www.wayfair.com/...",
          "name": "Modern Coffee Table",
          "brand": "Walker Edison",
          "price": {"amount": 349.99, "currency": "CAD"},
          "dimensions": {"width_in": 48, "depth_in": 24, "height_in": 18},
          "rating": 4.5,
          "review_count": 234,
          "in_stock": true,
          "shipping_cost": 0,
          "estimated_delivery_days": 5
        }
      ],
      "comparison_table": {
        "price": {"best": "Product 1", "range": "$299-$450"},
        "quality": {"best": "Product 2", "notes": "Higher quality materials"}
      },
      "recommendation": {
        "best_value": "Product 1",
        "reasoning": "Best balance of price, quality, and reviews",
        "runner_up": "Product 2"
      },
      "hidden_costs": ["Product 3 requires assembly tools ($25)"]
    }
    ```
    """
    logger.info(f"🔍 Multi-URL comparison: {len(request.product_urls)} URLs")
    start_time = datetime.now()
    
    try:
        # Convert Pydantic URLs to strings
        url_strings = [str(url) for url in request.product_urls]
        
        # Call sourcing agent with Gemini URL context
        comparison = await sourcing_agent.multi_url_comparison(
            product_urls=url_strings,
            comparison_criteria=request.comparison_criteria
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        return JSONResponse({
            **comparison,
            "metadata": {
                "urls_analyzed": len(url_strings),
                "criteria": request.comparison_criteria or ["all"],
                "generation_time_ms": duration_ms
            }
        })
        
    except Exception as e:
        logger.error(f"❌ Multi-URL comparison failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/furniture-finder")
async def furniture_finder(request: FurnitureFinderRequest):
    """
    **Furniture Finder**
    
    Find purchasable furniture matching specifications from virtual staging.
    
    **Workflow:**
    1. User virtually stages a room → IntakeVisionAgent identifies furniture
    2. Frontend sends furniture specs to this endpoint
    3. Gemini searches for real products matching specs
    4. Returns purchasable matches with URLs, prices, similarity scores
    
    **Use Cases:**
    - "I like this staged sofa, where can I buy it?"
    - "Find me a real coffee table matching this design"
    - "Shop the look" from virtually staged rooms
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/sourcing/furniture-finder \\
      -H "Content-Type: application/json" \\
      -d '{
        "item": "sectional sofa",
        "dimensions_m": {"width": 2.8, "depth": 1.6, "height": 0.85},
        "style": "modern",
        "color": "charcoal gray",
        "material": "fabric upholstery",
        "price_tier": "medium",
        "budget_cad": 1500,
        "max_results": 5
      }'
    ```
    
    **Response:**
    ```json
    [
      {
        "product_name": "Modern Sectional Sofa",
        "brand": "Article",
        "retailer": "Article.com",
        "url": "https://www.article.com/product/...",
        "price": {"amount": 1299.00, "currency": "CAD"},
        "dimensions": {"width_in": 110, "depth_in": 63, "height_in": 33},
        "material": "Performance fabric, solid wood frame",
        "color": "Thunder Gray",
        "style": "Mid-century modern",
        "rating": 4.6,
        "review_count": 487,
        "in_stock": true,
        "shipping_cost": 0,
        "estimated_delivery_days": 7,
        "similarity_score": 0.92,
        "match_notes": "Excellent match - dimensions within 5%, perfect style"
      }
    ]
    ```
    """
    logger.info(f"🪑 Furniture finder: {request.item}")
    start_time = datetime.now()
    
    try:
        # Build furniture specs dict
        furniture_specs = {
            "item": request.item,
            "dimensions_m": request.dimensions_m,
            "style": request.style,
            "color": request.color,
            "material": request.material,
            "price_tier": request.price_tier
        }
        
        # Call sourcing agent
        matches = await sourcing_agent.furniture_finder(
            furniture_specs=furniture_specs,
            budget_cad=request.budget_cad,
            style_preference=request.style,
            max_results=request.max_results
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        return JSONResponse({
            "matches": matches,
            "metadata": {
                "item_type": request.item,
                "budget_cad": request.budget_cad,
                "results_count": len(matches),
                "generation_time_ms": duration_ms
            }
        })
        
    except Exception as e:
        logger.error(f"❌ Furniture finder failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/product-analyze")
async def product_analyze(request: ProductAnalyzeRequest):
    """
    **Single Product Analysis**
    
    Analyze a single product URL for detailed information extraction.
    
    **Use Cases:**
    - Extract structured data from product pages
    - Validate product availability
    - Get detailed specifications
    - Compare before/after price changes
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/sourcing/product-analyze \\
      -H "Content-Type: application/json" \\
      -d '{
        "url": "https://www.wayfair.com/furniture/pdp/...",
        "extract_fields": ["name", "price", "dimensions", "reviews"]
      }'
    ```
    
    **Response:**
    ```json
    {
      "name": "Modern Coffee Table with Storage",
      "brand": "Walker Edison",
      "price": {"amount": 349.99, "currency": "CAD"},
      "dimensions": {"width_in": 48, "depth_in": 24, "height_in": 18},
      "material": "Solid wood with metal accents",
      "color_options": ["Walnut", "Oak", "White"],
      "rating": 4.5,
      "review_count": 234,
      "in_stock": true,
      "shipping_cost": 0,
      "estimated_delivery_days": 5,
      "warranty": "1-year manufacturer warranty",
      "return_policy": "30-day returns, free return shipping",
      "product_images": ["url1", "url2", "url3"]
    }
    ```
    """
    logger.info(f"📊 Analyzing product URL: {request.url}")
    start_time = datetime.now()
    
    try:
        # Call sourcing agent
        product_data = await sourcing_agent.product_url_analysis(
            url=str(request.url),
            extract_fields=request.extract_fields
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        return JSONResponse({
            **product_data,
            "metadata": {
                "url": str(request.url),
                "fields_requested": request.extract_fields or ["all"],
                "generation_time_ms": duration_ms
            }
        })
        
    except Exception as e:
        logger.error(f"❌ Product analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========================================================================
# Helper Endpoints
# ========================================================================

@router.get("/supported-retailers")
async def supported_retailers():
    """
    Get list of supported retailers for product analysis.
    
    **Response:**
    ```json
    {
      "retailers": [
        {
          "name": "Home Depot",
          "domains": ["homedepot.com", "homedepot.ca"],
          "categories": ["Building Materials", "Tools", "Home Decor"]
        },
        {
          "name": "Wayfair",
          "domains": ["wayfair.com", "wayfair.ca"],
          "categories": ["Furniture", "Home Decor", "Lighting"]
        }
      ]
    }
    ```
    """
    return JSONResponse({
        "retailers": [
            {
                "name": "Home Depot",
                "domains": ["homedepot.com", "homedepot.ca"],
                "categories": ["Building Materials", "Tools", "Home Decor", "Appliances"],
                "notes": "Best for construction materials and tools"
            },
            {
                "name": "Wayfair",
                "domains": ["wayfair.com", "wayfair.ca"],
                "categories": ["Furniture", "Home Decor", "Lighting", "Rugs"],
                "notes": "Wide furniture selection, frequent sales"
            },
            {
                "name": "Amazon",
                "domains": ["amazon.com", "amazon.ca"],
                "categories": ["Furniture", "Home Decor", "Tools", "Appliances"],
                "notes": "Fast shipping, extensive reviews"
            },
            {
                "name": "West Elm",
                "domains": ["westelm.com", "westelm.ca"],
                "categories": ["Furniture", "Home Decor", "Bedding"],
                "notes": "Modern/contemporary furniture, higher price point"
            },
            {
                "name": "CB2",
                "domains": ["cb2.com", "cb2.ca"],
                "categories": ["Furniture", "Home Decor", "Lighting"],
                "notes": "Modern/minimalist designs"
            },
            {
                "name": "Article",
                "domains": ["article.com"],
                "categories": ["Furniture", "Lighting", "Rugs"],
                "notes": "Direct-to-consumer, mid-century modern focus"
            },
            {
                "name": "Lowe's",
                "domains": ["lowes.com", "lowes.ca"],
                "categories": ["Building Materials", "Tools", "Appliances"],
                "notes": "Alternative to Home Depot"
            }
        ],
        "notes": "Gemini URL context works with any product page, not limited to these retailers"
    })
