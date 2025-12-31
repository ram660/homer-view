"""
Chat Workflow Router - Decision logic for routing chat messages to workflows

This module implements the decision logic for determining when a chat message
should be handled conversationally vs. when it should invoke a specialized workflow.

Part of the unified prompt architecture integration for chat studio.
"""

import logging
from typing import Dict, Any, Optional, List, Tuple
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)


class ChatWorkflowRouter:
    """Routes chat messages to appropriate workflows or conversational responses."""
    
    def __init__(self):
        """Initialize the chat workflow router."""
        logger.info("✅ Chat Workflow Router initialized")
    
    def should_invoke_workflow(
        self,
        message: str,
        prompt_params: PromptParameters,
        images: Optional[List[bytes]] = None
    ) -> bool:
        """
        Decide if a chat message needs a specialized workflow.
        
        Invoke workflow if:
        - User explicitly requests structured output (cost estimate, material list, etc.)
        - Images provided (needs image analysis workflow)
        - Complex multi-faceted problem (damage assessment, renovation planning)
        - Comparison needed (product comparison workflow)
        - High urgency (emergency triage needed)
        
        Args:
            message: User's message text
            prompt_params: Detected prompt parameters (category, budget, skill, etc.)
            images: Optional uploaded images
            
        Returns:
            True if workflow should be invoked, False for conversational response
        """
        message_lower = message.lower()
        
        # 1. Explicit workflow keyword triggers
        workflow_keywords = {
            "cost estimate": ["cost estimate", "how much will", "price for", "budget for"],
            "material_calculator": ["materials needed", "shopping list", "material list", "how much material"],
            "product_comparison": ["compare", "which is better", "difference between", "vs"],
            "design_studio": ["design ideas", "design my", "redesign", "makeover", "transform"],
            "fix_repair": ["broken", "fix", "repair", "not working", "damaged"],
        }
        
        for workflow, keywords in workflow_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                logger.info(f"🎯 Workflow trigger detected: '{workflow}' from keywords")
                return True
        
        # 2. Image-based triggers (images usually need structured analysis)
        if images and len(images) > 0:
            # Check if it's just a general question with image
            general_keywords = ["what is this", "identify", "tell me about"]
            if not any(keyword in message_lower for keyword in general_keywords):
                logger.info(f"🎯 Workflow trigger: {len(images)} image(s) provided")
                return True
        
        # 3. High urgency triggers Fix & Repair workflow
        if prompt_params.urgency_level in ["high", "immediate"]:
            logger.info(f"🎯 Workflow trigger: High urgency detected ({prompt_params.urgency_level})")
            return True
        
        # 4. Validation mode triggers Fix & Repair workflow
        if prompt_params.validation_mode:
            logger.info("🎯 Workflow trigger: Validation mode requested")
            return True
        
        # 5. Multi-part questions suggesting compound workflow needs
        if message.count("?") >= 2 and " and " in message_lower:
            logger.info("🎯 Workflow trigger: Multi-part question detected")
            return True
        
        # Otherwise, handle conversationally
        logger.info("💬 Decision: Handle conversationally (no workflow needed)")
        return False
    
    def determine_workflow(
        self,
        message: str,
        prompt_params: PromptParameters,
        images: Optional[List[bytes]] = None
    ) -> str:
        """
        Determine which workflow to invoke based on message and context.
        
        Args:
            message: User's message text
            prompt_params: Detected prompt parameters
            images: Optional uploaded images
            
        Returns:
            Workflow type identifier
        """
        message_lower = message.lower()
        
        # Priority-based workflow selection
        
        # 1. Urgency/Emergency → Fix & Repair
        if prompt_params.urgency_level in ["high", "immediate"]:
            return "fix_repair"
        
        # 2. Validation mode → Fix & Repair (validation path)
        if prompt_params.validation_mode:
            return "fix_repair_validation"
        
        # 3. Image damage assessment → Fix & Repair
        if images and any(keyword in message_lower for keyword in ["damage", "broken", "fix", "repair"]):
            return "fix_repair"
        
        # 4. Cost/budget keywords → Cost Estimator
        if any(keyword in message_lower for keyword in ["cost", "price", "budget", "estimate", "how much will"]):
            return "cost_estimator"
        
        # 5. Materials/shopping → Material Calculator
        if any(keyword in message_lower for keyword in ["material", "shopping list", "how much material", "quantity"]):
            return "material_calculator"
        
        # 6. Comparison → Product Comparison
        if any(keyword in message_lower for keyword in ["compare", "which is better", "difference between", "vs"]):
            return "product_comparison"
        
        # 7. Design/visual → Design Studio
        if any(keyword in message_lower for keyword in ["design", "redesign", "makeover", "transform", "visual"]):
            return "design_studio"
        
        # 8. Installation questions → Installation Assessment
        if any(keyword in message_lower for keyword in ["install", "installation", "how to install", "assembly"]):
            return "installation_assessment"
        
        # 9. General problems/fixes → Fix & Repair
        if any(keyword in message_lower for keyword in ["fix", "repair", "broken", "not working"]):
            return "fix_repair"
        
        # Default: Fix & Repair (most versatile)
        logger.info("🔀 Defaulting to fix_repair workflow")
        return "fix_repair"
    
    def get_workflow_metadata(self, workflow_type: str) -> Dict[str, Any]:
        """
        Get metadata about a workflow for display purposes.
        
        Args:
            workflow_type: Workflow identifier
            
        Returns:
            Workflow metadata (name, icon, description)
        """
        metadata = {
            "fix_repair": {
                "name": "Fix & Repair",
                "icon": "🔧",
                "description": "Comprehensive damage assessment and repair guidance"
            },
            "fix_repair_validation": {
                "name": "Contractor Verification",
                "icon": "✅",
                "description": "Validate contractor work quality and completeness"
            },
            "cost_estimator": {
                "name": "Cost Estimator",
                "icon": "💰",
                "description": "Detailed cost breakdown and budget planning"
            },
            "material_calculator": {
                "name": "Material Calculator",
                "icon": "🛠️",
                "description": "Calculate exact materials and quantities needed"
            },
            "product_comparison": {
                "name": "Product Comparison",
                "icon": "⚖️",
                "description": "Compare products with AR visualizations"
            },
            "design_studio": {
                "name": "Design Studio",
                "icon": "🎨",
                "description": "Generate design ideas and visualizations"
            },
            "installation_assessment": {
                "name": "Installation Assessment",
                "icon": "📐",
                "description": "Assess installation complexity and requirements"
            }
        }
        
        return metadata.get(workflow_type, {
            "name": workflow_type.replace("_", " ").title(),
            "icon": "⚙️",
            "description": "Specialized workflow analysis"
        })
    
    def generate_workflow_suggestions(
        self,
        prompt_params: PromptParameters
    ) -> List[Dict[str, Any]]:
        """
        Generate workflow suggestions based on detected context.
        
        Args:
            prompt_params: Detected prompt parameters
            
        Returns:
            List of suggested workflows with trigger messages
        """
        suggestions = []
        category = prompt_params.detected_category
        
        # Category-specific suggestions
        if category in ["plumbing", "hvac", "electrical"]:
            suggestions.extend([
                {
                    "label": "🔧 Get Detailed Fix Guide",
                    "workflow": "fix_repair",
                    "trigger_message": f"Give me a detailed {category} repair guide"
                },
                {
                    "label": "💰 Get Cost Estimate",
                    "workflow": "cost_estimator",
                    "trigger_message": f"How much will this {category} repair cost?"
                },
                {
                    "label": "🛍️ Find Parts & Materials",
                    "workflow": "product_comparison",
                    "trigger_message": f"Find me the best {category} parts for this"
                }
            ])
        
        elif category in ["renovation", "landscaping"]:
            suggestions.extend([
                {
                    "label": "🎨 Generate Design Ideas",
                    "workflow": "design_studio",
                    "trigger_message": f"Show me {category} design ideas"
                },
                {
                    "label": "💰 Get Cost Breakdown",
                    "workflow": "cost_estimator",
                    "trigger_message": f"How much will this {category} project cost?"
                },
                {
                    "label": "🛠️ Calculate Materials",
                    "workflow": "material_calculator",
                    "trigger_message": f"What materials do I need for this {category} project?"
                }
            ])
        
        # Always add general suggestions if none specific
        if not suggestions:
            suggestions.extend([
                {
                    "label": "💰 Get Cost Estimate",
                    "workflow": "cost_estimator",
                    "trigger_message": "How much will this cost?"
                },
                {
                    "label": "🛠️ Calculate Materials",
                    "workflow": "material_calculator",
                    "trigger_message": "What materials do I need?"
                }
            ])
        
        return suggestions[:3]  # Limit to 3 suggestions


# Global router instance
chat_workflow_router = ChatWorkflowRouter()
