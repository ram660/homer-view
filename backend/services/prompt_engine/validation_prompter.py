"""
Validation Prompter
Specialized for "Is This Normal?" assessments and installation validation
Focus: Issue detection, code compliance checking, safety validation
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate, SafetyLabel
from models.prompt_parameters import PromptParameters
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class ValidationPrompter(BasePrompter):
    """
    Prompt strategy for Validation/Assessment mode.
    Optimized for: defect detection, code compliance, "is this safe?" questions
    Visual style: Annotated photos, diagnostic overlays, red/yellow/green markers
    
    DATASET RATIONALE: 163 conversations seek validation ("is this normal?"),
    17% of workflows are installation assessment
    """
    
    def __init__(self):
        super().__init__(PromptMode.TECHNICAL_REPAIR)
        self.default_resolution = "2048x2048"
        self.default_style = "diagnostic inspection photo, medical-style annotations"
        
    def build_prompt(
        self,
        description: str,
        parameters: Optional[PromptParameters] = None,
        context: Optional[Dict[str, Any]] = None,
        assessment_type: str = "general",  # "safety", "code", "quality", "general"
        **kwargs
    ) -> PromptTemplate:
        """
        Build validation prompt for "Is This Normal?" assessments.
        
        Args:
            description: What needs assessment  
            parameters: Unified parameters (validation_mode automatically set)
            context: Category, code requirements, expected standards
            assessment_type: Type of validation needed
            
        Returns:
            PromptTemplate with diagnostic annotations
        """
        if parameters is None:
            parameters = PromptParameters()
        
        # Force validation mode
        parameters.validation_mode = True
        
        # Build subject based on assessment type
        if assessment_type == "safety":
            subject = self._build_safety_assessment_subject(description, context)
        elif assessment_type == "code":
            subject = self._build_code_compliance_subject(description, context)
        elif assessment_type == "quality":
            subject = self._build_quality_assessment_subject(description, context)
        else:
            subject = self._build_general_validation_subject(description, context)
        
        # Constraints for clear issue identification
        constraints = self._build_validation_constraints(assessment_type)
        
        # Diagnostic-style visuals
        style = self._build_validation_style(parameters)
        
        # Clear annotation labels
        labeling = self._build_validation_labels(assessment_type, parameters)
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def _build_safety_assessment_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for safety validation."""
        category = context.get("category", "general") if context else "general"
        
        return (
            f"Safety inspection photo of {description} ({category}). "
            f"RED DANGER markers on immediate safety hazards with text 'DANGER: [specific risk]'. "
            f"ORANGE WARNING markers on potential hazards with 'WARNING: [concern]'. "
            f"YELLOW CAUTION on items needing attention. "
            f"GREEN SAFE checkmarks on correct/safe components. "
            f"Priority numbering: 1=critical, 2=important, 3=recommended."
        )
    
    def _build_code_compliance_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for code compliance check."""
        code_type = context.get("code_type", "general building code") if context else "general building code"
        
        return (
            f"Code compliance audit photo of {description}. "
            f"Reference: {code_type}. "
            f"RED 'CODE VIOLATION' markers on non-compliant items with code section cited. "
            f"YELLOW 'CODE CONCERN' on items that may need permit inspector review. "
            f"GREEN 'CODE COMPLIANT' on correct installations. "
            f"Annotate each with specific code requirement text."
        )
    
    def _build_quality_assessment_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject for workmanship quality assessment."""
        return (
            f"Quality inspection photo of {description}. "
            f"EXCELLENT markers (green) on professional-quality work. "
            f"ACCEPTABLE markers (yellow) on adequate but not perfect work. "
            f"POOR markers (red) on substandard work requiring correction. "
            f"Annotate specific issues: uneven spacing, gaps, poor finish, etc."
        )
    
    def _build_general_validation_subject(
        self,
        description: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build general 'is this normal?' validation."""
        return (
            f"Diagnostic assessment of {description}. "
            f"Answer: 'IS THIS NORMAL?' with clear YES/NO plus explanation. "
            f"If NO: RED circle highlighting the issue, annotated with: "
            f"1) What's wrong, 2) Why it's wrong, 3) How to fix it, 4) Urgency (immediate/soon/eventual). "
            f"If YES: GREEN checkmark with 'NORMAL - This is typical/expected'. "
            f"If UNCERTAIN: YELLOW '?' with 'MONITOR - Watch for [these signs]'."
        )
    
    def _build_validation_constraints(self, assessment_type: str) -> str:
        """Build geometric constraints for clear defect visibility."""
        constraints = [
            "Close-up view showing issue detail clearly",
            "Multiple annotation arrows if multiple issues",
            "Maintain photo realism (not overly edited)"
        ]
        
        if assessment_type == "code":
            constraints.append(
                "Include measurement overlays showing code-required dimensions "
                "(clearances, heights, spacing)"
            )
        
        return " ".join(constraints)
    
    def _build_validation_style(self, parameters: PromptParameters) -> str:
        """Build diagnostic inspection visual style."""
        style = [
            "photorealistic inspection photograph",
            "bright diagnostic lighting (no shadows hiding defects)",
            "medical/technical annotation style",
            "color-coded severity markers (red=critical, yellow=caution, green=good)"
        ]
        
        if parameters.emphasize_safety:
            style.append("bold DANGER/WARNING text clearly visible")
        
        return ", ".join(style)
    
    def _build_validation_labels(
        self,
        assessment_type: str,
        parameters: PromptParameters
    ) -> str:
        """Build annotation label instructions."""
        labels = []
        
        if assessment_type == "safety":
            labels.append(
                "'DANGER', 'WARNING', 'CAUTION', 'SAFE' labels with specific risk description"
            )
        elif assessment_type == "code":
            labels.append(
                "'CODE VIOLATION: [code section]', 'COMPLIANT' labels"
            )
        elif assessment_type == "quality":
            labels.append(
                "'EXCELLENT', 'ACCEPTABLE', 'POOR' quality markers with issue details"
            )
        else:
            labels.append(
                "'NORMAL / NOT NORMAL' determination with clear reasoning"
            )
        
        # Add urgency timeline
        labels.append(
            "Timeline labels: 'IMMEDIATE ACTION', 'FIX THIS WEEK', 'MONITOR', 'COSMETIC ONLY'"
        )
        
        # Professional recommendation
        if parameters.skill_level in ["beginner", "intermediate"]:
            labels.append(
                "'Call Professional' recommendation where appropriate"
            )
        
        return "Annotations: " + ", ".join(labels)
    
    def build_before_calling_pro_diagnostic(
        self,
        issue_description: str,
        category: str,
        parameters: Optional[PromptParameters] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build "check these 5 things before calling a pro" diagnostic guide.
        
        Dataset pattern: Users want to DIY assess before paying for professional.
        
        Args:
            issue_description: The problem observed
            category: plumbing, electrical, hvac, etc.
            parameters: Unified parameters
        """
        if parameters is None:
            parameters = PromptParameters()
        
        subject = (
            f"DIY diagnostic checklist for {issue_description} ({category}). "
            f"Show 5 numbered checkpoints to inspect BEFORE calling a professional. "
            f"Each checkpoint has: "
            f"1) Photo/diagram of what to check, "
            f"2) GREEN 'PASS' if normal, RED 'FAIL' if problem found, "
            f"3) Clear instruction text. "
            f"Final decision box: 'DIY FIXABLE' or 'CALL PROFESSIONAL NOW'."
        )
        
        constraints = (
            "5-panel layout, each panel shows one checkpoint. "
            "Numbered sequence (1→2→3→4→5). "
            "Decision flowchart arrows showing logic."
        )
        
        style = (
            "infographic style, "
            "easy-to-follow visual checklist, "
            "homeowner-friendly language, "
            "color-coded results (green=good, red=problem)"
        )
        
        labeling = (
            "Panel labels: 'CHECKPOINT 1: [name]', 'CHECKPOINT 2: [name]', etc. "
            "Result labels: 'PASS ✓' or 'FAIL ✗'. "
            "Final recommendation: 'DIY Solution' or 'Professional Required'"
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=constraints,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get validation-specific negative prompts."""
        return get_negative_prompts("validation") + [
            "vague annotations",
            "unclear issue markers",
            "missing severity indicators",
            "confusing labeling",
            "overly technical jargon (for beginner users)",
            "people in image",
            "marketing content"
        ]


# Singleton instance
validation_prompter = ValidationPrompter()
