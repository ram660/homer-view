"""
Renovation Prompter
Specialized for room transformations, virtual staging, material swaps
Focus: Spatial preservation, structure locking, material fidelity
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class RenovationPrompter(BasePrompter):
    """
    Prompt strategy for Renovation mode.
    Optimized for: spatial consistency, material swaps, architectural preservation
    Visual style: Wide-angle, photorealistic, structure-preserved staging
    """
    
    def __init__(self):
        super().__init__(PromptMode.RENOVATION)
        self.default_perspective = "wide-angle interior view"
        self.lighting_preservation = True
        
    def build_prompt(
        self,
        description: str,
        context: Optional[Dict[str, Any]] = None,
        preserve_elements: Optional[List[str]] = None,
        change_elements: Optional[List[str]] = None,
        material_reference: Optional[str] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build Renovation prompt with strict spatial preservation.
        
        Args:
            description: Transformation description
            context: Room dimensions, current state
            preserve_elements: Elements to keep unchanged (furniture, walls, windows)
            change_elements: Elements to transform (flooring, paint, etc.)
            material_reference: Reference to specific material/texture
            
        Returns:
            PromptTemplate for renovation visualization
        """
        
        # Extract preservation requirements
        preserve_list = preserve_elements or self._auto_detect_preserve_elements(description)
        change_list = change_elements or self._extract_change_elements(description)
        
        # Subject Definition with clear "change vs. preserve" language
        subject = self._build_renovation_subject(
            description, preserve_list, change_list, context
        )
        
        # Geometric Constraint - critical for spatial preservation
        geometric = self._build_spatial_constraints(preserve_list, context)
        
        # Style Modifier
        style = (
            f"Style: {self.default_perspective}, photorealistic interior visualization. "
            f"4K quality with accurate material physics. "
            f"Professional architectural rendering standards."
        )
        
        # Add lighting preservation
        if self.lighting_preservation:
            style += (
                " Lighting: Preserve the exact lighting conditions, shadows, and reflections "
                "from the original space. Ensure new materials reflect existing light sources accurately."
            )
        
        # Labeling Logic - optional for before/after comparisons
        labeling = None
        if context and context.get("show_measurements"):
            labeling = self._build_dimension_labels(context)
        
        # Negative Prompts
        negative_prompts = self.get_negative_prompts()
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=negative_prompts
        )
    
    def _build_renovation_subject(
        self,
        description: str,
        preserve_elements: List[str],
        change_elements: List[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject with explicit preserve/change instructions"""
        
        room_type = context.get("room_type", "room") if context else "room"
        
        subject = f"Act as an interior design visualizer for a {room_type}. "
        
        # Change instructions (what to transform)
        if change_elements:
            changes = ", ".join(change_elements)
            subject += f"Transform: {description}. Specifically change {changes}. "
        else:
            subject += f"Transform: {description}. "
        
        # Preservation constraints (critical!)
        if preserve_elements:
            preserved = ", ".join(preserve_elements)
            subject += (
                f"Strict Constraint: Preserve the exact geometry, color, and texture of "
                f"{preserved}. Do not move, resize, or alter these elements in any way."
            )
        
        return subject
    
    def _build_spatial_constraints(
        self,
        preserve_elements: List[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build geometric constraints for structure preservation"""
        
        constraints = [
            "Maintain the original room dimensions and wall positions.",
            "Preserve ceiling height and architectural features.",
            "Keep all permanent fixtures in their exact locations."
        ]
        
        if preserve_elements:
            constraints.append(
                f"Lock the spatial coordinates of: {', '.join(preserve_elements)}."
            )
        
        if context and "dimensions" in context:
            dims = context["dimensions"]
            constraints.append(
                f"Room dimensions: {dims.get('width', 'standard')} x "
                f"{dims.get('length', 'standard')} x {dims.get('height', 'standard')}."
            )
        
        return " ".join(constraints)
    
    def _auto_detect_preserve_elements(self, description: str) -> List[str]:
        """Auto-detect elements that should be preserved"""
        
        # Common preservation keywords
        always_preserve = [
            "walls", "windows", "ceiling", "doors",
            "built-in shelving", "architectural molding"
        ]
        
        # Check if description mentions furniture
        furniture_keywords = ["sofa", "table", "chair", "bed", "desk", "cabinet"]
        preserve = always_preserve.copy()
        
        desc_lower = description.lower()
        for keyword in furniture_keywords:
            if keyword in desc_lower and "remove" not in desc_lower:
                preserve.append(keyword)
        
        return preserve
    
    def _extract_change_elements(self, description: str) -> List[str]:
        """Extract what elements should be changed"""
        
        change_keywords = {
            "floor": ["flooring", "floor", "carpet", "tile", "hardwood", "laminate"],
            "walls": ["paint", "wallpaper", "wall color"],
            "countertops": ["countertop", "counter", "granite", "marble", "quartz"],
            "cabinets": ["cabinet", "cupboard"],
            "lighting": ["light", "fixture", "chandelier", "lamp"]
        }
        
        changes = []
        desc_lower = description.lower()
        
        for category, keywords in change_keywords.items():
            if any(keyword in desc_lower for keyword in keywords):
                changes.append(category)
        
        return changes
    
    def _build_dimension_labels(self, context: Dict[str, Any]) -> str:
        """Build dimension label instructions for compliance visualization"""
        
        if "code_clearances" in context:
            clearances = context["code_clearances"]
            return self.add_text_rendering_instructions(
                labels=[],
                measurements=clearances
            )
        
        return ""
    
    def build_material_swap_prompt(
        self,
        original_material: str,
        new_material: str,
        material_swatch_ref: Optional[str] = None,
        room_context: Optional[Dict[str, Any]] = None
    ) -> PromptTemplate:
        """
        Build prompt for material swap with texture accuracy.
        Based on "Material Swap" template from research.
        
        Args:
            original_material: Current material (e.g., "beige carpet")
            new_material: New material (e.g., "honey oak herringbone flooring")
            material_swatch_ref: Reference to material texture cache
            room_context: Room details
            
        Returns:
            PromptTemplate for material swap
        """
        
        subject = (
            f"Replace ONLY the {original_material} with {new_material}. "
        )
        
        if material_swatch_ref:
            subject += (
                f"Material Reference: Use the uploaded material swatch '{material_swatch_ref}' "
                f"for accurate texture, color, and scale. "
            )
        
        # Add room-specific context
        room_type = room_context.get("type", "room") if room_context else "room"
        subject += f"Context: This is a {room_type}."
        
        geometric = (
            "Constraint: Strictly preserve the geometry of all furniture, "
            "fixtures, walls, windows, and architectural features. "
            "Only the specified material surface should change. "
            "Maintain exact camera angle and perspective from the original image."
        )
        
        style = (
            "Style: Photorealistic interior with accurate material physics. "
            "Ensure the new material reflects light correctly based on existing window positions. "
            "Preserve all shadows, reflections, and ambient occlusion from the original scene. "
            "4K quality, professional visualization."
        )
        
        labeling = None
        if room_context and room_context.get("show_comparison"):
            labeling = "Text: Add subtle 'After' label in bottom-right corner."
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def build_before_after_prompt(
        self,
        transformation: str,
        split_orientation: str = "vertical",
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for before/after comparison visualization.
        
        Args:
            transformation: Description of transformation
            split_orientation: "vertical" or "horizontal" split
            
        Returns:
            PromptTemplate for before/after
        """
        
        subject = (
            f"Create a {split_orientation} split comparison image showing before and after {transformation}. "
            f"Left side: Original state. Right side: Transformed state."
        )
        
        geometric = (
            f"Layout: Perfect {split_orientation} split at 50% mark with a clean dividing line. "
            f"Both sides must maintain identical camera position, angle, and framing. "
            f"Ensure perfect alignment of architectural features across the split."
        )
        
        style = (
            "Style: High-quality architectural visualization. "
            "Both sides rendered with consistent lighting and quality. "
            "Professional before/after presentation standard."
        )
        
        labeling = (
            "Text Instructions: Add 'BEFORE' label on left side and 'AFTER' label on right side. "
            "Labels in clean sans-serif font, positioned at top corners."
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get Renovation specific negative prompts"""
        return get_negative_prompts(PromptMode.RENOVATION)
