"""
Material Intelligence Engine - Smart Material Strategy

Analyzes detected room materials vs tutorial requirements to generate:
- REUSE strategy: What existing materials can be kept/repurposed
- REMOVE strategy: What needs to be demolished/discarded
- BUY strategy: What new materials are needed
- Cost optimization through material reuse
- Alternative material suggestions
"""

import os
import re
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class MaterialAction(str, Enum):
    """Actions for materials."""
    REUSE = "reuse"
    REMOVE = "remove"
    BUY = "buy"
    UPGRADE = "upgrade"


@dataclass
class MaterialStrategy:
    """Material with recommended action."""
    material_name: str
    current_condition: Optional[str]
    action: MaterialAction
    reason: str
    cost_impact: float  # Negative = savings, Positive = cost
    alternative_options: List[str]


@dataclass
class MaterialPlan:
    """Complete material strategy for project."""
    reuse_items: List[Dict[str, Any]]
    remove_items: List[Dict[str, Any]]
    buy_items: List[Dict[str, Any]]
    total_savings: float
    total_new_cost: float
    sustainability_score: int  # 0-100
    recommendations: List[str]


class MaterialIntelligenceEngine:
    """Analyze and optimize material usage for renovations."""
    
    def __init__(self):
        """Initialize the engine."""
        # Material compatibility matrix
        self.material_compatibility = {
            'paint': ['walls', 'cabinets', 'trim', 'doors'],
            'tile': ['flooring', 'backsplash', 'shower'],
            'hardwood': ['flooring'],
            'laminate': ['flooring', 'countertops'],
            'granite': ['countertops'],
            'quartz': ['countertops'],
            'marble': ['countertops', 'backsplash'],
            'drywall': ['walls', 'ceiling'],
            'wood': ['cabinets', 'trim', 'shelving']
        }
        
        # Average costs per unit (CAD)
        self.material_costs = {
            'paint': 40,  # per gallon
            'tile': 5,  # per sq ft
            'hardwood': 8,  # per sq ft
            'laminate': 3,  # per sq ft
            'granite': 60,  # per sq ft
            'quartz': 70,  # per sq ft
            'marble': 50,  # per sq ft
            'drywall': 15,  # per sheet
            'cabinet': 150,  # per linear foot
            'countertop': 50  # per linear foot
        }
    
    def generate_material_strategy(
        self,
        room_analysis: dict,
        video_materials: List[dict],
        user_goals: str
    ) -> MaterialPlan:
        """
        Generate intelligent material strategy.
        
        Args:
            room_analysis: Comprehensive room analysis with detected materials
            video_materials: Materials from tutorial video
            user_goals: User's transformation request
        
        Returns:
            Complete material plan with reuse/remove/buy strategies
        """
        try:
            logger.info("Generating material strategy")
            
            # Extract current materials
            current_materials = room_analysis.get('materials', [])
            condition = room_analysis.get('condition_assessment', {}).get('overall_condition', 'fair')
            
            # Initialize lists
            reuse_items = []
            remove_items = []
            buy_items = []
            total_savings = 0.0
            total_new_cost = 0.0
            recommendations = []
            
            # Step 1: Analyze current materials for reuse potential
            for material in current_materials:
                strategy = self._analyze_material_reuse(
                    material=material,
                    condition=condition,
                    user_goals=user_goals,
                    video_materials=video_materials
                )
                
                if strategy.action == MaterialAction.REUSE:
                    reuse_items.append({
                        'surface': material.get('surface', ''),
                        'material': material.get('material', ''),
                        'color': material.get('color', ''),
                        'condition': material.get('condition', 'unknown'),
                        'action': 'Keep as-is',
                        'savings': strategy.cost_impact,
                        'reason': strategy.reason
                    })
                    total_savings += abs(strategy.cost_impact)
                    
                elif strategy.action == MaterialAction.UPGRADE:
                    reuse_items.append({
                        'surface': material.get('surface', ''),
                        'material': material.get('material', ''),
                        'action': 'Refinish/Paint',
                        'estimated_cost': strategy.cost_impact,
                        'reason': strategy.reason,
                        'alternatives': strategy.alternative_options
                    })
                    total_new_cost += strategy.cost_impact
                    
                else:  # REMOVE
                    remove_items.append({
                        'surface': material.get('surface', ''),
                        'material': material.get('material', ''),
                        'reason': strategy.reason,
                        'disposal_cost': strategy.cost_impact
                    })
                    total_new_cost += strategy.cost_impact
            
            # Step 2: Determine what needs to be purchased
            for video_mat in video_materials:
                mat_name = video_mat.get('name', '').lower()
                
                # Check if we already have this material type
                existing = self._find_compatible_material(mat_name, current_materials)
                
                if not existing or existing.get('action') == 'remove':
                    # Need to buy new
                    buy_strategy = self._calculate_purchase_need(
                        video_mat, room_analysis
                    )
                    
                    buy_items.append(buy_strategy)
                    total_new_cost += buy_strategy.get('estimated_cost', 0)
            
            # Step 3: Generate recommendations
            recommendations = self._generate_recommendations(
                reuse_items, remove_items, buy_items, room_analysis
            )
            
            # Step 4: Calculate sustainability score
            sustainability_score = self._calculate_sustainability_score(
                reuse_count=len(reuse_items),
                remove_count=len(remove_items),
                buy_count=len(buy_items)
            )
            
            return MaterialPlan(
                reuse_items=reuse_items,
                remove_items=remove_items,
                buy_items=buy_items,
                total_savings=total_savings,
                total_new_cost=total_new_cost,
                sustainability_score=sustainability_score,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.error(f"Error generating material strategy: {e}")
            raise
    
    def _analyze_material_reuse(
        self,
        material: dict,
        condition: str,
        user_goals: str,
        video_materials: List[dict]
    ) -> MaterialStrategy:
        """Determine if material can be reused."""
        surface = material.get('surface', '').lower()
        mat_type = material.get('material', '').lower()
        mat_condition = material.get('condition', 'unknown')
        
        # Check if tutorial is replacing this surface
        goals_lower = user_goals.lower()
        surface_targeted = any(s in goals_lower for s in [surface, mat_type])
        
        # Good condition + not targeted = REUSE
        if mat_condition == 'good' and not surface_targeted:
            estimated_value = self._estimate_material_value(mat_type, surface)
            return MaterialStrategy(
                material_name=f"{surface} ({mat_type})",
                current_condition=mat_condition,
                action=MaterialAction.REUSE,
                reason=f"In good condition, matches project style",
                cost_impact=-estimated_value,  # Negative = savings
                alternative_options=[]
            )
        
        # Fair condition + not targeted = UPGRADE (paint/refinish)
        if mat_condition in ['fair', 'good'] and not surface_targeted:
            # Can we upgrade it cheaply?
            if surface in ['cabinets', 'walls', 'trim']:
                return MaterialStrategy(
                    material_name=f"{surface} ({mat_type})",
                    current_condition=mat_condition,
                    action=MaterialAction.UPGRADE,
                    reason=f"Can be refreshed with paint/stain",
                    cost_impact=100,  # Rough cost to paint/refinish
                    alternative_options=['paint', 'stain', 'refinish']
                )
        
        # Otherwise, remove
        disposal_cost = 50 if surface == 'flooring' else 20
        return MaterialStrategy(
            material_name=f"{surface} ({mat_type})",
            current_condition=mat_condition,
            action=MaterialAction.REMOVE,
            reason=f"Poor condition or incompatible with project goals",
            cost_impact=disposal_cost,
            alternative_options=[]
        )
    
    def _find_compatible_material(
        self,
        needed_material: str,
        current_materials: List[dict]
    ) -> Optional[dict]:
        """Find if we have a compatible material already."""
        needed_lower = needed_material.lower()
        
        for mat in current_materials:
            mat_type = mat.get('material', '').lower()
            
            # Direct match
            if needed_lower in mat_type or mat_type in needed_lower:
                return mat
            
            # Check compatibility matrix
            for key, compatible_surfaces in self.material_compatibility.items():
                if key in needed_lower:
                    surface = mat.get('surface', '').lower()
                    if surface in compatible_surfaces and key in mat_type:
                        return mat
        
        return None
    
    def _calculate_purchase_need(
        self,
        video_material: dict,
        room_analysis: dict
    ) -> Dict[str, Any]:
        """Calculate what needs to be purchased."""
        mat_name = video_material.get('name', 'Unknown material')
        quantity_str = video_material.get('quantity', '0')
        
        # Try to extract numeric quantity
        qty_match = re.search(r'([\d.]+)', str(quantity_str))
        quantity = float(qty_match.group(1)) if qty_match else 1.0
        
        # Estimate cost
        mat_type = self._categorize_material(mat_name)
        unit_cost = self.material_costs.get(mat_type, 50)
        estimated_cost = quantity * unit_cost
        
        # Check for alternatives
        alternatives = self._suggest_alternatives(mat_name, room_analysis)
        
        return {
            'name': mat_name,
            'quantity': quantity_str,
            'estimated_cost': estimated_cost,
            'reason': 'Required by tutorial',
            'alternatives': alternatives,
            'where_to_buy': ['Home Depot', 'Lowes', 'Local supplier']
        }
    
    def _categorize_material(self, material_name: str) -> str:
        """Categorize material into cost type."""
        name_lower = material_name.lower()
        
        if 'paint' in name_lower:
            return 'paint'
        elif 'tile' in name_lower:
            return 'tile'
        elif 'hardwood' in name_lower or 'wood floor' in name_lower:
            return 'hardwood'
        elif 'laminate' in name_lower:
            return 'laminate'
        elif 'granite' in name_lower:
            return 'granite'
        elif 'quartz' in name_lower:
            return 'quartz'
        elif 'marble' in name_lower:
            return 'marble'
        elif 'cabinet' in name_lower:
            return 'cabinet'
        elif 'countertop' in name_lower or 'counter top' in name_lower:
            return 'countertop'
        else:
            return 'other'
    
    def _estimate_material_value(self, material_type: str, surface: str) -> float:
        """Estimate value of existing material (replacement cost)."""
        mat_lower = material_type.lower()
        
        # Base costs (would be full replacement)
        if 'granite' in mat_lower or 'quartz' in mat_lower:
            return 1200  # Expensive countertop
        elif 'hardwood' in mat_lower:
            return 800  # Hardwood flooring
        elif 'tile' in mat_lower:
            return 400
        elif 'cabinet' in mat_lower:
            return 600
        else:
            return 200  # Generic
    
    def _suggest_alternatives(
        self,
        material_name: str,
        room_analysis: dict
    ) -> List[str]:
        """Suggest alternative materials."""
        name_lower = material_name.lower()
        alternatives = []
        
        if 'granite' in name_lower:
            alternatives = ['Quartz (more durable)', 'Butcher block (budget)', 'Laminate (lowest cost)']
        elif 'quartz' in name_lower:
            alternatives = ['Granite (natural stone)', 'Solid surface (seamless)', 'Concrete (industrial)']
        elif 'hardwood' in name_lower:
            alternatives = ['Luxury vinyl (waterproof)', 'Engineered wood (stable)', 'Laminate (budget)']
        elif 'tile' in name_lower:
            alternatives = ['Vinyl tile (DIY-friendly)', 'Laminate (warmer)', 'Painted concrete (modern)']
        
        return alternatives
    
    def _generate_recommendations(
        self,
        reuse_items: List[dict],
        remove_items: List[dict],
        buy_items: List[dict],
        room_analysis: dict
    ) -> List[str]:
        """Generate smart recommendations."""
        recommendations = []
        
        # Reuse recommendation
        if len(reuse_items) > 0:
            savings = sum(item.get('savings', 0) for item in reuse_items)
            recommendations.append(
                f"💰 Save ${savings:.0f} by reusing {len(reuse_items)} existing materials"
            )
        
        # Upgrade recommendation
        upgrade_items = [r for r in reuse_items if r.get('action') == 'Refinish/Paint']
        if upgrade_items:
            recommendations.append(
                f"🎨 Consider refinishing {len(upgrade_items)} items instead of replacing (saves 60-70%)"
            )
        
        # Sustainability
        if len(reuse_items) > len(buy_items):
            recommendations.append(
                "♻️ This project has low environmental impact (high material reuse)"
            )
        
        # Budget optimization
        expensive_items = [b for b in buy_items if b.get('estimated_cost', 0) > 500]
        if expensive_items:
            recommendations.append(
                f"⚠️ {len(expensive_items)} high-cost items - consider alternatives to reduce budget"
            )
        
        # Material compatibility
        hazards = room_analysis.get('hazards', [])
        if any('water' in h.get('type', '').lower() for h in hazards):
            recommendations.append(
                "💧 Choose water-resistant materials for areas with water damage"
            )
        
        return recommendations
    
    def _calculate_sustainability_score(
        self,
        reuse_count: int,
        remove_count: int,
        buy_count: int
    ) -> int:
        """Calculate sustainability score (0-100)."""
        total_items = reuse_count + remove_count + buy_count
        
        if total_items == 0:
            return 50
        
        # Higher score = more reuse
        reuse_ratio = reuse_count / total_items
        score = int(reuse_ratio * 100)
        
        # Bonus for low waste
        if remove_count < 3:
            score += 10
        
        return min(score, 100)


# Singleton instance
_engine = None

def get_material_intelligence_engine() -> MaterialIntelligenceEngine:
    """Get or create the singleton engine."""
    global _engine
    if _engine is None:
        _engine = MaterialIntelligenceEngine()
    return _engine
