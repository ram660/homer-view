"""
Base Prompter Abstract Class
All mode-specific prompters inherit from this base
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate, SafetyLabel


class BasePrompter(ABC):
    """
    Abstract base class for all prompt generation strategies.
    Implements common functionality and enforces mode-specific methods.
    """
    
    def __init__(self, mode: PromptMode):
        self.mode = mode
        self.default_resolution = "2048x2048"
        self.default_style = "photorealistic, professional"
        
    @abstractmethod
    def build_prompt(
        self,
        description: str,
        context: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> PromptTemplate:
        """
        Build mode-specific prompt template.
        
        Args:
            description: User's transformation/assembly description
            context: Additional context (dimensions, materials, etc.)
            **kwargs: Mode-specific parameters
            
        Returns:
            PromptTemplate with all components
        """
        pass
    
    @abstractmethod
    def get_negative_prompts(self) -> List[str]:
        """
        Get mode-specific negative prompts for quality control.
        
        Returns:
            List of negative prompt strings
        """
        pass
    
    def build_safety_labels(
        self,
        instructions: List[str],
        category: str
    ) -> List[SafetyLabel]:
        """
        Detect safety hazards and generate ANSI Z535 labels.
        
        Args:
            instructions: Step instructions to analyze
            category: Project category (electrical, plumbing, etc.)
            
        Returns:
            List of SafetyLabel objects
        """
        labels = []
        
        # High-risk keywords mapping
        hazard_keywords = {
            "DANGER": {
                "keywords": ["electricity", "voltage", "electrocution", "high voltage", "live wire"],
                "color": "red",
                "hazards": {
                    "electricity": "RISK OF ELECTROCUTION",
                    "voltage": "HIGH VOLTAGE",
                    "gas": "EXPLOSIVE GAS"
                }
            },
            "WARNING": {
                "keywords": ["sharp", "blade", "cutting", "saw", "drill", "power tool"],
                "color": "orange",
                "hazards": {
                    "sharp": "SHARP EDGES",
                    "blade": "ROTATING BLADE",
                    "cutting": "CUT HAZARD"
                }
            },
            "CAUTION": {
                "keywords": ["pinch", "crush", "heavy", "lifting", "pressure"],
                "color": "yellow",
                "hazards": {
                    "pinch": "PINCH POINT",
                    "heavy": "HEAVY OBJECT",
                    "pressure": "UNDER PRESSURE"
                }
            }
        }
        
        instruction_text = " ".join(instructions).lower()
        
        for signal_word, config in hazard_keywords.items():
            for keyword in config["keywords"]:
                if keyword in instruction_text:
                    # Find matching hazard description
                    hazard = config["hazards"].get(
                        keyword,
                        f"{keyword.upper()} HAZARD"
                    )
                    
                    labels.append(SafetyLabel(
                        signal_word=signal_word,
                        hazard_description=hazard,
                        background_color=config["color"],
                        text_color="white",
                        position="top-right"
                    ))
                    break  # One label per signal word
        
        return labels
    
    def add_text_rendering_instructions(
        self,
        labels: List[str],
        measurements: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Generate text-in-generation instructions for Nano Banana Pro.
        
        Args:
            labels: Text labels to render (A, B, C or part names)
            measurements: Dimension labels to display
            
        Returns:
            Text rendering instruction string
        """
        instructions = []
        
        if labels:
            label_str = ", ".join(f"'{label}'" for label in labels)
            instructions.append(
                f"Text Instructions: Render legible labels {label_str} "
                f"using clean sans-serif font. Place labels with leader lines pointing to components."
            )
        
        if measurements:
            dim_strs = [f"'{key}: {value}'" for key, value in measurements.items()]
            instructions.append(
                f"Dimension Labels: Display measurements {', '.join(dim_strs)} "
                f"with dimension arrows and clear text."
            )
        
        return " ".join(instructions)
    
    def build_context_cache_reference(self, cache_id: str) -> str:
        """
        Build instruction to reference cached context.
        
        Args:
            cache_id: Context cache identifier
            
        Returns:
            Cache reference instruction
        """
        return (
            f"Context Reference: Using cached reference set '{cache_id}', "
            f"maintain visual consistency with all uploaded materials and tools. "
            f"Do not alter colors, textures, or dimensions of cached items."
        )
    
    def compile_full_prompt(
        self,
        template: PromptTemplate,
        safety_labels: Optional[List[SafetyLabel]] = None,
        cache_id: Optional[str] = None
    ) -> str:
        """
        Compile all components into final prompt string.
        
        Args:
            template: Base prompt template
            safety_labels: Optional safety labels to embed
            cache_id: Optional context cache reference
            
        Returns:
            Complete prompt string
        """
        prompt_parts = [template.compile()]
        
        # Add cache reference if provided
        if cache_id:
            prompt_parts.append(self.build_context_cache_reference(cache_id))
        
        # Add safety label instructions
        if safety_labels:
            for label in safety_labels:
                if label.ansi_compliant:
                    prompt_parts.append(
                        f"Safety Label: Render a {label.background_color} warning label "
                        f"with '{label.signal_word}: {label.hazard_description}' "
                        f"in {label.text_color} bold text at {label.position}."
                    )
        
        # Add negative prompts
        if template.negative_prompts:
            neg_prompt = ", ".join(template.negative_prompts)
            prompt_parts.append(f"Avoid: {neg_prompt}")
        
        return " ".join(prompt_parts)
