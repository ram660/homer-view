"""
Plumbing Prompter
Specialized for plumbing repairs, installations, and diagnostics
Focus: Pipe routing, water flow, pressure safety, connection details
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate
from models.prompt_parameters import PromptParameters, SkillLevel, BudgetTier
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class PlumbingPrompter(BasePrompter):
    """
    Prompt strategy for Plumbing mode.
    Optimized for: pipe connections, water flow visualization, pressure safety
    Visual style: Technical diagrams, cross-sections, water flow indicators
    
    DATASET RATIONALE: 39% of conversations are plumbing-related, making this
    the #1 most needed prompter category.
    """
    
    def __init__(self):
        super().__init__(PromptMode.TECHNICAL_REPAIR)  # Plumbing is technical repair category
        self.default_resolution = "2048x2048"
        self.default_style = "technical plumbing diagram,, clear cross-sections"
        
    def build_prompt(
        self,
        description: str,
        parameters: Optional[PromptParameters] = None,
        context: Optional[Dict[str, Any]] = None,
        show_cross_section: bool = False,
        show_water_flow: bool = False,
        connection_type: Optional[str] = None,  # "threaded", "soldered", "pex", "compression"
        **kwargs
    ) -> PromptTemplate:
        """
        Build Plumbing prompt optimized for pipe connections and water safety.
        
        Args:
            description: Plumbing task description
            parameters: Unified prompt parameters
   context: Pipe sizes, materials, pressure ratings
            show_cross_section: Show cutaway view of pipes
            show_water_flow: Show water flow direction arrows
            connection_type: Type of pipe connection
            
        Returns:
            PromptTemplate optimized for plumbing visualization
        """
        # Use default parameters if not provided
        if parameters is None:
            parameters = PromptParameters()
        
        # Build subject based on validation mode
        if parameters.validation_mode:
            subject = self._build_validation_subject(description, context, parameters)
        elif show_cross_section:
            subject = self._build_cross_section_subject(description, context, parameters)
        else:
            subject = self._build_installation_subject(description, connection_type, context, parameters)
        
        # Build geometric constraints for plumbing
        constraints = self._build_plumbing_constraints(
            context, 
            show_cross_section,
            parameters
        )
        
        # Build style with water flow if requested
        style = self._build_plumbing_style(show_water_flow, parameters)
        
        # Build labeling for pipes and fittings
        labeling = self._build_plumbing_labels(context, connection_type, parameters)
        
        # Get negative prompts
        negative_prompts = self.get_negative_prompts()
        
        # Add budget-aware material selection
        if parameters.budget_tier != BudgetTier.UNSPECIFIED:
            negative_prompts.append(self._get_budget_exclusions(parameters.budget_tier))
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=negative_prompts
        )
    
    def _build_validation_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build subject for 'Is This Normal?' validation mode."""
        pipe_material = context.get("pipe_material", "copper") if context else "copper"
        
        subject = (
            f"Diagnostic analysis photo of {description} plumbing installation. "
            f"{pipe_material} pipes with RED CIRCLE markers highlighting potential issues: "
            f"leaks, corrosion, incorrect slope, poor connections, code violations. "
            f"GREEN CHECK markers on correct components. "
            f"YELLOW WARNING markers on concerns requiring attention."
        )
        
        if parameters.skill_level == SkillLevel.BEGINNER:
            subject += " Annotate with clear explanatory text for each marked issue."
        
        return subject
    
    def _build_cross_section_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build subject for cross-section/cutaway view."""
        pipe_material = context.get("pipe_material", "copper") if context else "copper"
        pipe_size = context.get("pipe_size", "3/4 inch") if context else "3/4 inch"
        
        return (
            f"Technical cutaway cross-section diagram of {description}. "
            f"Show {pipe_size} {pipe_material} pipe interior visible, wall thickness, "
            f"connection fittings in exploded detail, thread profiles if threaded, "
            f"solder joints if soldered, compression rings if compression fitting. "
            f"Water flow path visible with directional arrows."
        )
    
    def _build_installation_subject(
        self,
        description: str,
        connection_type: Optional[str],
        context: Optional[Dict[str, Any]],
        parameters: PromptParameters
    ) -> str:
        """Build standard installation subject."""
        pipe_material = context.get("pipe_material", "copper") if context else "copper"
        
        subject = f"Professional plumbing installation diagram of {description} using {pipe_material} pipes"
        
        # Add connection type details
        if connection_type:
            connection_details = {
                "threaded": "with clearly visible pipe threads and Teflon tape application",
                "soldered": "showing flux application and solder joint formation",
                "pex": "with crimp rings or expansion fittings clearly labeled",
                "compression": "with compression nut, ferrule, and olive components separated"
            }
            subject += f", {connection_details.get(connection_type, '')}"
        
        subject += "."
        
        # Add material preference based on budget
        if parameters.budget_tier != BudgetTier.UNSPECIFIED:
            subject += f" Use {parameters.get_material_preference()}."
        
        # Add complexity based on skill level
        if parameters.skill_level == SkillLevel.BEGINNER:
            subject += " Extremely detailed, step-by-step beginner-friendly visualization."
        elif parameters.skill_level == SkillLevel.ADVANCED:
            subject += " Professional-level concise diagram."
        
        return subject
    
    def _build_plumbing_constraints(
        self,
        context: Optional[Dict[str, Any]],
        show_cross_section: bool,
        parameters: PromptParameters
    ) -> str:
        """Build geometric constraints for plumbing accuracy."""
        constraints = []
        
        # Pipe sizing accuracy
        if context and "pipe_size" in context:
            pipe_size = context["pipe_size"]
            constraints.append(
                f"Pipe diameter: {pipe_size} (maintain accurate proportions relative to fittings)"
            )
        
        # Slope for drainage
        if context and context.get("is_drain", False):
            constraints.append(
                "Drainage pipe: minimum 1/4 inch per foot slope visible, "
                "use angle indicators to show proper drainage fall"
            )
        
        # Pressure ratings
        if context and "pressure_rating" in context:
            constraints.append(
                f"Pressure rating: {context['pressure_rating']} PSI "
                "(use color coding: green=safe, yellow=caution, red=danger)"
            )
        
        # Cross-section geometry
        if show_cross_section:
            constraints.append(
                "Cutaway view: 45-degree angle cut showing pipe interior, "
                "wall thickness to scale, connection threads or solder visible"
            )
        
        # Safety clearances
        if parameters.emphasize_safety or parameters.safety_level == "maximum":
            constraints.append(
                "Show minimum clearances: 6 inches from electrical, "
                "3 inches from structural members, access panel locations marked"
            )
        
        return " ".join(constraints) if constraints else None
    
    def _build_plumbing_style(
        self,
        show_water_flow: bool,
        parameters: PromptParameters
    ) -> str:
        """Build visual style for plumbing diagrams."""
        style = [
            "professional plumbing technical diagram",
            "clean white background",
            "sharp focus on pipe connections",
            "photorealistic pipe materials and textures"
        ]
        
        # Water flow visualization
        if show_water_flow:
            style.append(
                "blue directional arrows showing water flow path, "
                "arrow thickness indicates flow volume"
            )
        
        # Color coding for safety
        if parameters.emphasize_safety:
            style.append(
                "color-coded safety zones: "
                "red=high pressure danger, yellow=caution, green=safe working pressure"
            )
        
        # Lighting style based on context
        if parameters.validation_mode:
            style.append("bright diagnostic lighting revealing all details")
        else:
            style.append("even professional lighting, minimal shadows")
        
        return ", ".join(style)
    
    def _build_plumbing_labels(
        self,
        context: Optional[Dict[str, Any]],
        connection_type: Optional[str],
        parameters: PromptParameters
    ) -> str:
        """Build labeling instructions for plumbing components."""
        labels_needed = []
        
        # Basic component labels
        if parameters.show_tool_labels:
            labels_needed.append("'Pipe Wrench', 'Tubing Cutter', 'Torch' (if soldering)")
        
        # Pipe specifications
        if context:
            if "pipe_size" in context:
                labels_needed.append(f"'{context['pipe_size']}'")
            if "pipe_material" in context:
                labels_needed.append(f"'{context['pipe_material']}'")
        
        # Connection-specific labels
        if connection_type:
            connection_labels = {
                "threaded": ["'Male Thread'", "'Female Thread'", "'Pipe Dope/Teflon Tape'"],
                "soldered": ["'Flux'", "'Solder Joint'", "'Heat Zone'"],
                "pex": ["'Crimp Ring'", "'PEX Tubing'", "'Fitting'"],
                "compression": ["'Compression Nut'", "'Ferrule'", "'Olive'"]
            }
            labels_needed.extend(connection_labels.get(connection_type, []))
        
        # Safety labels
        if parameters.safety_level in ["standard", "maximum"]:
            labels_needed.append("'Shut Off Water Supply First'")
            labels_needed.append("'Pressure Release Valve'")
        
        # Measurement labels
        if parameters.show_measurements:
            labels_needed.append("dimension arrows showing pipe lengths and spacing")
        
        if not labels_needed:
            return None
        
        return (
            f"Text Labels: Render legible labels {', '.join(labels_needed)} "
            f"using clean sans-serif font. Place labels with leader lines pointing to components."
        )
    
    def _get_budget_exclusions(self, budget_tier: BudgetTier) -> str:
        """Get material exclusions based on budget."""
        if budget_tier == BudgetTier.BUDGET:
            return "no luxury fixtures, no designer faucets, no premium brass fittings"
        elif budget_tier == BudgetTier.PREMIUM:
            return "no plastic fittings, no economy fixtures, no basic chrome"
        return ""
    
    def build_pipe_routing_diagram(
        self,
        start_point: str,
        end_point: str,
        pipe_run_description: str,
        parameters: Optional[PromptParameters] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for pipe routing from point A to point B.
        
        Args:
            start_point: Starting location (e.g., "water heater")
            end_point: Ending location (e.g., "kitchen sink")
            pipe_run_description: Description of the routing path
            parameters: Unified parameters
            
        Returns:
            PromptTemplate for pipe routing visualization
        """
        if parameters is None:
            parameters = PromptParameters()
        
        subject = (
            f"Bird's-eye view plumbing diagram showing pipe route from {start_point} to {end_point}. "
            f"{pipe_run_description}. "
            f"Blue arrows show cold water path, red arrows show hot water path. "
            f"Label all fittings: elbows, tees, valves, transitions. "
            f"Show pipe support brackets every 6 feet. "
            f"Indicate wall penetrations and floor penetrations."
        )
        
        constraints = (
            "Isometric 3D view showing vertical and horizontal runs. "
            "Maintain proper pipe slope for drainage if applicable. "
            "Show clearances from obstacles (joists, ducts, wiring)."
        )
        
        style = (
            "architectural plumbing schematic style, "
            "clean lines, professional CAD-like appearance, "
            "color-coded pipes (blue=cold, red=hot, gray=drain), "
            "white background for clarity"
        )
        
        labeling = (
            f"Label key points: '{start_point}', '{end_point}', "
            f"pipe sizes at each segment, "
            f"elevation changes with measurements, "
            f"shut-off valve locations"
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def build_leak_diagnostic_prompt(
        self,
        leak_location: str,
        symptoms: List[str],
        parameters: Optional[PromptParameters] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for leak diagnostics ("Is this normal?" validation).
        
        Dataset pattern: Users often ask "is this leak normal?"
        
        Args:
            leak_location: Where the leak is occurring
            symptoms: List of observed symptoms
            parameters: Unified parameters
            
        Returns:
            PromptTemplate for diagnostic visualization
        """
        if parameters is None:
            parameters = PromptParameters()
        
        # Force validation_mode for diagnostic
        parameters.validation_mode = True
        parameters.emphasize_safety = True
        
        symptom_text = ", ".join(symptoms)
        
        subject = (
            f"Diagnostic close-up photo of {leak_location} showing: {symptom_text}. "
            f"RED ARROWS pointing to leak source. "
            f"YELLOW HIGHLIGHTS on water stains or corrosion. "
            f"GREEN CHECK on components that appear normal. "
            f"Annotate with severity: 'CRITICAL - Shut off water immediately', "
            f"'URGENT - Repair within 24 hours', or 'MINOR - Schedule repair'."
        )
        
        constraints = (
            "Close-up view showing connection detail. "
            "Multiple angles if helpful for diagnosis. "
            "Show water damage extent clearly."
        )
        
        style = (
            "photorealistic inspection photo, "
            "bright diagnostic lighting revealing all detail, "
            "medical-style annotated imagery, "
            "clear contrast to highlight issues"
        )
        
        labeling = (
            "Diagnostic labels: identify leak source, "
            "suggest repair method, "
            "estimate urgency (emergency/urgent/routine), "
            "recommended next steps"
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get Plumbing specific negative prompts."""
        return get_negative_prompts("plumbing") + [
            "cartoonish pipes", 
            "unrealistic water behavior",
            "incorrect pipe materials",
            "missing safety shut-offs",
            "improper pipe supports",
            "incorrect thread direction",
            "backward water flow arrows",
            "missing pressure relief valves",
            "code violations",
            "cross-connections (water and drain)",
            "people in image",
            "marketing logos",
            "unrelated objects"
        ]


# Singleton instance
plumbing_prompter = PlumbingPrompter()
