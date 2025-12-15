"""
Intelligent Cost Predictor
===========================

Predicts personalized project costs by combining:
- Tutorial baseline costs
- Room-specific adjustments (size, condition)
- Hazard mitigation costs
- Material reuse savings
- Professional labor rates

Author: HomeView AI - Unified Intelligence System
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class CostConfidence(Enum):
    """Confidence level in cost prediction"""
    HIGH = "high"           # ±10% accuracy
    MEDIUM = "medium"       # ±20% accuracy
    LOW = "low"            # ±30% accuracy


@dataclass
class CostLineItem:
    """Individual cost component"""
    category: str          # "Materials", "Labor", "Hazard Mitigation", etc.
    description: str
    quantity: float
    unit: str
    unit_cost_cad: float
    total_cost_cad: float
    is_estimate: bool
    source: str           # "tutorial", "room_analysis", "hazard_fix", etc.


@dataclass
class CostPrediction:
    """Complete personalized cost prediction"""
    total_cost_cad: float
    confidence: CostConfidence
    
    # Cost breakdown
    materials_cost: float
    labor_cost: float
    hazard_mitigation_cost: float
    permit_fees: float
    tool_rental_cost: float
    contingency_cost: float
    
    # Savings
    material_reuse_savings: float
    diy_labor_savings: float
    
    # Line items
    line_items: List[CostLineItem]
    
    # Adjustments applied
    room_size_multiplier: float
    condition_multiplier: float
    region_multiplier: float
    
    # Warnings
    cost_warnings: List[str]
    budget_recommendations: List[str]
    
    def to_dict(self) -> dict:
        return {
            "total_cost_cad": round(self.total_cost_cad, 2),
            "confidence": self.confidence.value,
            "breakdown": {
                "materials": round(self.materials_cost, 2),
                "labor": round(self.labor_cost, 2),
                "hazard_mitigation": round(self.hazard_mitigation_cost, 2),
                "permits": round(self.permit_fees, 2),
                "tool_rental": round(self.tool_rental_cost, 2),
                "contingency": round(self.contingency_cost, 2)
            },
            "savings": {
                "material_reuse": round(self.material_reuse_savings, 2),
                "diy_labor": round(self.diy_labor_savings, 2),
                "total_savings": round(self.material_reuse_savings + self.diy_labor_savings, 2)
            },
            "adjustments": {
                "room_size_multiplier": self.room_size_multiplier,
                "condition_multiplier": self.condition_multiplier,
                "region_multiplier": self.region_multiplier
            },
            "line_items": [
                {
                    "category": item.category,
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "unit_cost_cad": round(item.unit_cost_cad, 2),
                    "total_cost_cad": round(item.total_cost_cad, 2),
                    "is_estimate": item.is_estimate,
                    "source": item.source
                }
                for item in self.line_items
            ],
            "warnings": self.cost_warnings,
            "budget_recommendations": self.budget_recommendations
        }


class IntelligentCostPredictor:
    """
    Generates personalized cost predictions using room data + tutorial baseline.
    
    Example:
        predictor = IntelligentCostPredictor(region="Toronto, ON")
        prediction = predictor.predict_costs(
            tutorial_baseline={...},
            room_analysis={...},
            material_plan={...},
            risk_assessment={...}
        )
    """
    
    def __init__(self, region: str = "Toronto, ON"):
        self.region = region
        
        # Regional cost multipliers (vs Toronto baseline)
        self.region_multipliers = {
            "Toronto, ON": 1.0,
            "Vancouver, BC": 1.15,
            "Calgary, AB": 0.95,
            "Montreal, QC": 0.90,
            "Ottawa, ON": 0.95
        }
        
        # Hazard mitigation costs (CAD)
        self.hazard_costs = {
            "asbestos": {"min": 2000, "max": 10000, "avg": 5000},
            "lead_paint": {"min": 1500, "max": 8000, "avg": 4000},
            "mold": {"min": 500, "max": 5000, "avg": 2000},
            "electrical": {"min": 200, "max": 2000, "avg": 800},
            "structural_damage": {"min": 3000, "max": 15000, "avg": 8000},
            "water_damage": {"min": 500, "max": 3000, "avg": 1500}
        }
        
        # Professional labor rates (CAD/hour)
        self.labor_rates = {
            "general_contractor": 85,
            "electrician": 95,
            "plumber": 90,
            "carpenter": 75,
            "painter": 50,
            "tile_installer": 65,
            "asbestos_abatement": 150
        }
        
        # Permit fees (CAD)
        self.permit_fees = {
            "minor_renovation": 100,
            "major_renovation": 500,
            "electrical_work": 150,
            "plumbing_work": 150,
            "structural_changes": 750
        }
    
    def predict_costs(
        self,
        tutorial_baseline: Dict,
        room_analysis: Dict,
        spatial_data: Dict,
        material_plan: Optional[Dict] = None,
        risk_assessment: Optional[Dict] = None,
        user_budget: Optional[float] = None
    ) -> CostPrediction:
        """
        Generate personalized cost prediction.
        
        Args:
            tutorial_baseline: Costs from video analysis
            room_analysis: Comprehensive room analysis
            spatial_data: Room dimensions
            material_plan: Material reuse strategy (optional)
            risk_assessment: Safety assessment (optional)
            user_budget: User's stated budget (optional)
        
        Returns:
            CostPrediction with personalized estimates
        """
        line_items = []
        warnings = []
        recommendations = []
        
        # Step 1: Calculate room size multiplier
        room_size_multiplier = self._calculate_size_multiplier(spatial_data)
        
        # Step 2: Calculate condition multiplier
        condition_multiplier = self._calculate_condition_multiplier(room_analysis)
        
        # Step 3: Get region multiplier
        region_multiplier = self.region_multipliers.get(self.region, 1.0)
        
        # Step 4: Calculate base material costs
        materials_cost, material_items = self._calculate_material_costs(
            tutorial_baseline,
            room_size_multiplier,
            region_multiplier
        )
        line_items.extend(material_items)
        
        # Step 5: Apply material reuse savings
        reuse_savings = 0.0
        if material_plan:
            reuse_savings, reuse_items = self._calculate_reuse_savings(material_plan)
            line_items.extend(reuse_items)
        
        # Step 6: Calculate labor costs
        labor_cost, diy_savings, labor_items = self._calculate_labor_costs(
            tutorial_baseline,
            room_size_multiplier,
            condition_multiplier,
            risk_assessment
        )
        line_items.extend(labor_items)
        
        # Step 7: Calculate hazard mitigation costs
        hazard_cost, hazard_items = self._calculate_hazard_costs(room_analysis)
        line_items.extend(hazard_items)
        
        if hazard_cost > 0:
            warnings.append(f"⚠️ Hazard mitigation required: ${hazard_cost:,.0f} CAD")
        
        # Step 8: Calculate permit fees
        permit_cost = self._calculate_permit_fees(tutorial_baseline, risk_assessment)
        if permit_cost > 0:
            line_items.append(CostLineItem(
                category="Permits",
                description="Building permits and inspections",
                quantity=1,
                unit="permit",
                unit_cost_cad=permit_cost,
                total_cost_cad=permit_cost,
                is_estimate=False,
                source="regulatory"
            ))
        
        # Step 9: Calculate tool rental costs
        tool_rental = self._calculate_tool_rental(tutorial_baseline)
        if tool_rental > 0:
            line_items.append(CostLineItem(
                category="Tools",
                description="Tool rental (specialized equipment)",
                quantity=1,
                unit="project",
                unit_cost_cad=tool_rental,
                total_cost_cad=tool_rental,
                is_estimate=True,
                source="tutorial"
            ))
        
        # Step 10: Calculate contingency (10-20% based on condition)
        subtotal = materials_cost + labor_cost + hazard_cost + permit_cost + tool_rental - reuse_savings
        contingency_rate = 0.10 if condition_multiplier <= 1.1 else 0.20
        contingency = subtotal * contingency_rate
        
        line_items.append(CostLineItem(
            category="Contingency",
            description=f"Unforeseen expenses ({int(contingency_rate*100)}% reserve)",
            quantity=1,
            unit="project",
            unit_cost_cad=contingency,
            total_cost_cad=contingency,
            is_estimate=True,
            source="calculated"
        ))
        
        # Step 11: Calculate total
        total_cost = subtotal + contingency
        
        # Step 12: Determine confidence level
        confidence = self._determine_confidence(
            tutorial_baseline,
            room_analysis,
            material_plan,
            risk_assessment
        )
        
        # Step 13: Generate budget recommendations
        recommendations = self._generate_budget_recommendations(
            total_cost,
            user_budget,
            reuse_savings,
            diy_savings,
            hazard_cost
        )
        
        # Step 14: Add warnings for high-cost items
        if total_cost > 10000:
            warnings.append(f"💰 Major project: Budget ${total_cost:,.0f} CAD")
        
        if hazard_cost > total_cost * 0.3:
            warnings.append(f"🚨 Hazard costs are {int(hazard_cost/total_cost*100)}% of total")
        
        return CostPrediction(
            total_cost_cad=total_cost,
            confidence=confidence,
            materials_cost=materials_cost,
            labor_cost=labor_cost,
            hazard_mitigation_cost=hazard_cost,
            permit_fees=permit_cost,
            tool_rental_cost=tool_rental,
            contingency_cost=contingency,
            material_reuse_savings=reuse_savings,
            diy_labor_savings=diy_savings,
            line_items=line_items,
            room_size_multiplier=room_size_multiplier,
            condition_multiplier=condition_multiplier,
            region_multiplier=region_multiplier,
            cost_warnings=warnings,
            budget_recommendations=recommendations
        )
    
    def _calculate_size_multiplier(self, spatial_data: Dict) -> float:
        """Calculate cost multiplier based on room size"""
        dimensions = spatial_data.get("dimensions", {})
        floor_area = dimensions.get("floor_area_m2", 15.0)
        
        # Reference area (typical kitchen)
        reference_area = 15.0  # m²
        
        return floor_area / reference_area
    
    def _calculate_condition_multiplier(self, room_analysis: Dict) -> float:
        """Calculate cost multiplier based on room condition"""
        condition = room_analysis.get("condition_assessment", {}).get("overall_condition", "good")
        
        multipliers = {
            "excellent": 0.9,
            "good": 1.0,
            "fair": 1.3,
            "poor": 1.6
        }
        
        return multipliers.get(condition, 1.0)
    
    def _calculate_material_costs(
        self,
        tutorial_baseline: Dict,
        size_multiplier: float,
        region_multiplier: float
    ) -> tuple:
        """Calculate material costs from tutorial baseline"""
        baseline_materials = tutorial_baseline.get("materials_cost", 2000)
        
        # Scale by room size and region
        adjusted_cost = baseline_materials * size_multiplier * region_multiplier
        
        line_items = [
            CostLineItem(
                category="Materials",
                description="Primary materials (scaled for room size)",
                quantity=1,
                unit="project",
                unit_cost_cad=adjusted_cost,
                total_cost_cad=adjusted_cost,
                is_estimate=True,
                source="tutorial"
            )
        ]
        
        return adjusted_cost, line_items
    
    def _calculate_reuse_savings(self, material_plan: Dict) -> tuple:
        """Calculate savings from material reuse"""
        reuse_items = material_plan.get("reuse_items", [])
        
        total_savings = sum(item.get("savings_cad", 0) for item in reuse_items)
        
        line_items = []
        for item in reuse_items:
            savings = item.get("savings_cad", 0)
            if savings > 0:
                line_items.append(CostLineItem(
                    category="Savings",
                    description=f"Reusing existing {item.get('name', 'material')}",
                    quantity=1,
                    unit="item",
                    unit_cost_cad=-savings,
                    total_cost_cad=-savings,
                    is_estimate=True,
                    source="material_plan"
                ))
        
        return total_savings, line_items
    
    def _calculate_labor_costs(
        self,
        tutorial_baseline: Dict,
        size_multiplier: float,
        condition_multiplier: float,
        risk_assessment: Optional[Dict]
    ) -> tuple:
        """Calculate labor costs (professional if required, else DIY savings)"""
        baseline_hours = tutorial_baseline.get("estimated_time_hours", 12)
        
        # Adjust for room size and condition
        adjusted_hours = baseline_hours * size_multiplier * condition_multiplier
        
        # Check if professional required
        requires_professional = False
        if risk_assessment:
            requires_professional = risk_assessment.get("requires_professional", False)
        
        line_items = []
        labor_cost = 0.0
        diy_savings = 0.0
        
        if requires_professional:
            # Use professional labor rates
            hourly_rate = self.labor_rates["general_contractor"]
            labor_cost = adjusted_hours * hourly_rate
            
            line_items.append(CostLineItem(
                category="Labor",
                description=f"Professional contractor ({adjusted_hours:.1f} hours @ ${hourly_rate}/hr)",
                quantity=adjusted_hours,
                unit="hours",
                unit_cost_cad=hourly_rate,
                total_cost_cad=labor_cost,
                is_estimate=True,
                source="risk_assessment"
            ))
        else:
            # DIY - show potential savings if hired professional
            hourly_rate = self.labor_rates["general_contractor"]
            diy_savings = adjusted_hours * hourly_rate
            
            line_items.append(CostLineItem(
                category="Savings",
                description=f"DIY labor savings ({adjusted_hours:.1f} hours)",
                quantity=adjusted_hours,
                unit="hours",
                unit_cost_cad=-hourly_rate,
                total_cost_cad=-diy_savings,
                is_estimate=True,
                source="tutorial"
            ))
        
        return labor_cost, diy_savings, line_items
    
    def _calculate_hazard_costs(self, room_analysis: Dict) -> tuple:
        """Calculate hazard mitigation costs"""
        hazards = room_analysis.get("hazards", [])
        
        total_cost = 0.0
        line_items = []
        
        for hazard in hazards:
            hazard_type = hazard.get("type", "")
            severity = hazard.get("severity", "MODERATE")
            
            if hazard_type in self.hazard_costs:
                cost_range = self.hazard_costs[hazard_type]
                
                # Use severity to determine cost within range
                if severity == "CRITICAL":
                    cost = cost_range["max"]
                elif severity == "HIGH":
                    cost = cost_range["avg"]
                else:
                    cost = cost_range["min"]
                
                total_cost += cost
                
                line_items.append(CostLineItem(
                    category="Hazard Mitigation",
                    description=f"{hazard_type.replace('_', ' ').title()} abatement ({severity})",
                    quantity=1,
                    unit="mitigation",
                    unit_cost_cad=cost,
                    total_cost_cad=cost,
                    is_estimate=True,
                    source="room_analysis"
                ))
        
        return total_cost, line_items
    
    def _calculate_permit_fees(self, tutorial_baseline: Dict, risk_assessment: Optional[Dict]) -> float:
        """Calculate required permit fees"""
        total_fees = 0.0
        
        # Check tutorial for permit keywords
        steps_text = " ".join([s.get("description", "") for s in tutorial_baseline.get("steps", [])]).lower()
        
        if "permit" in steps_text or "building code" in steps_text:
            total_fees += self.permit_fees["major_renovation"]
        
        if "electrical" in steps_text:
            total_fees += self.permit_fees["electrical_work"]
        
        if "plumbing" in steps_text:
            total_fees += self.permit_fees["plumbing_work"]
        
        return total_fees
    
    def _calculate_tool_rental(self, tutorial_baseline: Dict) -> float:
        """Estimate tool rental costs"""
        required_tools = tutorial_baseline.get("required_tools", [])
        
        # Specialized tools that typically require rental
        rental_tools = {
            "tile saw": 50,
            "circular saw": 30,
            "miter saw": 40,
            "nail gun": 35,
            "floor sander": 60,
            "paint sprayer": 45
        }
        
        total_rental = 0.0
        for tool in required_tools:
            tool_lower = tool.lower()
            for rental_tool, cost in rental_tools.items():
                if rental_tool in tool_lower:
                    total_rental += cost
        
        return total_rental
    
    def _determine_confidence(
        self,
        tutorial_baseline: Dict,
        room_analysis: Dict,
        material_plan: Optional[Dict],
        risk_assessment: Optional[Dict]
    ) -> CostConfidence:
        """Determine confidence level in prediction"""
        score = 0
        
        # Higher confidence if we have detailed data
        if tutorial_baseline.get("materials_cost"):
            score += 25
        
        if room_analysis.get("dimensions"):
            score += 25
        
        if material_plan:
            score += 25
        
        if risk_assessment:
            score += 25
        
        if score >= 75:
            return CostConfidence.HIGH
        elif score >= 50:
            return CostConfidence.MEDIUM
        else:
            return CostConfidence.LOW
    
    def _generate_budget_recommendations(
        self,
        total_cost: float,
        user_budget: Optional[float],
        reuse_savings: float,
        diy_savings: float,
        hazard_cost: float
    ) -> List[str]:
        """Generate budget optimization recommendations"""
        recommendations = []
        
        # Budget comparison
        if user_budget and total_cost > user_budget:
            overage = total_cost - user_budget
            recommendations.append(
                f"💡 Project exceeds budget by ${overage:,.0f} CAD ({int(overage/user_budget*100)}%)"
            )
        
        # Material reuse
        if reuse_savings > 0:
            recommendations.append(
                f"♻️ Reusing materials saves ${reuse_savings:,.0f} CAD"
            )
        else:
            recommendations.append(
                f"💡 Consider reusing existing materials to reduce costs"
            )
        
        # DIY savings
        if diy_savings > 0:
            recommendations.append(
                f"🔨 DIY approach saves ${diy_savings:,.0f} CAD in labor"
            )
        
        # Hazard priority
        if hazard_cost > 0:
            recommendations.append(
                f"🚨 Address hazards first (${hazard_cost:,.0f}) before cosmetic work"
            )
        
        # Phasing
        if total_cost > 5000:
            recommendations.append(
                f"📅 Consider phasing: Do critical repairs now, cosmetics later"
            )
        
        return recommendations


# Example usage
if __name__ == "__main__":
    # Sample data
    tutorial_baseline = {
        "materials_cost": 2500,
        "estimated_time_hours": 16,
        "steps": [
            {"description": "Obtain building permit"},
            {"description": "Install electrical outlets"}
        ],
        "required_tools": ["tile saw", "drill", "level"]
    }
    
    room_analysis = {
        "hazards": [
            {"type": "mold", "severity": "HIGH"},
            {"type": "electrical", "severity": "MODERATE"}
        ],
        "condition_assessment": {
            "overall_condition": "fair"
        }
    }
    
    spatial_data = {
        "dimensions": {
            "floor_area_m2": 22.0
        }
    }
    
    material_plan = {
        "reuse_items": [
            {"name": "backsplash", "savings_cad": 400},
            {"name": "hardware", "savings_cad": 200}
        ]
    }
    
    risk_assessment = {
        "requires_professional": False
    }
    
    # Predict costs
    predictor = IntelligentCostPredictor(region="Toronto, ON")
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        material_plan=material_plan,
        risk_assessment=risk_assessment,
        user_budget=8000
    )
    
    # Display results
    print("\n" + "="*70)
    print("INTELLIGENT COST PREDICTION")
    print("="*70)
    print(f"\n💰 Total Cost: ${prediction.total_cost_cad:,.2f} CAD")
    print(f"📊 Confidence: {prediction.confidence.value.upper()}")
    
    print(f"\n📋 Cost Breakdown:")
    print(f"   Materials: ${prediction.materials_cost:,.2f}")
    print(f"   Labor: ${prediction.labor_cost:,.2f}")
    print(f"   Hazard Mitigation: ${prediction.hazard_mitigation_cost:,.2f}")
    print(f"   Permits: ${prediction.permit_fees:,.2f}")
    print(f"   Tool Rental: ${prediction.tool_rental_cost:,.2f}")
    print(f"   Contingency: ${prediction.contingency_cost:,.2f}")
    
    print(f"\n♻️ Savings:")
    print(f"   Material Reuse: ${prediction.material_reuse_savings:,.2f}")
    print(f"   DIY Labor: ${prediction.diy_labor_savings:,.2f}")
    print(f"   Total Savings: ${prediction.material_reuse_savings + prediction.diy_labor_savings:,.2f}")
    
    print(f"\n⚙️ Adjustments Applied:")
    print(f"   Room Size: {prediction.room_size_multiplier:.2f}x")
    print(f"   Condition: {prediction.condition_multiplier:.2f}x")
    print(f"   Region: {prediction.region_multiplier:.2f}x")
    
    if prediction.cost_warnings:
        print(f"\n⚠️ Warnings:")
        for warning in prediction.cost_warnings:
            print(f"   {warning}")
    
    if prediction.budget_recommendations:
        print(f"\n💡 Recommendations:")
        for rec in prediction.budget_recommendations:
            print(f"   {rec}")
