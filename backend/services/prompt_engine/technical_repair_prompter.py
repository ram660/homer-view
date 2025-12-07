"""
Technical Repair Prompter
Specialized for electrical, plumbing, HVAC repair guides
Focus: Safety compliance, search grounding, technical accuracy
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate, SafetyLabel
from .base_prompter import BasePrompter
from .negative_prompts import (
    get_negative_prompts,
    get_safety_critical_negatives,
    get_technical_accuracy_negatives
)


class TechnicalRepairPrompter(BasePrompter):
    """
    Prompt strategy for Technical Repair mode.
    Optimized for: safety labels, code compliance, search-grounded accuracy
    Visual style: Technical schematics, POV tool usage, cutaway views
    """
    
    # High-risk categories requiring human review
    HIGH_RISK_CATEGORIES = ["electrical", "gas", "structural", "hvac", "pressure"]
    
    def __init__(self):
        super().__init__(PromptMode.TECHNICAL_REPAIR)
        self.enable_search_grounding = True
        self.mandatory_safety_labels = True
        
    def build_prompt(
        self,
        description: str,
        context: Optional[Dict[str, Any]] = None,
        category: str = "general",
        use_search_grounding: bool = True,
        show_cutaway: bool = False,
        **kwargs
    ) -> PromptTemplate:
        """
        Build Technical Repair prompt with safety compliance.
        
        Args:
            description: Repair action description
            context: Equipment specs, safety requirements
            category: electrical, plumbing, hvac, etc.
            use_search_grounding: Enable search for part verification
            show_cutaway: Show internal components (X-ray view)
            
        Returns:
            PromptTemplate with safety labels and grounding
        """
        
        # Subject Definition with search grounding
        if use_search_grounding and self.enable_search_grounding:
            subject = self._build_grounded_subject(description, category, context)
        else:
            subject = self._build_standard_subject(description, category)
        
        # Add cutaway visualization if requested
        if show_cutaway:
            subject += self._build_cutaway_instructions(category)
        
        # Geometric Constraint
        geometric = self._build_technical_constraints(category, show_cutaway)
        
        # Style Modifier - professional technical documentation style
        style = (
            f"Style: Professional technical illustration for {category} repair manual. "
            f"Clear, clinical photography with bright, even lighting. "
            f"Sharp focus on all critical components. "
            f"Technical documentation quality, not artistic interpretation."
        )
        
        # Labeling Logic - include safety labels and part identification
        labeling = self._build_technical_labeling(category, context)
        
        # Negative Prompts - critical for safety
        negative_prompts = self.get_negative_prompts()
        negative_prompts.extend(get_safety_critical_negatives())
        negative_prompts.extend(get_technical_accuracy_negatives())
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=negative_prompts
        )
    
    def _build_grounded_subject(
        self,
        description: str,
        category: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject with search grounding for technical accuracy"""
        
        # Extract  specific equipment/part names
        equipment = context.get("equipment", "device") if context else "device"
        part_name = context.get("part_name") if context else None
        
        subject = (
            f"Grounding Instruction: Search for '{equipment} {description}' "
            f"to verify visual appearance and technical specifications. "
        )
        
        if part_name:
            subject += (
                f"Specifically verify the visual characteristics of '{part_name}'. "
            )
        
        subject += (
            f"Generate a technical illustration showing {description} on a {equipment}. "
            f"Based on search findings, ensure accurate depiction of: "
            f"component colors, connection points, mounting locations, and part geometry."
        )
        
        return subject
    
    def _build_standard_subject(
        self,
        description: str,
        category: str
    ) -> str:
        """Build standard subject without grounding"""
        return (
            f"Technical illustration for {category} repair: {description}. "
            f"Show clear, accurate depiction of components and procedure."
        )
    
    def _build_cutaway_instructions(self, category: str) -> str:
        """Build X-ray/cutaway visualization instructions"""
        return (
            " Visualization Style: Structural cutaway illustration. "
            "Show internal components by rendering the outer casing as semi-transparent. "
            "Internal parts should be fully visible and clearly labeled. "
            "Use color coding to distinguish different systems (wiring vs. plumbing vs. mechanical)."
        )
    
    def _build_technical_constraints(
        self,
        category: str,
        show_cutaway: bool
    ) -> str:
        """Build geometric constraints for technical accuracy"""
        
        constraints = []
        
        if category == "electrical":
            constraints.append(
                "Wiring must follow NEC color codes: "
                "black/red (hot), white (neutral), green/bare copper (ground)."
            )
        elif category == "plumbing":
            constraints.append(
                "Pipes must maintain correct material appearance: "
                "copper (reddish-brown), PVC (white), PEX (colored)."
            )
        
        # Standard technical constraints
        constraints.extend([
            "Maintain correct scale and proportion for all parts.",
            "Show proper orientation and alignment of components.",
            "Ensure all connection points are clearly visible."
        ])
        
        if show_cutaway:
            constraints.append(
                "Cutaway should reveal internal structure without distorting outer shape."
            )
        
        return " ".join(constraints)
    
    def _build_technical_labeling(
        self,
        category: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build labeling instructions for technical diagrams"""
        
        labeling_parts = []
        
        # Add part labels
        if context and "parts" in context:
            parts = context["parts"]
            labels = [p.get("label", p.get("name", "")) for p in parts]
            if labels:
                labeling_parts.append(
                    self.add_text_rendering_instructions(labels=labels)
                )
        
        # Add measurement callouts
        if context and "measurements" in context:
            labeling_parts.append(
                self.add_text_rendering_instructions(
                    labels=[],
                    measurements=context["measurements"]
                )
            )
        
        # Category-specific labels
        if category == "electrical":
            labeling_parts.append(
                "Label Requirement: Clearly mark voltage ratings, "
                "amperage, and polarity (+/-) where applicable."
            )
        elif category == "plumbing":
            labeling_parts.append(
                "Label Requirement: Mark hot/cold lines, "
                "pipe sizes (diameter), and flow direction arrows."
            )
        
        return " ".join(labeling_parts) if labeling_parts else ""
    
    def build_code_compliance_prompt(
        self,
        code_type: str,
        requirement: str,
        room_type: str,
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for building code compliance visualization.
        Based on "Code Compliance Visual" template.
        
        Args:
            code_type: NKBA, NEC, IPC, etc.
            requirement: Specific requirement (e.g., "minimum clearance")
            room_type: kitchen, bathroom, etc.
            
        Returns:
            PromptTemplate with code visualization
        """
        
        subject = (
            f"Generate a top-down architectural diagram of a {room_type} layout. "
            f"Grounding: Search for '{code_type} {requirement} standards'. "
            f"Based on search results, visualize the compliance requirement."
        )
        
        geometric = (
            "Layout: Orthographic top-down view. "
            "Show all relevant fixtures and their positions. "
            "Use dimension arrows to indicate clearances and distances."
        )
        
        style = (
            "Style: Professional architectural compliance diagram. "
            "Clean line-art with color coding for compliant (green) and non-compliant (red) areas. "
            "Technical blueprint aesthetic."
        )
        
        labeling = (
            f"Text Instructions: Based on search findings, render dimension labels showing "
            f"the minimum required measurements for {requirement}. "
            f"Add a text box citing the specific {code_type} code section."
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def build_pov_tool_usage_prompt(
        self,
        tool_name: str,
        action: str,
        critical_detail: str,
        category: str,
        **kwargs
    ) -> PromptTemplate:
        """
        Build first-person POV shot of correct tool usage.
        Critical for showing proper procedures.
        
        Args:
            tool_name: Specific tool being used
            action: Action being performed
            critical_detail: Key detail to show (e.g., "multimeter dial set to V~")
            category: electrical, plumbing, etc.
            
        Returns:
            PromptTemplate for POV tool usage
        """
        
        subject = (
            f"First-person point-of-view shot of hands wearing appropriate safety gear "
            f"using a {tool_name} to {action}. "
            f"Critical Detail: {critical_detail}. "
            f"Show this detail in sharp focus."
        )
        
        geometric = (
            "Camera Angle: Over-the-shoulder POV. "
            "Focus: Shallow depth of field with sharp focus on the critical detail area. "
            "Hands positioned naturally as they would during actual work."
        )
        
        style = (
            f"Style: Professional instructional photography for {category} repair. "
            f"Good workshop lighting showing tool clearly. "
            f"Realistic work environment context."
        )
        
        # Get safety labels for this action
        safety_labels = self.build_safety_labels([action], category)
        labeling = ""
        
        if safety_labels:
            primary_label = safety_labels[0]
            labeling = (
                f"Safety Label: Render a {primary_label.background_color} warning label "
                f"with '{primary_label.signal_word}: {primary_label.hazard_description}' "
                f"at the {primary_label.position}."
            )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def requires_human_review(self, category: str) -> bool:
        """Check if category requires human expert review"""
        return category.lower() in self.HIGH_RISK_CATEGORIES
    
    def get_negative_prompts(self) -> List[str]:
        """Get Technical Repair specific negative prompts"""
        return get_negative_prompts(PromptMode.TECHNICAL_REPAIR)
