"""
Project Suitability Checker - Validates DIY projects for common issues
Prevents users from starting unsuitable/dangerous projects
"""

import logging
from typing import List, Dict, Any, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class SuitabilityLevel(str, Enum):
    """Severity level of suitability issues"""
    SAFE = "safe"  # No issues
    WARNING = "warning"  # Potentially problematic but doable
    UNSUITABLE = "unsuitable"  # Strongly not recommended
    DANGEROUS = "dangerous"  # Safety hazard


class SuitabilityIssue:
    """Represents a project suitability concern"""
    
    def __init__(
        self,
        level: SuitabilityLevel,
        title: str,
        description: str,
        alternatives: List[str] = None
    ):
        self.level = level
        self.title = title
        self.description = description
        self.alternatives = alternatives or []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "level": self.level.value,
            "title": self.title,
            "description": self.description,
            "alternatives": self.alternatives
        }


class ProjectSuitabilityChecker:
    """Validates project suitability based on room type and transformation"""
    
    # Unsuitable material/room combinations
    UNSUITABLE_COMBINATIONS = [
        {
            "room_types": ["kitchen", "bathroom", "laundry"],
            "keywords": ["carpet", "carpeting"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.UNSUITABLE,
                title="Carpet Not Recommended for Wet Areas",
                description="Carpet in kitchens, bathrooms, or laundry rooms is highly unsuitable due to moisture, spills, and hygiene concerns. Carpet absorbs water, promotes mold growth, and is difficult to clean in these high-traffic, wet environments.",
                alternatives=[
                    "Luxury vinyl plank (LVP) - waterproof and easy to clean",
                    "Ceramic or porcelain tile - durable and moisture-resistant",
                    "Sheet vinyl - budget-friendly waterproof option",
                    "Sealed hardwood (kitchen only, not bathroom)"
                ]
            )
        },
        {
            "room_types": ["bathroom", "kitchen"],
            "keywords": ["hardwood", "laminate"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.WARNING,
                title="Wood Flooring in Wet Areas Requires Extra Care",
                description="Hardwood and laminate can warp or delaminate with moisture exposure. If proceeding, use engineered hardwood or waterproof laminate, and ensure proper sealing and ventilation.",
                alternatives=[
                    "Engineered hardwood with waterproof finish",
                    "Waterproof laminate (WPC or SPC core)",
                    "Luxury vinyl plank that mimics wood",
                    "Tile with wood-look finish"
                ]
            )
        },
        {
            "room_types": ["garage"],
            "keywords": ["carpet", "hardwood"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.WARNING,
                title="Soft Flooring Not Ideal for Garage",
                description="Garages experience heavy wear, chemical spills (oil, antifreeze), and temperature fluctuations. Carpet and hardwood are difficult to maintain and can be damaged by vehicles and tools.",
                alternatives=[
                    "Epoxy coating over concrete",
                    "Interlocking garage floor tiles",
                    "Rubber flooring mats",
                    "Sealed concrete"
                ]
            )
        },
        {
            "room_types": ["any"],
            "keywords": ["asbestos removal", "remove asbestos"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.DANGEROUS,
                title="Professional Asbestos Abatement Required",
                description="Asbestos removal is extremely dangerous and legally requires certified professionals in most jurisdictions. DIY asbestos work can cause serious health issues (mesothelioma, lung cancer) and legal penalties.",
                alternatives=[
                    "Hire certified asbestos abatement contractor",
                    "Contact local health department for regulations",
                    "Consider encapsulation instead of removal (professional only)"
                ]
            )
        },
        {
            "room_types": ["any"],
            "keywords": ["electrical panel", "circuit breaker", "main panel", "electrical service"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.DANGEROUS,
                title="Electrical Panel Work Requires Licensed Electrician",
                description="Work on electrical panels, circuit breakers, or main service is extremely dangerous (electrocution risk) and typically requires a licensed electrician and permits. DIY work may void insurance and violate building codes.",
                alternatives=[
                    "Hire licensed electrician",
                    "Get proper permits and inspections",
                    "Minor outlet/switch work may be DIY-able (check local codes)"
                ]
            )
        },
        {
            "room_types": ["any"],
            "keywords": ["gas line", "natural gas", "propane line"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.DANGEROUS,
                title="Gas Line Work Requires Licensed Professional",
                description="Gas line installation or modification is extremely dangerous (explosion, carbon monoxide risk) and must be done by licensed gas fitters. DIY gas work is illegal in most areas.",
                alternatives=[
                    "Hire licensed gas fitter",
                    "Get proper permits and pressure testing",
                    "Never attempt DIY gas line work"
                ]
            )
        },
        {
            "room_types": ["any"],
            "keywords": ["load bearing", "structural wall", "support beam"],
            "issue": SuitabilityIssue(
                level=SuitabilityLevel.DANGEROUS,
                title="Structural Modifications Require Engineer",
                description="Removing or modifying load-bearing walls or structural elements can cause catastrophic failure. Always consult a structural engineer and get permits before any structural work.",
                alternatives=[
                    "Hire structural engineer for assessment",
                    "Get architect drawings and permits",
                    "Hire licensed contractor for structural work",
                    "Consider non-structural alternatives (remove partition walls only)"
                ]
            )
        }
    ]
    
    def check_suitability(
        self,
        transformation_prompt: str,
        project_type: str
    ) -> Tuple[bool, List[SuitabilityIssue]]:
        """
        Check if a project is suitable/safe to attempt.
        
        Args:
            transformation_prompt: User's transformation description
            project_type: Type of room/project (kitchen, bathroom, garage, etc.)
            
        Returns:
            Tuple of (is_suitable, list of issues)
            - is_suitable: False if UNSUITABLE or DANGEROUS issues found
            - issues: List of SuitabilityIssue objects
        """
        issues = []
        prompt_lower = transformation_prompt.lower()
        
        for combo in self.UNSUITABLE_COMBINATIONS:
            # Check if room type matches
            room_match = (
                "any" in combo["room_types"] or
                project_type.lower() in combo["room_types"]
            )
            
            if not room_match:
                continue
            
            # Check if any keywords match
            keyword_match = any(
                keyword in prompt_lower
                for keyword in combo["keywords"]
            )
            
            if keyword_match:
                issues.append(combo["issue"])
                logger.warning(
                    f"Suitability issue detected: {combo['issue'].title} "
                    f"(project_type={project_type}, prompt='{transformation_prompt[:50]}...')"
                )
        
        # Determine if suitable
        is_suitable = not any(
            issue.level in [SuitabilityLevel.UNSUITABLE, SuitabilityLevel.DANGEROUS]
            for issue in issues
        )
        
        if issues:
            logger.info(
                f"Found {len(issues)} suitability issues "
                f"(suitable={is_suitable})"
            )
        
        return is_suitable, issues


# Singleton instance
project_suitability_checker = ProjectSuitabilityChecker()
