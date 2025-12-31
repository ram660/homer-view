"""
Chat Service Integration Helper - Methods for workflow invocation and category-aware prompts

These helper methods are added to ChatService to support the unified prompt architecture
integration and workflow routing.
"""


# Helper methods to add to ChatService class (insert before line 4703)

    async def _invoke_workflow_from_chat(
        self,
        workflow_type: str,
        message: str,
        images: Optional[List[bytes]],
        prompt_params: PromptParameters,
        session: ProjectSession
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Invoke a specialized workflow from chat and present results conversationally.
        
        Args:
            workflow_type: Workflow identifier (fix_repair, cost_estimator, etc.)
            message: User's message
            images: Optional uploaded images
            prompt_params: Detected prompt parameters
            session: Current session
            
        Yields:
            SSE events with workflow execution and results
        """
        try:
            # Get workflow metadata for display
            metadata = chat_workflow_router.get_workflow_metadata(workflow_type)
            
            yield {
                "type": "workflow_invoked",
                "workflow": workflow_type,
                "name": metadata["name"],
                "icon": metadata["icon"]
            }
            
            yield {
                "type": "thinking",
                "message": f"{metadata['icon']} Running {metadata['name']} analysis..."
            }
            
            # Route to appropriate workflow service
            if workflow_type == "fix_repair" or workflow_type == "fix_repair_validation":
                from services.fix_repair_service import fix_repair_service
                
                result = await fix_repair_service.generate_fix_report(
                    problem_description=message,
                    images=images,
                    prompt_parameters=prompt_params
                )
                
            elif workflow_type == "cost_estimator":
                from services.cost_estimator_service import cost_estimator_service
                
                result = await cost_estimator_service.estimate_project_cost(
                    project_description=message,
                    image_bytes_list=images,
                    prompt_parameters=prompt_params
                )
                
            elif workflow_type == "material_calculator":
                from services.material_calculator_service import material_calculator_service
                
                result = await material_calculator_service.calculate_materials(
                    project_description=message,
                    images=images,
                    prompt_parameters=prompt_params
                )
                
            elif workflow_type == "product_comparison":
                from services.product_comparison_service import product_comparison_service
                
                result = await product_comparison_service.compare_products(
                    comparison_request=message,
                    images=images,
                    prompt_parameters=prompt_params
                )
                
            elif workflow_type == "design_studio":
                from services.design_studio_service import design_studio_service
                
                result = await design_studio_service.generate_design_concepts(
                    design_brief=message,
                    reference_images=images,
                    prompt_parameters=prompt_params
                )
                
            elif workflow_type == "installation_assessment":
                from services.installation_assessment_service import installation_assessment_service
                
                result = await installation_assessment_service.assess_installation(
                    description=message,
                    images=images,
                    prompt_parameters=prompt_params
                )
            else:
                logger.warning(f"Unknown workflow type: {workflow_type}")
                yield {
                    "type": "error",
                    "error": f"Unknown workflow: {workflow_type}"
                }
                return
            
            # Yield structured workflow data
            yield {
                "type": "workflow_result",
                "workflow": workflow_type,
                "data": result
            }
            
            # Generate conversational summary of results
            summary = self._summarize_workflow_results(workflow_type, result, metadata)
            
            yield {
                "type": "content",
                "content": summary
            }
            
            # Save result summary to session
            session.add_message("assistant", summary)
            
            # Offer related actions
            suggestions = chat_workflow_router.generate_workflow_suggestions(prompt_params)
            if suggestions:
                yield {
                    "type": "workflow_suggestions",
                    "suggestions": suggestions
                }
                
        except Exception as e:
            logger.error(f"❌ Workflow invocation failed: {str(e)}", exc_info=True)
            yield {
                "type": "error",
                "error": f"Workflow execution failed: {str(e)}"
            }
    
    def _summarize_workflow_results(
        self,
        workflow_type: str,
        result: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> str:
        """
        Generate a conversational summary of workflow results.
        
        Args:
            workflow_type: Workflow identifier
            result: Workflow execution result
            metadata: Workflow metadata
            
        Returns:
            Conversational summary text
        """
        icon = metadata.get("icon", "✅")
        name = metadata.get("name", workflow_type)
        
        summary = f"{icon} **{name.upper()} COMPLETE**\n\n"
        
        # Workflow-specific summarization
        if workflow_type == "fix_repair":
            summary += self._summarize_fix_repair(result)
        elif workflow_type == "cost_estimator":
            summary += self._summarize_cost_estimate(result)
        elif workflow_type == "material_calculator":
            summary += self._summarize_materials(result)
        elif workflow_type == "product_comparison":
            summary += self._summarize_comparison(result)
        elif workflow_type == "design_studio":
            summary += self._summarize_design(result)
        else:
            # Generic summary
            summary += "Analysis complete. See detailed results above."
        
        return summary
    
    def _summarize_fix_repair(self, result: Dict[str, Any]) -> str:
        """Summarize Fix & Repair workflow results."""
        parts = []
        
        if result.get("diagnosis"):
            parts.append(f"**Diagnosis:** {result['diagnosis'][:200]}")
        
        if result.get("difficulty_score"):
            parts.append(f"**Difficulty:** {result['difficulty_score']}/10")
        
        if result.get("estimated_cost"):
            parts.append(f"**Estimated Cost:** {result['estimated_cost']}")
        
        if result.get("immediate_actions"):
            actions = result["immediate_actions"]
            if isinstance(actions, list):
                parts.append(f"**Next Steps:** {', '.join(actions[:3])}")
        
        return "\n\n".join(parts) if parts else "Repair analysis complete."
    
    def _summarize_cost_estimate(self, result: Dict[str, Any]) -> str:
        """Summarize Cost Estimator workflow results."""
        parts = []
        
        if result.get("total_cost_range"):
            parts.append(f"**Total Cost:** {result['total_cost_range']}")
        
        if result.get("breakdown"):
            parts.append("**Breakdown:**")
            breakdown = result["breakdown"]
            for category, amount in list(breakdown.items())[:4]:
                parts.append(f"- {category}: {amount}")
        
        return "\n".join(parts) if parts else "Cost estimate complete."
    
    def _summarize_materials(self, result: Dict[str, Any]) -> str:
        """Summarize Material Calculator workflow results."""
        parts = []
        
        if result.get("total_items"):
            parts.append(f"**Materials Needed:** {result['total_items']} items")
        
        if result.get("estimated_total_cost"):
            parts.append(f"**Total Cost:** {result['estimated_total_cost']}")
        
        return "\n".join(parts) if parts else "Material calculation complete."
    
    def _summarize_comparison(self, result: Dict[str, Any]) -> str:
        """Summarize Product Comparison workflow results."""
        parts = []
        
        if result.get("recommendation"):
            parts.append(f"**Recommendation:** {result['recommendation'][:200]}")
        
        if result.get("products_compared"):
            parts.append(f"**Products Analyzed:** {result['products_compared']}")
        
        return "\n\n".join(parts) if parts else "Product comparison complete."
    
    def _summarize_design(self, result: Dict[str, Any]) -> str:
        """Summarize Design Studio workflow results."""
        parts = []
        
        if result.get("concepts_generated"):
            parts.append(f"**Design Concepts:** {result['concepts_generated']} options")
        
        if result.get("style"):
            parts.append(f"**Style:** {result['style']}")
        
        return "\n".join(parts) if parts else "Design concepts generated."
    
    def _build_category_prompt(
        self,
        message: str,
        prompter: BasePrompter,
        prompt_params: PromptParameters,
        session: ProjectSession
    ) -> str:
        """
        Build a category-specific conversational prompt using the unified prompter.
        
        Args:
            message: User's current message
            prompter: Category-specific prompter instance
            prompt_params: Detected parameters
            session: Current session
            
        Returns:
            Category-aware prompt string
        """
        # Build conversation context
        context = self._build_context(session)
        
        # Get category-specific system prompt
        base_prompt = prompter.system_prompt
        
        # Enhance with budget awareness
        budget_guidance = f"""
BUDGET CONTEXT: User's budget tier is {prompt_params.budget_tier}.
- Budget tier: Focus on cost-effective solutions, value brands, DIY options
- Moderate tier: Balance quality and cost, mid-range products
- Premium tier: Recommend high-quality, durable, professional-grade options
"""
        
        # Enhance with skill awareness
        skill_guidance = f"""
SKILL CONTEXT: User's skill level is {prompt_params.skill_level}.
- Beginner: Provide detailed step-by-step guidance, warn about complexities, suggest when to hire pros
- Intermediate: Assume basic tool knowledge, provide tips and best practices
- Advanced: Focus on advanced techniques, efficiency, professional methods
"""
        
        # Build full category-aware prompt
        full_prompt = f"""{base_prompt}

{budget_guidance}

{skill_guidance}

CONVERSATION HISTORY:
{context}

CURRENT USER MESSAGE: {message}

Respond naturally with category-specific expertise ({prompt_params.detected_category}), 
considering the user's budget tier and skill level. Use conversation history to understand 
references like "it", "that", "this". Be conversational but informative.

At the end, if relevant, suggest workflows that could provide deeper analysis:
- "Would you like a detailed cost breakdown?"
- "Want me to calculate exact materials needed?"
- "Need a comprehensive repair guide?"
etc. (only if truly relevant to the question)"""
        
        return full_prompt
    
    def _build_general_prompt(
        self,
        message: str,
        session: ProjectSession
    ) -> str:
        """
        Build a general conversational prompt for non-category-specific queries.
        
        Args:
            message: User's current message
            session: Current session
            
        Returns:
            General conversational prompt
        """
        from prompt_configs.unified_system_prompt import get_system_prompt_with_context
        
        context = self._build_context(session)
        
        system_prompt = get_system_prompt_with_context(
            conversation_history=context,
            location=settings.default_location
        )
        
        return f"""{system_prompt}

CURRENT USER MESSAGE: {message}

Respond naturally and helpfully, using conversation history to understand context and references."""
