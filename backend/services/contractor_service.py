"""
Contractor Service - Contractor search and matching

Finds contractors using web search, provides quote validation, and matches based on project needs.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import random

from config import settings

logger = logging.getLogger(__name__)


class ContractorService:
    """Service for finding and matching contractors."""
    
    def __init__(self):
        """Initialize contractor service."""
        logger.info("Contractor service initialized")
    
    async def search_contractors(
        self,
        location: str,
        specialty: Optional[str] = None,
        urgency: Optional[str] = None,
        budget_range: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for contractors based on criteria.
        
        Args:
            location: Location (city, zip code)
            specialty: Contractor specialty (plumbing, electrical, general, etc.)
            urgency: Urgency level (IMMEDIATE, 24_HOURS, THIS_WEEK)
            budget_range: Budget range ($, $$, $$$, $$$$)
            
        Returns:
            List of contractor profiles
        """
        try:
            # TODO: Integrate with Google Places API or search_web
            # For now, return realistic demo data
            
            contractors = self._get_demo_contractors(location, specialty)
            
            # Filter by availability based on urgency
            if urgency == "IMMEDIATE":
                contractors = [c for c in contractors if c.get("emergency_available")]
            
            # Sort by rating
            contractors.sort(key=lambda x: x.get("rating", 0), reverse=True)
            
            logger.info(f"Found {len(contractors)} contractors for {location}")
            return contractors[:20]  # Top 20 results
            
        except Exception as e:
            logger.error(f"Contractor search failed: {str(e)}")
            return []
    
    def _get_demo_contractors(
        self,
        location: str,
        specialty: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Generate realistic demo contractor data."""
        
        specialties_map = {
            "plumbing": ["Plumbing", "Drain Cleaning", "Water Heater"],
            "electrical": ["Electrical", "Wiring", "Panel Upgrades"],
            "general": ["General Contracting", "Renovations", "Remodeling"],
            "hvac": ["HVAC", "Heating", "Cooling"],
            "roofing": ["Roofing", "Gutters", "Siding"]
        }
        
        contractor_names = [
            "ABC Contractors", "Pro Home Services", "Elite Renovations",
            "Quality Build Co", "Expert Home Repair", "Master Craftsmen",
            "Precision Contractors", "Reliable Home Services", "Summit Builders",
            "Apex Home Solutions", "Premier Renovations", "Craftsman Pro",
            "Urban Home Experts", "Northwest Contractors", "Pacific Builders"
        ]
        
        contractors = []
        
        for i, name in enumerate(contractor_names):
            rating = round(random.uniform(4.2, 5.0), 1)
            reviews = random.randint(45, 350)
            experience_years = random.randint(5, 25)
            
            # Determine specialties
            if specialty and specialty.lower() in specialties_map:
                contractor_specialties = specialties_map[specialty.lower()]
            else:
                contractor_specialties = random.sample(
                    ["Kitchen", "Bathroom", "Flooring", "Painting", "Drywall", "Electrical", "Plumbing"],
                    k=random.randint(2, 4)
                )
            
            verified = random.choice([True, True, True, False])  # 75% verified
            emergency = i < 5  # First 5 offer emergency services
            
            contractors.append({
                "contractor_id": f"cont_{i+1:04d}",
                "name": name,
                "subtitle": f"{contractor_specialties[0]} Specialists",
                "location": location,
                "distance_miles": round(random.uniform(2.5, 15.0), 1),
                "rating": rating,
                "review_count": reviews,
                "experience_years": experience_years,
                "specialties": contractor_specialties,
                "price_tier": random.choice(["$$", "$$$", "$$$$"]),
                "verified": verified,
                "licensed": True,
                "insured": True,
                "emergency_available": emergency,
                "response_time": "< 2 hours" if emergency else "< 24 hours",
                "contact": {
                    "phone": f"(206) {random.randint(200,999)}-{random.randint(1000,9999)}",
                    "email": f"contact@{name.lower().replace(' ', '')}.com"
                }
            })
        
        return contractors
    
    async def get_contractor_details(
        self,
        contractor_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get detailed contractor profile.
        
        Args:
            contractor_id: Contractor identifier
            
        Returns:
            Detailed contractor profile or None
        """
        # TODO: Fetch from database or external API
        # For now, return demo data
        return {
            "contractor_id": contractor_id,
            "name": "ABC Contractors",
            "about": "Family-owned business serving the Seattle area for over 15 years.",
            "portfolio": [
                {"project": "Kitchen Remodel", "budget": "$25,000", "duration": "4 weeks"},
                {"project": "Bathroom Renovation", "budget": "$12,000", "duration": "2 weeks"}
            ],
            "certifications": ["Licensed", "Bonded", "Insured"],
            "awards": ["Best of HomeAdvisor 2023", "Angie's List Super Service 2022"]
        }
    
    async def validate_quote(
        self,
        quote_amount: float,
        project_type: str,
        scope: str
    ) -> Dict[str, Any]:
        """
        Validate if a contractor quote is fair based on market data.
        
        Args:
            quote_amount: Quoted price in CAD
            project_type: Type of project (kitchen, bathroom, etc.)
            scope: Scope description
            
        Returns:
            Validation result with market comparison
        """
        # Simplified market data (would use real pricing API in production)
        market_ranges = {
            "kitchen": {"low": 15000, "mid": 25000, "high": 45000, "unit": "total"},
            "bathroom": {"low": 8000, "mid": 15000, "high": 30000, "unit": "total"},
            "flooring": {"low": 3, "mid": 6, "high": 12, "unit": "sqft"},
            "painting": {"low": 2, "mid": 4, "high": 8, "unit": "sqft"}
        }
        
        market = market_ranges.get(project_type.lower(), {"low": 5000, "mid": 10000, "high": 20000})
        
        # Calculate position in range
        if quote_amount < market["low"]:
            assessment = "below_market"
            flag = "Unusually low - verify quality and completeness"
        elif quote_amount <= market["mid"]:
            assessment = "fair"
            flag = None
        elif quote_amount <= market["high"]:
            assessment = "above_average"
            flag = "Higher than average - ask for detailed breakdown"
        else:
            assessment = "expensive"
            flag = "Significantly above market - get second opinion"
        
        return {
            "quote_amount": quote_amount,
            "assessment": assessment,
            "market_range": {
                "low": market["low"],
                "mid": market["mid"],
                "high": market["high"]
            },
            "red_flag": flag,
            "confidence": 0.75
        }


# Global service instance
contractor_service = ContractorService()
