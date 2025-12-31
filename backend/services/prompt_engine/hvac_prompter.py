"""
HVAC Prompter
Specialized for HVAC system repairs, installations, and diagnostics
Focus: Duct routing, airflow patterns, thermostat wiring, energy efficiency
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate
from models.prompt_parameters import PromptParameters, SkillLevel
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class HVACPrompter(BasePrompter):
    """
    Prompt strategy for HVAC mode.
    Optimized for: duct design, thermostat wiring, airflow visualization
    Visual style: Technical HVAC diagrams, airflow indicators, color-coded wiring
    
    DATASET RATIONALE: 12% of conversations are HVAC-related
    """
    
    def __init__(self):
        super().__init__(PromptMode.TECHNICAL_REPAIR)
        self.default_resolution = "2048x2048"
        self.default_style = "professional HVAC technical diagram, clean airflow visualization"
        
    def build_prompt(
        self,
        description: str,
        parameters: Optional[PromptParameters] = None,
        context: Optional[Dict[str, Any]] = None,
        show_airflow: bool = True,
        show_duct_routing: bool = False,
        **kwargs
    ) -> PromptTemplate:
        """
        Build HVAC prompt optimized for heating/cooling systems.
        
        Args:
            description: HVAC task description
            parameters: Unified prompt parameters
            context: System specs, BTU ratings, duct sizes
            show_airflow: Visualize air movement with arrows
            show_duct_routing: Show ductwork layout
            
        Returns:
            PromptTemplate for HVAC visualization
        """
        if parameters is None:
            parameters = PromptParameters()
        
        # Build subject
        if parameters.validation_mode:
            subject = self._build_validation_subject(description, context, parameters)
        elif show_duct_routing:
            subject = self._build_duct_routing_subject(description, context)
        else:
            subject = self._build_installation_subject(description, context, parameters)
        
        # Constraints
        constraints = self._build_hvac_constraints(context, show_airflow)
        
        # Style
        style = self._build_hvac_style(show_airflow, parameters)
        
        # Labels
        labeling = self._build_hvac_labels(context, parameters)
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def _build_validation_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build validation mode subject for HVAC diagnostics."""
        return (
            f"HVAC diagnostic analysis of {description}. "
            f"RED CIRCLES mark problems: poor airflow, incorrect wiring, leaks, inefficiency. "
            f"GREEN CHECKS mark correct installations. "
            f"YELLOW cautions for maintenance needs. "
            f"Temperature zones shown with thermal color map."
        )
    
    def _build_duct_routing_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for duct layout visualization."""
        return (
            f"Isometric 3D ductwork layout diagram for {description}. "
            f"Show main trunk line, branch ducts, supply vents, return vents. "
            f"Label duct sizes (6-inch, 8-inch, 10-inch) at each section. "
            f"Show insulation wrapping on ducts. "
            f"Indicate airflow direction with blue arrows."
        )
    
    def _build_installation_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build standard installation subject."""
        subject = f"Professional HVAC installation diagram for {description}"
        
        if context and "system_type" in context:
            system_type = context["system_type"]
            subject += f", {system_type} system"
        
        subject += ". Show all components clearly labeled."
        
        if parameters.skill_level == SkillLevel.BEGINNER:
            subject += " Beginner-friendly with detailed annotations."
        
        return subject
    
    def _build_hvac_constraints(
        self,
        context: Optional[Dict[str, Any]],
        show_airflow: bool
    ) -> str:
        """Build geometric constraints."""
        constraints = []
        
        if show_airflow:
            constraints.append(
                "Airflow arrows: blue for supply (cooled/heated air), "
                "gray for return air, arrow size indicates CFM volume"
            )
        
        if context and "btu_rating" in context:
            constraints.append(
                f"System capacity: {context['btu_rating']} BTU "
                "(size equipment proportionally)"
            )
        
        return " ".join(constraints) if constraints else None
    
    def _build_hvac_style(
        self,
        show_airflow: bool,
        parameters: PromptParameters
    ) -> str:
        """Build visual style."""
        style = [
            "professional HVAC technical diagram",
            "white background",
            "clean mechanical drawing style"
        ]
        
        if show_airflow:
            style.append(
                "animated-style airflow arrows, "
                "thermal gradient coloring (blue=cold, red=hot)"
            )
        
        return ", ".join(style)
    
    def _build_hvac_labels(
        self,
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build labeling logic."""
        labels = []
        
        if parameters.show_tool_labels:
            labels.append("'Multimeter', 'Wire Strippers', 'Screwdriver'")
        
        labels.append("component labels on thermostat, air handler, condenser")
        
        if context and "duct_sizes" in context:
            labels.append(f"duct dimension labels showing sizes")
        
        if not labels:
            return None
        
        return f"Label: {', '.join(labels)} with clear leader lines"
    
    def build_thermostat_wiring_diagram(
        self,
        thermostat_model: str,
        wire_count: int,
        parameters: Optional[PromptParameters] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build color-coded thermostat wiring diagram.
        
        Common HVAC question from dataset: thermostat installation/troubleshooting
        
        Args:
            thermostat_model: Thermostat model/type
            wire_count: Number of wires (4, 5, 8, etc.)
            parameters: Unified parameters
        """
        if parameters is None:
            parameters = PromptParameters()
        
        wire_colors = {
            "R": "red (24V power)",
            "C": "blue/black (common)",
            "W": "white (heat)",
            "Y": "yellow (cooling)",
            "G": "green (fan)",
            "O/B": "orange (reversing valve)"
        }
        
        subject = (
            f"Close-up wiring diagram for {thermostat_model} thermostat installation. "
            f"Show all {wire_count} wires with EXACT color coding: "
            f"{', '.join([f'{k}={v}' for k, v in list(wire_colors.items())[:wire_count]])}. "
            f"Terminal labels clearly visible on thermostat base. "
            f"Wire routing from wall to terminals shown step-by-step."
        )
        
        constraints = (
            "Extreme close-up of terminal block. "
            "Each wire has color-matched label showing terminal letter. "
            "Correct wire insertion depth shown."
        )
        
        style = (
            "photorealistic electrical diagram, "
            "bright lighting revealing all wire colors accurately, "
            "professional installation manual style"
        )
        
        labeling = (
            "Label each wire: 'R-Wire (Red)' with arrow to terminal, "
            "voltage warning '24V AC', "
            "wiring sequence numbers (1, 2, 3...)"
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get HVAC-specific negative prompts."""
        return get_negative_prompts("hvac") + [
            "incorrect wire colors",
            "unsafe electrical connections",
            "missing polarity indicators",
            "unrealistic airflow",
            "cartoonish equipment",
            "people in image",
            "marketing logos"
        ]


# Singleton instance
hvac_prompter = HVACPrompter()
