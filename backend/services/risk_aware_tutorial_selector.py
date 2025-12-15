"""
Risk-Aware Tutorial Selector
=============================

Evaluates tutorial safety based on detected room hazards and user skill level.
Recommends professional help when DIY would be dangerous.

Key Features:
- Hazard-based risk scoring (asbestos, electrical, structural)
- Skill level matching (beginner/intermediate/expert)
- Tool complexity assessment
- Professional help recommendations
- Safety requirements checklist generation
- Alternative safer tutorial suggestions

Author: HomeView AI - Unified Intelligence System
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class SkillLevel(Enum):
    """User skill levels"""
    BEGINNER = 1       # Never done DIY before
    INTERMEDIATE = 2   # Basic home repairs
    EXPERT = 3         # Advanced renovations


class RiskLevel(Enum):
    """Tutorial risk levels"""
    SAFE = 1          # Low risk, suitable for beginners
    MODERATE = 2      # Some risk, intermediate skill needed
    HIGH = 3          # Significant risk, expert only
    DANGEROUS = 4     # Life-threatening, professional required


@dataclass
class SafetyRequirement:
    """A safety requirement for the tutorial"""
    requirement: str
    category: str  # "PPE", "Tools", "Knowledge", "Permits"
    is_critical: bool
    consequence_if_skipped: str


@dataclass
class RiskAssessment:
    """Complete risk assessment for a tutorial"""
    tutorial_url: str
    tutorial_title: str
    risk_level: RiskLevel
    risk_score: int  # 0-100, higher = more dangerous
    requires_professional: bool
    suitable_for_user: bool
    
    # Risk factors
    hazard_risks: List[Dict]  # Detected room hazards
    complexity_risks: List[str]  # Tutorial complexity issues
    tool_risks: List[str]  # Specialized tools needed
    
    # Safety info
    safety_requirements: List[SafetyRequirement]
    professional_recommendation: Optional[str]
    safer_alternatives: List[Dict]  # Alternative tutorials with lower risk
    
    def to_dict(self) -> dict:
        return {
            "tutorial_url": self.tutorial_url,
            "tutorial_title": self.tutorial_title,
            "risk_level": self.risk_level.name,
            "risk_score": self.risk_score,
            "requires_professional": self.requires_professional,
            "suitable_for_user": self.suitable_for_user,
            "hazard_risks": self.hazard_risks,
            "complexity_risks": self.complexity_risks,
            "tool_risks": self.tool_risks,
            "safety_requirements": [
                {
                    "requirement": req.requirement,
                    "category": req.category,
                    "is_critical": req.is_critical,
                    "consequence_if_skipped": req.consequence_if_skipped
                }
                for req in self.safety_requirements
            ],
            "professional_recommendation": self.professional_recommendation,
            "safer_alternatives": self.safer_alternatives
        }


class RiskAwareTutorialSelector:
    """
    Assesses tutorial safety and recommends professional help when needed.
    
    Example:
        selector = RiskAwareTutorialSelector()
        assessment = selector.assess_tutorial_risk(
            tutorial={...},
            room_hazards=[...],
            user_skill_level=SkillLevel.BEGINNER
        )
        
        if not assessment.suitable_for_user:
            print(f"⚠️ {assessment.professional_recommendation}")
    """
    
    def __init__(self):
        # Hazards that ALWAYS require professional help
        self.professional_required_hazards = {
            "asbestos": "Asbestos abatement requires certified contractor (legal requirement)",
            "lead_paint": "Lead paint removal requires EPA certified professionals",
            "structural_damage": "Structural repairs require licensed structural engineer",
            "gas_line": "Gas work requires licensed gas fitter (safety code)",
            "electrical_panel": "Electrical panel work requires licensed electrician",
            "load_bearing_wall": "Load-bearing wall modifications require structural engineer",
            "mold_severe": "Severe mold (>10 sq ft) requires certified remediation"
        }
        
        # Hazard risk scores (0-50 points)
        self.hazard_risk_scores = {
            "asbestos": 50,
            "lead_paint": 45,
            "electrical": 35,
            "gas_line": 45,
            "structural_damage": 40,
            "mold": 25,
            "water_damage": 15,
            "pest_infestation": 10
        }
        
        # Tutorial complexity indicators
        self.complexity_indicators = {
            "multiple_days": 15,      # Multi-day projects
            "specialty_tools": 20,    # Requires specialized tools
            "permits_required": 25,   # Building permits needed
            "helper_needed": 10,      # Requires assistant
            "irreversible": 30        # Mistakes hard to fix
        }
    
    def assess_tutorial_risk(
        self,
        tutorial: Dict,
        room_hazards: List[Dict],
        user_skill_level: SkillLevel,
        user_tools: Optional[List[str]] = None
    ) -> RiskAssessment:
        """
        Assess tutorial safety for this specific user and room.
        
        Args:
            tutorial: Tutorial info from VideoAnalysisService
            room_hazards: Detected hazards from IntakeVisionAgent
            user_skill_level: User's self-reported skill level
            user_tools: Optional list of tools user owns
        
        Returns:
            RiskAssessment with safety evaluation
        """
        tutorial_url = tutorial.get("url", "")
        tutorial_title = tutorial.get("title", "Unknown Tutorial")
        
        # Step 1: Analyze hazards
        hazard_risks, hazard_score = self._analyze_hazards(room_hazards)
        
        # Step 2: Analyze tutorial complexity
        complexity_risks, complexity_score = self._analyze_complexity(tutorial)
        
        # Step 3: Analyze required tools
        tool_risks, tool_score = self._analyze_tools(tutorial, user_tools)
        
        # Step 4: Calculate total risk score
        total_risk_score = min(100, hazard_score + complexity_score + tool_score)
        
        # Step 5: Determine risk level
        risk_level = self._calculate_risk_level(total_risk_score)
        
        # Step 6: Check if professional required
        requires_professional = self._requires_professional(room_hazards, tutorial)
        
        # Step 7: Check if suitable for user skill level
        suitable_for_user = self._is_suitable_for_skill(
            risk_level,
            user_skill_level,
            requires_professional
        )
        
        # Step 8: Generate safety requirements
        safety_requirements = self._generate_safety_requirements(
            hazard_risks,
            complexity_risks,
            tool_risks
        )
        
        # Step 9: Generate professional recommendation if needed
        professional_recommendation = None
        if requires_professional or not suitable_for_user:
            professional_recommendation = self._generate_professional_recommendation(
                room_hazards,
                risk_level,
                user_skill_level
            )
        
        # Step 10: Find safer alternatives (if this tutorial is too risky)
        safer_alternatives = []
        if not suitable_for_user and not requires_professional:
            safer_alternatives = self._suggest_safer_alternatives(tutorial)
        
        return RiskAssessment(
            tutorial_url=tutorial_url,
            tutorial_title=tutorial_title,
            risk_level=risk_level,
            risk_score=total_risk_score,
            requires_professional=requires_professional,
            suitable_for_user=suitable_for_user,
            hazard_risks=hazard_risks,
            complexity_risks=complexity_risks,
            tool_risks=tool_risks,
            safety_requirements=safety_requirements,
            professional_recommendation=professional_recommendation,
            safer_alternatives=safer_alternatives
        )
    
    def _analyze_hazards(self, room_hazards: List[Dict]) -> tuple:
        """Analyze room hazards and calculate risk score"""
        hazard_risks = []
        total_score = 0
        
        for hazard in room_hazards:
            hazard_type = hazard.get("type", "unknown")
            severity = hazard.get("severity", "MODERATE")
            location = hazard.get("location", "unknown")
            
            # Get base score
            base_score = self.hazard_risk_scores.get(hazard_type, 10)
            
            # Adjust for severity
            severity_multipliers = {
                "CRITICAL": 1.5,
                "HIGH": 1.2,
                "MODERATE": 1.0,
                "LOW": 0.7
            }
            score = base_score * severity_multipliers.get(severity, 1.0)
            
            hazard_risks.append({
                "type": hazard_type,
                "severity": severity,
                "location": location,
                "risk_score": int(score),
                "description": hazard.get("description", "")
            })
            
            total_score += score
        
        return hazard_risks, int(min(50, total_score))
    
    def _analyze_complexity(self, tutorial: Dict) -> tuple:
        """Analyze tutorial complexity"""
        complexity_risks = []
        total_score = 0
        
        steps = tutorial.get("steps", [])
        estimated_time = tutorial.get("estimated_time_hours", 0)
        
        # Check for complexity indicators
        if len(steps) > 15:
            complexity_risks.append("Tutorial has many steps (>15) - complex project")
            total_score += 10
        
        if estimated_time > 8:
            complexity_risks.append("Multi-day project (>8 hours)")
            total_score += self.complexity_indicators["multiple_days"]
        
        # Check step content for complexity keywords
        all_text = " ".join([s.get("description", "") for s in steps]).lower()
        
        if "permit" in all_text or "building code" in all_text:
            complexity_risks.append("Requires building permits")
            total_score += self.complexity_indicators["permits_required"]
        
        if "helper" in all_text or "assistant" in all_text:
            complexity_risks.append("Requires additional person")
            total_score += self.complexity_indicators["helper_needed"]
        
        if any(word in all_text for word in ["irreversible", "permanent", "cannot undo"]):
            complexity_risks.append("Contains irreversible steps")
            total_score += self.complexity_indicators["irreversible"]
        
        return complexity_risks, int(min(30, total_score))
    
    def _analyze_tools(self, tutorial: Dict, user_tools: Optional[List[str]]) -> tuple:
        """Analyze required tools and user's tool availability"""
        tool_risks = []
        total_score = 0
        
        required_tools = tutorial.get("required_tools", [])
        
        # Specialized tools that increase risk
        specialized_tools = {
            "tile saw", "miter saw", "table saw", "circular saw",
            "nail gun", "impact driver", "demolition hammer",
            "reciprocating saw", "angle grinder", "welding equipment"
        }
        
        for tool in required_tools:
            tool_lower = tool.lower()
            
            # Check if specialized
            if any(spec_tool in tool_lower for spec_tool in specialized_tools):
                tool_risks.append(f"Requires specialized tool: {tool}")
                total_score += 10
                
                # Extra risk if user doesn't own it
                if user_tools and tool_lower not in [t.lower() for t in user_tools]:
                    tool_risks.append(f"User doesn't own: {tool}")
                    total_score += 5
        
        return tool_risks, int(min(20, total_score))
    
    def _calculate_risk_level(self, risk_score: int) -> RiskLevel:
        """Convert risk score to risk level"""
        if risk_score >= 70:
            return RiskLevel.DANGEROUS
        elif risk_score >= 50:
            return RiskLevel.HIGH
        elif risk_score >= 30:
            return RiskLevel.MODERATE
        else:
            return RiskLevel.SAFE
    
    def _requires_professional(self, room_hazards: List[Dict], tutorial: Dict) -> bool:
        """Check if professional help is legally/safety required"""
        # Check for critical hazards
        for hazard in room_hazards:
            hazard_type = hazard.get("type", "")
            if hazard_type in self.professional_required_hazards:
                return True
        
        # Check tutorial content
        steps_text = " ".join([s.get("description", "") for s in tutorial.get("steps", [])]).lower()
        
        if any(keyword in steps_text for keyword in ["licensed electrician", "licensed contractor", "professional required"]):
            return True
        
        return False
    
    def _is_suitable_for_skill(
        self,
        risk_level: RiskLevel,
        user_skill: SkillLevel,
        requires_professional: bool
    ) -> bool:
        """Check if tutorial is suitable for user's skill level"""
        # Professional required always = not suitable for DIY
        if requires_professional:
            return False
        
        # Skill level requirements
        skill_requirements = {
            RiskLevel.SAFE: SkillLevel.BEGINNER,
            RiskLevel.MODERATE: SkillLevel.INTERMEDIATE,
            RiskLevel.HIGH: SkillLevel.EXPERT,
            RiskLevel.DANGEROUS: None  # Never suitable
        }
        
        required_skill = skill_requirements.get(risk_level)
        if required_skill is None:
            return False
        
        return user_skill.value >= required_skill.value
    
    def _generate_safety_requirements(
        self,
        hazard_risks: List[Dict],
        complexity_risks: List[str],
        tool_risks: List[str]
    ) -> List[SafetyRequirement]:
        """Generate comprehensive safety requirements checklist"""
        requirements = []
        
        # PPE requirements based on hazards
        for hazard in hazard_risks:
            hazard_type = hazard["type"]
            
            if hazard_type == "asbestos":
                requirements.append(SafetyRequirement(
                    requirement="N95 respirator or better (NIOSH approved)",
                    category="PPE",
                    is_critical=True,
                    consequence_if_skipped="Lung cancer, mesothelioma (fatal)"
                ))
            
            elif hazard_type == "mold":
                requirements.append(SafetyRequirement(
                    requirement="N95 mask, gloves, eye protection",
                    category="PPE",
                    is_critical=True,
                    consequence_if_skipped="Respiratory illness, allergic reactions"
                ))
            
            elif hazard_type == "electrical":
                requirements.append(SafetyRequirement(
                    requirement="Turn off power at breaker, use voltage tester",
                    category="Tools",
                    is_critical=True,
                    consequence_if_skipped="Electrocution (potentially fatal)"
                ))
        
        # Tool safety requirements
        for tool_risk in tool_risks:
            if "saw" in tool_risk.lower():
                requirements.append(SafetyRequirement(
                    requirement="Safety glasses, hearing protection, push stick",
                    category="PPE",
                    is_critical=True,
                    consequence_if_skipped="Eye injury, hearing damage, severed fingers"
                ))
        
        # Permit requirements
        if any("permit" in risk.lower() for risk in complexity_risks):
            requirements.append(SafetyRequirement(
                requirement="Obtain building permit before starting",
                category="Permits",
                is_critical=True,
                consequence_if_skipped="Fines, forced removal, insurance void"
            ))
        
        # General safety
        requirements.append(SafetyRequirement(
            requirement="First aid kit on site",
            category="Tools",
            is_critical=False,
            consequence_if_skipped="Delayed treatment for injuries"
        ))
        
        return requirements
    
    def _generate_professional_recommendation(
        self,
        room_hazards: List[Dict],
        risk_level: RiskLevel,
        user_skill: SkillLevel
    ) -> str:
        """Generate professional help recommendation"""
        # Check for legally required professionals
        for hazard in room_hazards:
            hazard_type = hazard.get("type", "")
            if hazard_type in self.professional_required_hazards:
                return f"⚠️ PROFESSIONAL REQUIRED: {self.professional_required_hazards[hazard_type]}"
        
        # Skill-based recommendations
        if risk_level == RiskLevel.DANGEROUS:
            return "⚠️ This project is extremely dangerous. We strongly recommend hiring a licensed contractor."
        
        elif risk_level == RiskLevel.HIGH and user_skill == SkillLevel.BEGINNER:
            return "⚠️ This project is too complex for beginners. Consider hiring a professional or finding an experienced helper."
        
        elif risk_level == RiskLevel.MODERATE and user_skill == SkillLevel.BEGINNER:
            return "⚠️ This project may be challenging for beginners. Consider watching multiple tutorials and asking experienced friends for help."
        
        return "✅ This project appears suitable for your skill level with proper safety precautions."
    
    def _suggest_safer_alternatives(self, tutorial: Dict) -> List[Dict]:
        """Suggest safer alternative approaches"""
        project_type = tutorial.get("title", "").lower()
        
        alternatives = []
        
        # Kitchen/Cabinet renovation alternatives
        if "cabinets" in project_type or "cabinet" in project_type:
            alternatives.append({
                "title": "Paint Existing Cabinets Instead of Replacing",
                "reason": "Much simpler, lower risk, reversible",
                "search_query": "how to paint kitchen cabinets DIY"
            })
        
        # Kitchen renovation alternatives
        if "kitchen" in project_type:
            pass  # Already handled cabinets above
            
            if "tile" in project_type or "backsplash" in project_type:
                alternatives.append({
                    "title": "Peel-and-Stick Tile Backsplash",
                    "reason": "No cutting, no grout, easily removable",
                    "search_query": "peel and stick backsplash installation"
                })
        
        # Flooring alternatives
        if "flooring" in project_type or "floor" in project_type:
            alternatives.append({
                "title": "Click-Lock Laminate Flooring",
                "reason": "No nails, no glue, beginner-friendly",
                "search_query": "click lock laminate flooring DIY"
            })
        
        # General: smaller scope
        alternatives.append({
            "title": "Start with a Smaller Area (One Wall or Corner)",
            "reason": "Test your skills, lower investment, easier to fix mistakes",
            "search_query": tutorial.get("title", "") + " small scale"
        })
        
        return alternatives


# Example usage
if __name__ == "__main__":
    # Sample data
    tutorial = {
        "url": "https://youtube.com/watch?v=example",
        "title": "Complete Kitchen Renovation",
        "estimated_time_hours": 24,
        "steps": [
            {"description": "Remove old cabinets"},
            {"description": "Install new electrical outlets (licensed electrician recommended)"},
            {"description": "Install cabinets"},
            # ... 12 more steps
        ],
        "required_tools": ["circular saw", "drill", "level", "tile saw"]
    }
    
    room_hazards = [
        {
            "type": "asbestos",
            "severity": "CRITICAL",
            "location": "ceiling tiles",
            "description": "Suspected asbestos in popcorn ceiling"
        },
        {
            "type": "electrical",
            "severity": "HIGH",
            "location": "outlet near sink",
            "description": "Missing GFCI protection"
        }
    ]
    
    # Test with beginner
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.BEGINNER,
        user_tools=["drill", "hammer", "screwdriver"]
    )
    
    # Display results
    print("\n" + "="*70)
    print("TUTORIAL RISK ASSESSMENT")
    print("="*70)
    print(f"\n📹 Tutorial: {assessment.tutorial_title}")
    print(f"⚠️ Risk Level: {assessment.risk_level.name} ({assessment.risk_score}/100)")
    print(f"👷 Professional Required: {'YES' if assessment.requires_professional else 'No'}")
    print(f"✅ Suitable for User: {'YES' if assessment.suitable_for_user else 'NO'}")
    
    if assessment.hazard_risks:
        print(f"\n🚨 Room Hazards ({len(assessment.hazard_risks)}):")
        for hazard in assessment.hazard_risks:
            print(f"   • {hazard['type'].upper()} ({hazard['severity']}) - Risk: {hazard['risk_score']}/50")
            print(f"     Location: {hazard['location']}")
    
    if assessment.complexity_risks:
        print(f"\n⚙️ Complexity Issues ({len(assessment.complexity_risks)}):")
        for risk in assessment.complexity_risks:
            print(f"   • {risk}")
    
    if assessment.tool_risks:
        print(f"\n🔧 Tool Concerns ({len(assessment.tool_risks)}):")
        for risk in assessment.tool_risks:
            print(f"   • {risk}")
    
    if assessment.safety_requirements:
        print(f"\n✅ Safety Requirements ({len(assessment.safety_requirements)}):")
        for req in assessment.safety_requirements:
            critical = "🔴 CRITICAL" if req.is_critical else "⚪ Optional"
            print(f"\n   {critical} - {req.category}")
            print(f"   Requirement: {req.requirement}")
            print(f"   If skipped: {req.consequence_if_skipped}")
    
    if assessment.professional_recommendation:
        print(f"\n💡 Recommendation:")
        print(f"   {assessment.professional_recommendation}")
    
    if assessment.safer_alternatives:
        print(f"\n🔄 Safer Alternatives ({len(assessment.safer_alternatives)}):")
        for alt in assessment.safer_alternatives:
            print(f"\n   • {alt['title']}")
            print(f"     Why: {alt['reason']}")
            print(f"     Search: {alt['search_query']}")
