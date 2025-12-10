"""
Prompt Classifier
Intelligently classifies user intent to route to correct prompter mode
Uses ML-based classification and rule-based fallbacks
"""

import logging
import re
from typing import Dict, List, Optional, Tuple, Any
from models.prompt_models import PromptMode

logger = logging.getLogger(__name__)


class PromptClassifier:
    """
    Classifies user prompts to determine the appropriate prompting mode.
    Uses keyword matching, pattern recognition, and contextual analysis.
    """
    
    def __init__(self):
        self._init_classification_rules()
    
    def _init_classification_rules(self):
        """Initialize classification keyword mappings"""
        
        # DIY Assembly keywords - focus on tools, parts, building
        self.diy_assembly_keywords = [
            "assemble", "install", "build", "attach", "screw", "bolt",
            "furniture", "ikea", "parts", "step by step", "instructions",
            "tools needed", "how to build", "put together", "construct",
            "exploded view", "diagram", "hardware", "fasteners"
        ]
        
        # Renovation keywords - focus on rooms, materials, transformations
        self.renovation_keywords = [
            "remodel", "renovate", "transform", "makeover", "redesign",
            "flooring", "paint", "wall", "room", "kitchen", "bathroom",
            "countertop", "cabinet", "tile", "carpet", "hardwood",
            "before and after", "virtual staging", "design", "upgrade",
            "replace", "refinish", "modernize", "update"
        ]
        
        # Technical Repair keywords - focus on systems, fixes, repairs
        self.technical_repair_keywords = [
            "repair", "fix", "replace", "troubleshoot", "diagnose",
            "electrical", "wiring", "circuit", "outlet", "switch",
            "plumbing", "pipe", "drain", "faucet", "valve", "leak",
            "hvac", "furnace", "ac", "thermostat", "ductwork",
            "water heater", "gas line", "breaker", "gfci"
        ]
        
        # Landscaping keywords - focus on outdoor, plants, gardens
        self.landscaping_keywords = [
            "garden", "landscape", "yard", "outdoor", "plant", "lawn",
            "flowers", "trees", "shrubs", "perennial", "annual",
            "hardscape", "patio", "deck", "fence", "mulch",
            "irrigation", "seasonal", "zone", "sunny", "shade",
            "pergola", "retaining wall", "garden bed"
        ]
    
    def classify(
        self,
        description: str,
        images: Optional[List[bytes]] = None,
        context: Optional[Dict[str, Any]]  = None
    ) -> Tuple[PromptMode, float]:
        """
        Classify user prompt to determine the appropriate mode.
        
        Args:
            description: User's transformation/assembly description
            images: Optional uploaded images for visual context
            context: Additional context (project_type, category, etc.)
            
        Returns:
            Tuple of (PromptMode, confidence_score)
        """
        
        # Calculate scores for each mode
        scores = {
            PromptMode.DIY_ASSEMBLY: self._calculate_diy_assembly_score(description, context),
            PromptMode.RENOVATION: self._calculate_renovation_score(description, context),
            PromptMode.TECHNICAL_REPAIR: self._calculate_technical_repair_score(description, context),
            PromptMode.LANDSCAPING: self._calculate_landscaping_score(description, context)
        }
        
        # Find highest scoring mode
        best_mode = max(scores, key=scores.get)
        confidence = scores[best_mode]
        
        logger.info(
            f"Prompt classification: {best_mode.value} "
            f"(confidence: {(confidence or 0):.2f}), scores: {scores}"
        )
        
        # If confidence is low, apply fallback logic
        if confidence < 0.3:
            best_mode, confidence = self._apply_fallback_classification(
                description, context, scores
            )
        
        return best_mode, confidence
    
    def _calculate_diy_assembly_score(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> float:
        """Calculate score for DIY Assembly mode"""
        
        score = 0.0
        desc_lower = description.lower()
        
        # Keyword matching
        keyword_matches = sum(
            1 for keyword in self.diy_assembly_keywords
            if keyword in desc_lower
        )
        score += keyword_matches * 0.15
        
        # Strong indicators
        if any(word in desc_lower for word in ["assemble", "build", "put together"]):
            score += 0.3
        
        if any(word in desc_lower for word in ["furniture", "ikea", "parts list"]):
            score += 0.25
        
        # Question patterns suggesting step-by-step instructions
        if re.search(r'how\s+(?:do|to)\s+(?:i\s+)?(?:assemble|build|install)', desc_lower):
            score += 0.2
        
        # Context clues
        if context:
            if context.get("project_type") in ["furniture", "assembly", "installation"]:
                score += 0.3
            if context.get("parts_list"):
                score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_renovation_score(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> float:
        """Calculate score for Renovation mode"""
        
        score = 0.0
        desc_lower = description.lower()
        
        # Keyword matching
        keyword_matches = sum(
            1 for keyword in self.renovation_keywords
            if keyword in desc_lower
        )
        score += keyword_matches * 0.12
        
        # Strong room/material indicators
        room_types = ["kitchen", "bathroom", "bedroom", "living room", "basement"]
        if any(room in desc_lower for room in room_types):
            score += 0.3
        
        material_types = ["flooring", "tile", "paint", "countertop", "cabinet"]
        if any(material in desc_lower for material in material_types):
            score += 0.25
        
        # Transformation language
        transformation_verbs = ["transform", "change", "replace", "swap", "update"]
        if any(verb in desc_lower for verb in transformation_verbs):
            score += 0.2
        
        # Before/after suggestions
        if "before and after" in desc_lower or "what would" in desc_lower:
            score += 0.3
        
        # Context clues
        if context:
            if context.get("room_type") or context.get("current_state"):
                score += 0.25
            if context.get("dimensions") and not context.get("parts_list"):
                score += 0.15  # Dimensions without parts suggests room, not assembly
        
        return min(score, 1.0)
    
    def _calculate_technical_repair_score(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> float:
        """Calculate score for Technical Repair mode"""
        
        score = 0.0
        desc_lower = description.lower()
        
        # Keyword matching
        keyword_matches = sum(
            1 for keyword in self.technical_repair_keywords
            if keyword in desc_lower
        )
        score += keyword_matches * 0.18  # Higher weight for technical keywords
        
        # Strong repair indicators
        if any(word in desc_lower for word in ["repair", "fix", "troubleshoot", "broken"]):
            score += 0.35
        
        # System-specific
        systems = ["electrical", "plumbing", "hvac", "gas", "water heater"]
        if any(system in desc_lower for system in systems):
            score += 0.4  # Very strong indicator
        
        # Safety-critical language
        if any(word in desc_lower for word in ["wire", "voltage", "amp", "circuit"]):
            score += 0.25
        
        # Context clues
        if context:
            category = context.get("category", "").lower()
            if category in ["electrical", "plumbing", "hvac", "gas"]:
                score += 0.4
            if context.get("safety_warnings") or context.get("building_codes"):
                score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_landscaping_score(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> float:
        """Calculate score for Landscaping mode"""
        
        score = 0.0
        desc_lower = description.lower()
        
        # Keyword matching
        keyword_matches = sum(
            1 for keyword in self.landscaping_keywords
            if keyword in desc_lower
        )
        score += keyword_matches * 0.15
        
        # Strong outdoor/plant indicators
        if any(word in desc_lower for word in ["garden", "landscape", "yard", "outdoor"]):
            score += 0.35
        
        # Plant-specific
        if any(word in desc_lower for word in ["plant", "flower", "tree", "shrub", "grass"]):
            score += 0.3
        
        # Seasonal language
        seasons = ["springspring", "summer", "fall", "autumn", "winter"]
        if any(season in desc_lower for season in seasons):
            score += 0.2
        
        # Zone references
        if re.search(r'zone\s+\d+[ab]?', desc_lower) or re.search(r'usda\s+zone', desc_lower):
            score += 0.25
        
        # Context clues
        if context:
            if context.get("usda_zone") or context.get("plants"):
                score += 0.3
            if context.get("season"):
                score += 0.15
        
        return min(score, 1.0)
    
    def _apply_fallback_classification(
        self,
        description: str,
        context: Optional[Dict[str, Any]],
        scores: Dict[PromptMode, float]
    ) -> Tuple[PromptMode, float]:
        """Apply fallback logic when confidence is low"""
        
        # Check for explicit context hints
        if context:
            if context.get("project_type"):
                project_type = context["project_type"].lower()
                
                if "furniture" in project_type or "assembly" in project_type:
                    return PromptMode.DIY_ASSEMBLY, 0.7
                elif any(room in project_type for room in ["kitchen", "bathroom", "room"]):
                    return PromptMode.RENOVATION, 0.7
                elif any(sys in project_type for sys in ["electrical", "plumbing", "hvac"]):
                    return PromptMode.TECHNICAL_REPAIR, 0.7
                elif "garden" in project_type or "landscape" in project_type:
                    return PromptMode.LANDSCAPING, 0.7
        
        # Default: if user is asking "how", it's probably DIY Assembly
        if re.search(r'how\s+(?:do|to)', description.lower()):
            return PromptMode.DIY_ASSEMBLY, 0.5
        
        # Otherwise return the highest score we have (low confidence)
        best_mode = max(scores, key=scores.get)
        return best_mode, scores[best_mode]
    
    def get_classification_explanation(
        self,
        description: str,
        detected_mode: PromptMode,
        confidence: float
    ) -> str:
        """
        Generate human-readable explanation of classification.
        Useful for debugging and transparency.
        
        Args:
            description: Original description
            detected_mode: Detected mode
            confidence: Confidence score
            
        Returns:
            Explanation string
        """
        
        explanation = (
            f"Classified as {detected_mode.value} mode (confidence: {(confidence or 0):.0%}).\n"
        )
        
        if detected_mode == PromptMode.DIY_ASSEMBLY:
            explanation += (
                "This appears to be a DIY assembly project. "
                "I'll optimize for tool clarity, part identification, and step-by-step visual instructions."
            )
        elif detected_mode == PromptMode.RENOVATION:
            explanation += (
                "This appears to be a renovation/remodel project. "
                "I'll optimize for spatial preservation and accurate material visualization."
            )
        elif detected_mode == PromptMode.TECHNICAL_REPAIR:
            explanation += (
                "This appears to be a technical repair task. "
                "I'll include safety labels and ensure technical accuracy via search grounding."
            )
        elif detected_mode == PromptMode.LANDSCAPING:
            explanation += (
                "This appears to be a landscaping project. "
                "I'll verify plant compatibility with your climate zone and show seasonal variations."
            )
        
        if confidence < 0.5:
            explanation += (
                f"\n\nNote: Confidence is moderate. If this classification seems incorrect, "
                f"please include keywords like 'assemble/build' (for DIY), "
                f"'remodel/renovate' (for Renovation), 'repair/fix' (for Technical), "
                f"or 'garden/landscape' (for Landscaping)."
            )
        
        return explanation


# Singleton instance
prompt_classifier = PromptClassifier()
