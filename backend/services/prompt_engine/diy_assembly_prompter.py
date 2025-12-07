"""
DIY Assembly Prompter
Specialized for furniture assembly, tool-focused step-by-step guides
Focus: Object consistency, close-ups, exploded views
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class DIYAssemblyPrompter(BasePrompter):
    """
    Prompt strategy for DIY Assembly mode.
    Optimized for: tool clarity, part identification, step-by-step actions
    Visual style: IKEA-style, isometric, clean backgrounds
    """
    
    def __init__(self):
        super().__init__(PromptMode.DIY_ASSEMBLY)
        self.default_perspective = "isometric 3/4 view"
        self.default_background = "pure white background (#FFFFFF)"
        
    def build_prompt(
        self,
        description: str,
        context: Optional[Dict[str, Any]] = None,
        step_number: Optional[int] = None,
        is_exploded_view: bool = False,
        parts_to_label: Optional[List[str]] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build DIY Assembly prompt optimized for tool/part clarity.
        
        Args:
            description: Assembly action description
            context: Dimensions, materials, project type
            step_number: Current step number for labeling
            is_exploded_view: Generate exploded view diagram
            parts_to_label: List of part names to label (A, B, C...)
            
        Returns:
            PromptTemplate for DIY assembly
        """
        
        # Subject Definition
        if is_exploded_view:
            subject = self._build_exploded_view_subject(description, context)
        else:
            subject = self._build_assembly_action_subject(
                description, step_number, context
            )
        
        # Geometric Constraint
        geometric = (
            f"Rendered in {self.default_perspective}. "
            f"Components maintain consistent scale and proportion."
        )
        
        if is_exploded_view:
            geometric += (
                " Parts are separated along the vertical Y-axis "
                "with 10cm visual separation intervals."
            )
        
        # Style Modifier
        style = (
            f"Style: Clean technical illustration with {self.default_background}. "
            f"Vector line-art aesthetic, black lines, no shading, no ambient occlusion. "
            f"Sharp focus throughout, no depth of field. "
            f"Professional assembly manual quality."
        )
        
        # Labeling Logic
        labeling = None
        if parts_to_label:
            labels = [chr(65 + i) for i in range(len(parts_to_label))]  # A, B, C...
            labeling = self.add_text_rendering_instructions(
                labels=labels,
                measurements=context.get("dimensions") if context else None
            )
        elif step_number:
            labeling = (
                f"Text: Render 'Step {step_number}' in a clean circular badge "
                f"at the top-left corner."
            )
        
        # Negative Prompts
        category = context.get("category", "general") if context else "general"
        negative_prompts = self.get_negative_prompts()
        
        # Add furniture-specific if applicable
        if context and "furniture" in context.get("project_type", "").lower():
            negative_prompts.extend(get_negative_prompts(
                PromptMode.DIY_ASSEMBLY,
                "furniture"
            ))
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=negative_prompts
        )
    
    def _build_exploded_view_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for exploded view diagrams"""
        
        project_type = context.get("project_type", "furniture") if context else "furniture"
        
        subject = (
            f"A technical exploded-view illustration of {description}. "
            f"Type: {project_type} assembly. "
            f"All individual components are visible and clearly separated."
        )
        
        return subject
    
    def _build_assembly_action_subject(
        self,
        description: str,
        step_number: Optional[int],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for assembly action steps"""
        
        step_prefix = f"Step {step_number}: " if step_number else ""
        
        subject = (
            f"{step_prefix}Technical illustration showing {description}. "
            f"Focus on the specific assembly action being performed."
        )
        
        # Add tool/hand context if needed
        if any(word in description.lower() for word in ["screw", "drill", "hammer", "attach"]):
            subject += (
                " Show the necessary tools in use. "
                "Tools should match professional DIY quality."
            )
        
        return subject
    
    def build_knolling_layout_prompt(
        self,
        parts: List[Dict[str, str]],
        project_name: str
    ) -> PromptTemplate:
        """
        Build prompt for knolling photography layout (parts inventory).
        Based on "Smart Diagram" template from research.
        
        Args:
            parts: List of parts with names and descriptions
            project_name: Name of the project
            
        Returns:
            PromptTemplate for knolling layout
        """
        
        # List all parts
        parts_list = ", ".join([p.get("name", f"part {i}") for i, p in enumerate(parts)])
        
        subject = (
            f"A knolling photography layout of all components for {project_name}. "
            f"Parts shown: {parts_list}. "
            f"Arranged in an organized grid pattern with equal spacing."
        )
        
        geometric = (
            "Top-down orthographic view. "
            "All items arranged at consistent heights. "
            "Parallel alignment with edges."
        )
        
        style = (
            f"Style: Professional product photography with {self.default_background}. "
            f"Soft, uniform overhead studio lighting. "
            f"High contrast, crisp shadows. "
            f"4K quality, sharp focus on all items."
        )
        
        # Label each part
        labels = [chr(65 + i) for i in range(len(parts))]
        labeling = self.add_text_rendering_instructions(labels=labels)
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def build_action_shot_with_safety_prompt(
        self,
        tool_name: str,
        action: str,
        safety_warning: str,
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for action shot with safety warning overlay.
        Based on "Action Shot with Safety" template.
        
        Args:
            tool_name: Name of tool being used
            action: Action being performed
            safety_warning: Safety warning text to display
            
        Returns:
            PromptTemplate with safety label
        """
        
        subject = (
            f"Photorealistic first-person POV shot of hands wearing heavy-duty work gloves "
            f"using a {tool_name} to {action}. "
            f"Show proper grip and tool positioning."
        )
        
        geometric = (
            "Camera angle: Over-the-shoulder perspective. "
            "Focus: Sharp focus on the tool's active area (blade tip, drill bit, etc.). "
            "Composition: Rule of thirds, tool positioned at power point."
        )
        
        style = (
            "Style: Professional instructional photography. "
            "Natural workshop lighting with soft shadows. "
            "Slightly desaturated colors for technical feel. "
            "High detail on safety-critical areas."
        )
        
        # Safety label will be added via build_safety_labels method
        labeling = (
            f"Safety Overlay: Render a translucent red warning label at the bottom center "
            f"with the text '{safety_warning.upper()}' in bold white sans-serif font. "
            f"Label should be clearly legible but not obscure the action."
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get DIY Assembly specific negative prompts"""
        return get_negative_prompts(PromptMode.DIY_ASSEMBLY)
