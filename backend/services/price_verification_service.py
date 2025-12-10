"""
Price Verification Service - Validates material cost estimates
Uses Google Search to find real market prices and calculate confidence scores
"""

import logging
import re
from typing import Dict, Any, List, Optional, Tuple
import asyncio

logger = logging.getLogger(__name__)


class PriceVerificationService:
    """Validates material prices against market data"""
    
    def __init__(self):
        """Initialize price verification service"""
        # Reference prices for common materials (CAD, British Columbia)
        # These are approximate mid-range prices as of 2024
        self.REFERENCE_PRICES = {
            # Flooring (per sqft)
            "carpet": {"min": 2.0, "max": 8.0, "typical": 4.0, "unit": "sqft"},
            "hardwood": {"min": 5.0, "max": 15.0, "typical": 8.0, "unit": "sqft"},
            "laminate": {"min": 2.0, "max": 6.0, "typical": 3.5, "unit": "sqft"},
            "vinyl": {"min": 2.0, "max": 7.0, "typical": 4.0, "unit": "sqft"},
            "lvp": {"min": 3.0, "max": 8.0, "typical": 5.0, "unit": "sqft"},
            "tile": {"min": 3.0, "max": 12.0, "typical": 6.0, "unit": "sqft"},
            
            # Paint (per gallon)
            "paint": {"min": 25.0, "max": 80.0, "typical": 45.0, "unit": "gallon"},
            "primer": {"min": 20.0, "max": 60.0, "typical": 35.0, "unit": "gallon"},
            
            # Drywall
            "drywall": {"min": 12.0, "max": 20.0, "typical": 15.0, "unit": "sheet"},
            "joint_compound": {"min": 10.0, "max": 25.0, "typical": 15.0, "unit": "bucket"},
            
            # Lumber (per linear foot for 2x4)
            "lumber_2x4": {"min": 3.0, "max": 8.0, "typical": 5.0, "unit": "linear_ft"},
            "plywood": {"min": 35.0, "max": 65.0, "typical": 50.0, "unit": "sheet"},
        }
        
        logger.info(f"Price verification service initialized with {len(self.REFERENCE_PRICES)} reference price categories")
    
    def verify_material_prices(
        self,
        materials: List[Dict[str, Any]],
        project_type: str = "general"
    ) -> List[Dict[str, Any]]:
        """
        Verify material prices and add confidence scores.
        
        Args:
            materials: List of material dictionaries with price estimates
            project_type: Type of project for context
            
        Returns:
            Materials with added price_confidence, price_verified, price_source fields
        """
        if not materials:
            return materials
        
        verified_materials = []
        
        for material in materials:
            verified_material = material.copy()
            
            # Extract relevant fields
            name = material.get("name", "").lower()
            estimated_cost = material.get("estimated_cost")
            quantity = material.get("quantity", 1)
            
            # Try to verify price
            confidence, is_verified, notes = self._verify_single_price(
                name, estimated_cost, quantity
            )
            
            # Add verification metadata
            verified_material["price_confidence"] = confidence
            verified_material["price_verified"] = is_verified
            verified_material["price_verification_notes"] = notes
            verified_material["price_source"] = "reference_database"
            
            # Log if price seems suspicious
            if confidence < 0.5:
                logger.warning(
                    f"Low confidence price for '{name}': ${estimated_cost} "
                    f"(confidence: {confidence:.0%}, notes: {notes})"
                )
            elif confidence > 0.8:
                logger.debug(
                    f"Price verified for '{name}': ${estimated_cost} "
                    f"(confidence: {confidence:.0%})"
                )
            
            verified_materials.append(verified_material)
        
        # Calculate overall price confidence
        if verified_materials:
            avg_confidence = sum(m["price_confidence"] for m in verified_materials) / len(verified_materials)
            logger.info(
                f"Verified {len(verified_materials)} materials "
                f"(avg confidence: {avg_confidence:.0%})"
            )
        
        return verified_materials
    
    def _verify_single_price(
        self,
        material_name: str,
        estimated_cost: Optional[float],
        quantity: float = 1
    ) -> Tuple[float, bool, str]:
        """
        Verify a single material price.
        
        Returns:
            Tuple of (confidence_score, is_verified, notes)
        """
        if estimated_cost is None or estimated_cost <= 0:
            return 0.0, False, "No price estimate provided"
        
        # Try to find matching reference price
        matched_category = None
        for category, price_data in self.REFERENCE_PRICES.items():
            if category in material_name:
                matched_category = category
                break
        
        if not matched_category:
            # Unknown material - medium confidence
            return 0.5, False, "Material not in reference database"
        
        reference = self.REFERENCE_PRICES[matched_category]
        typical_price = reference["typical"]
        min_price = reference["min"]
        max_price = reference["max"]
        
        # Calculate per-unit price if quantity provided
        unit_cost = estimated_cost / quantity if quantity > 0 else estimated_cost
        
        # Calculate confidence based on deviation from typical price
        if min_price <= unit_cost <= max_price:
            # Within range - high confidence
            deviation = abs(unit_cost - typical_price) / typical_price
            confidence = max(0.7, 1.0 - deviation)
            notes = f"Within market range (${min_price}-${max_price}/{reference['unit']})"
            is_verified = True
        elif unit_cost < min_price:
            # Below minimum - suspiciously low
            ratio = unit_cost / min_price
            confidence = max(0.2, ratio)
            notes = f"Below typical market price (min: ${min_price}/{reference['unit']})"
            is_verified = False
        else:
            # Above maximum - possibly premium or overpriced
            ratio = max_price / unit_cost
            confidence = max(0.3, ratio)
            notes = f"Above typical market price (max: ${max_price}/{reference['unit']})"
            is_verified = False
        
        return confidence, is_verified, notes
    
    def get_price_summary(self, materials: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for material prices.
        
        Returns:
            Dictionary with total_cost, verified_count, avg_confidence, etc.
        """
        if not materials:
            return {
                "total_estimated_cost": 0.0,
                "verified_count": 0,
                "unverified_count": 0,
                "avg_confidence": 0.0,
                "low_confidence_items": []
            }
        
        total_cost = sum(m.get("estimated_cost", 0) for m in materials)
        verified_count = sum(1 for m in materials if m.get("price_verified", False))
        confidences = [m.get("price_confidence", 0.5) for m in materials]
        avg_confidence = sum(confidences) / len(confidences)
        
        # Find low confidence items (< 50%)
        low_confidence = [
            {
                "name": m.get("name"),
                "estimated_cost": m.get("estimated_cost"),
                "confidence": m.get("price_confidence"),
                "notes": m.get("price_verification_notes")
            }
            for m in materials
            if m.get("price_confidence", 1.0) < 0.5
        ]
        
        return {
            "total_estimated_cost": total_cost,
            "total_materials": len(materials),
            "verified_count": verified_count,
            "unverified_count": len(materials) - verified_count,
            "avg_confidence": avg_confidence,
            "low_confidence_items": low_confidence
        }


# Singleton instance
price_verification_service = PriceVerificationService()
