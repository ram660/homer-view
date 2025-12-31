"""
Workflow Router Service

Intelligent routing service for multi-workflow orchestration.
Analyzes compound questions, detects intents, and routes to appropriate workflows.

MODERNIZATION: Integrated with unified prompt architecture
- Uses PromptSelector for category/skill/budget/urgency detection
- Passes PromptParameters to workflows for context-aware generation
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from adk_config import get_gemini_client
from config import settings

# Import unified prompt architecture
from services.prompt_engine import select_prompter
from models.prompt_parameters import PromptParameters

logger = logging.getLogger(__name__)


class WorkflowRouterService:
    """
   Routes compound questions to multiple workflows.
    
    Implements Google ADK SequentialAgent pattern for multi-workflow orchestration.
    """
    
    def __init__(self):
        """Initialize the workflow router service."""
        self.client = get_gemini_client()
        self.model_name = settings.gemini_model
        
        # Intent to workflow mapping
        self.intent_workflow_map = {
            "cost_concern": "cost_estimator",
            "diy_assessment": "installation_assessment",
            "comparison": "design_ideas_compare",
            "how_to": "fix_repair_diagnose",
            "validation": "fix_repair_validate",
            "material_quantity": "material_calculator",
            "product_search": "space_filler",
            "design_ideas": "design_ideas_generate",
            "buyer_report": "buyer_report"
        }
        
        logger.info("✅ Workflow Router Service initialized")
    
    async def analyze_question(
        self,
        question: str,
        images: Optional[List[bytes]] = None
    ) -> Dict[str, Any]:
        """
        Detect intents and plan workflow execution.
        
        MODERNIZED: Now extracts rich PromptParameters using PromptSelector
        
        Args:
            question: User's compound question
            images: Optional images for context
            
        Returns:
            {
                "intents": ["cost_concern", "diy_assessment"],
                "suggested_workflows": ["cost_estimator", "installation_assessment"],
                "execution_plan": {
                    "sequence": ["cost_estimator", "installation_assessment"],
                    "parallel": [],
                    "total_estimated_time": "30-45 seconds"
                },
                "confidence": 0.92,
                "question_breakdown": {
                    "cost_estimator": "How much will bathroom remodel cost?",
                    "installation_assessment": "Can I do bathroom remodel myself?"
                },
                "prompt_parameters": PromptParameters(...),  # NEW: Rich context
                "detected_category": "plumbing",  # NEW: Auto-detected
                "selected_prompter": "PlumbingPrompter"  # NEW: Category-specific
            }
        """
        try:
            logger.info(f"🧭 Analyzing compound question: {question[:100]}")
            
            # STEP 1: Extract rich parameters using PromptSelector (NEW!)
            logger.info("🎯 Extracting context with PromptSelector...")
            context = {"images": images} if images else None
            
            try:
                prompter, params = select_prompter(question, context=context)
                prompter_name = prompter.__class__.__name__
                
                logger.info(f"✅ PromptSelector Results:")
                logger.info(f"   📌 Category: {params.detected_category}")
                logger.info(f"   🎓 Skill: {params.skill_level}")
                logger.info(f"   💰 Budget: {params.budget_tier}")
                logger.info(f"   ⚡ Urgency: {params.urgency_level}")
                logger.info(f"   ✓ Validation Mode: {params.validation_mode}")
                logger.info(f"   🔧 Prompter: {prompter_name}")
            except Exception as e:
                logger.warning(f"⚠️ PromptSelector failed, using defaults: {e}")
                params = PromptParameters()
                prompter_name = "DefaultPrompter"
            
            # STEP 2: Intent detection prompt (existing logic)
            prompt = f"""Analyze this home improvement question and detect all intents.

QUESTION: {question}

Available intent types:
- cost_concern: User asks about cost, budget, pricing, expenses
- diy_assessment: User asks if they can do it themselves, skill level needed
- comparison: User wants to compare options (materials, tools, products, methods)
- how_to: User wants step-by-step repair/fix instructions
- validation: User asks "is this normal?", "should I worry?", safety concerns
- material_quantity: User needs to calculate material amounts needed
- product_search: User wants product recommendations for a space
- design_ideas: User wants design concepts/inspiration
- buyer_report: User is considering buying a property

Provide analysis in JSON format:
{{
  "intents": ["intent1", "intent2"],
  "confidence": 0.0-1.0,
  "question_breakdown": {{
    "intent1": "specific sub-question for this intent",
    "intent2": "specific sub-question for this intent"
  }},
  "execution_order": "sequential|parallel",
  "reasoning": "why these intents and this order"
}}

Be specific. Most questions have 1-3 intents. Return them in priority order."""

            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self.model_name,
                contents=prompt,
                config={'temperature': 0.2, 'max_output_tokens': 4096}
            )
            
            # Parse response
            import json
            import re
            
            # Extract JSON from response
            text = response.text
            json_match = re.search(r'\{[\s\S]*\}', text)
            if json_match:
                analysis = json.loads(json_match.group())
            else:
                raise ValueError("Could not extract JSON from response")
            
            # Map intents to workflows
            intents = analysis.get("intents", [])
            suggested_workflows = []
            for intent in intents:
                workflow = self.intent_workflow_map.get(intent)
                if workflow:
                    suggested_workflows.append(workflow)
            
            # Create execution plan
            execution_order = analysis.get("execution_order", "sequential")
            
            if execution_order == "parallel":
                execution_plan = {
                    "sequence": [],
                    "parallel": suggested_workflows,
                    "total_estimated_time": "15-30 seconds"
                }
            else:
                execution_plan = {
                    "sequence": suggested_workflows,
                    "parallel": [],
                    "total_estimated_time": f"{len(suggested_workflows) * 15}-{len(suggested_workflows) * 25} seconds"
                }
            
            result = {
                "intents": intents,
                "suggested_workflows": suggested_workflows,
                "execution_plan": execution_plan,
                "confidence": analysis.get("confidence", 0.8),
                "question_breakdown": analysis.get("question_breakdown", {}),
                "reasoning": analysis.get("reasoning", ""),
                
                # NEW: Rich parameter context for workflows
                "prompt_parameters": params,
                "detected_category": params.detected_category,
                "selected_prompter": prompter_name,
                
                # NEW: User context for workflow adaptation
                "user_skill_level": params.skill_level,
                "budget_tier": params.budget_tier,
                "urgency_level": params.urgency_level,
                "validation_mode": params.validation_mode,
                "emphasize_safety": params.emphasize_safety
            }
            
            logger.info(f"✅ Detected {len(intents)} intents: {intents}")
            logger.info(f"📊 Context: {params.detected_category} | {params.skill_level} | {params.budget_tier}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Question analysis failed: {str(e)}", exc_info=True)
            return {
                "intents": [],
                "suggested_workflows": [],
                "execution_plan": {"sequence": [], "parallel": [], "total_estimated_time": "0 seconds"},
                "confidence": 0.0,
                "question_breakdown": {},
                "error": str(e),
                
                # Provide default parameters even on error
                "prompt_parameters": PromptParameters(),
                "detected_category": "general",
                "selected_prompter": "DefaultPrompter"
            }
    
    async def execute_workflows(
        self,
        workflow_plan: Dict[str, Any],
        shared_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute planned workflows and combine results.
        
        Args:
            workflow_plan: Execution plan from analyze_question
            shared_context: Shared context (question, images, user input)
            
        Returns:
            Combined results from all workflows
        """
        try:
            logger.info("🚀 Executing multi-workflow plan")
            
            results = {}
            errors = {}
            
            # Execute sequential workflows
            for workflow_name in workflow_plan.get("sequence", []):
                try:
                    logger.info(f"⏯ Executing {workflow_name}...")
                    
                    # Route to appropriate service
                    # This will be implemented with actual service calls
                    result = await self._execute_workflow(workflow_name, shared_context)
                    results[workflow_name] = result
                    
                except Exception as e:
                    logger.error(f"❌ {workflow_name} failed: {e}")
                    errors[workflow_name] = str(e)
            
            # Execute parallel workflows (if supported)
            parallel_workflows = workflow_plan.get("parallel", [])
            if parallel_workflows:
                tasks = [
                    self._execute_workflow(workflow_name, shared_context)
                    for workflow_name in parallel_workflows
                ]
                parallel_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for workflow_name, result in zip(parallel_workflows, parallel_results):
                    if isinstance(result, Exception):
                        errors[workflow_name] = str(result)
                    else:
                        results[workflow_name] = result
            
            logger.info(f"✅ Multi-workflow execution complete: {len(results)} succeeded, {len(errors)} failed")
            
            return {
                "success": True,
                "results": results,
                "errors": errors if errors else None,
                "workflows_executed": list(results.keys())
            }
            
        except Exception as e:
            logger.error(f"❌ Multi-workflow execution failed: {str(e)}", exc_info=True)
            return {
                "success": False,
                "results": {},
                "errors": {"general": str(e)},
                "workflows_executed": []
            }
    
    async def _execute_workflow(
        self,
        workflow_name: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a single workflow.
        
        This is a placeholder that will route to actual service methods.
        """
        # Import services as needed
        # This will be implemented to call actual workflow services
        
        logger.info(f"Executing workflow: {workflow_name}")
        
        # Placeholder response
        return {
            "workflow": workflow_name,
            "status": "completed",
            "data": {
                "message": f"Placeholder result from {workflow_name}"
            }
        }


# Singleton instance
workflow_router_service = WorkflowRouterService()
