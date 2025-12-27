    async def validate_condition_enhanced(
        self,
        condition_description: str,
        image_bytes_list: Optional[List[bytes]] = None,
        severity_context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Enhanced "Is This Normal?" validation with Tier 1 + 2 quality.
        
        Tier 1: Uses PromptLibrary validation_check() template
        Tier 2: Validates response structure and retries if needed
        
        Args:
            condition_description: Description of the condition to validate
            image_bytes_list: Optional images of the condition
            severity_context: Additional context about severity
            
        Returns:
            Validation assessment with status, severity, timeline, next steps
        """
        logger.info(f"🔍 Validating condition (ENHANCED): {condition_description[:100]}...")
        
        # TIER 1: Use enhanced prompt from PromptLibrary
        enhanced_prompt = prompt_library.validation_check(
            condition_description=condition_description,
            severity_context=severity_context
        )
        
        # Make LLM call with validation
        result = await self._llm_call(
            prompt=enhanced_prompt,
            temperature=0.3,
            fallback=None,  # We'll handle validation ourselves
            step_name="Condition Validation (Enhanced)"
        )
        
        # TIER 2: Validate response quality
        if not self._validate_condition_assessment_quality(result):
            logger.warning("⚠️ Initial validation response quality low, retrying...")
            
            # Retry with more specific guidance
            retry_prompt = enhanced_prompt + "\n\nIMPORTANT: Previous attempt failed validation. Ensure response includes: status (normal/monitor/action_needed/urgent), severity (1-10), timeline, and next_steps list."
            
            result = await self._llm_call(
                prompt=retry_prompt,
                temperature=0.3,
                step_name="Condition Validation (Retry)"
            )
            
            # If still bad, return safe default
            if not self._validate_condition_assessment_quality(result):
                logger.error("❌ Validation failed twice, returning safe default")
                return {
                    "status": "monitor",
                    "severity": 5,
                    "is_safety_concern": False,
                    "timeline": "this_month",
                    "explanation": "Unable to fully assess. Recommend getting professional inspection to be safe.",
                    "next_steps": [
                        "Document the condition with photos",
                        "Consult with a professional for proper assessment",
                        "Monitor for any changes or worsening"
                    ],
                    "professional_recommended": True,
                    "watch_for_signs": ["Any worsening", "Spread or growth", "New symptoms"],
                    "validation_quality": "low"
                }
        
        logger.info("✅ Condition validation quality approved")
        result["validation_quality"] = "high"
        return result
    
    def _validate_condition_assessment_quality(self, result: Dict[str, Any]) -> bool:
        """
        Validate condition assessment response quality (TIER 2).
        
        Checks:
        1. Has valid status
        2. Has severity in range 1-10
        3. Has timeline
        4. Has next_steps list
        5. Has is_safety_concern boolean
        
        Returns:
            True if quality is acceptable, False otherwise
        """
        if not isinstance(result, dict):
            logger.warning("⚠️ Result is not a dictionary")
            return False
        
        # Check for required status field
        valid_statuses = {"normal", "monitor", "action_needed", "urgent"}
        status = result.get("status", "").lower()
        if status not in valid_statuses:
            logger.warning(f"⚠️ Invalid status: {status}")
            return False
        
        # Check severity is in valid range
        severity = result.get("severity")
        if not isinstance(severity, (int, float)) or not (1 <= severity <= 10):
            logger.warning(f"⚠️ Invalid severity: {severity}")
            return False
        
        # Check timeline exists
        valid_timelines = {"immediate", "this_week", "this_month", "this_year", "cosmetic_only"}
        timeline = result.get("timeline", "").lower()
        if timeline not in valid_timelines:
            logger.warning(f"⚠️ Invalid timeline: {timeline}")
            return False
        
        # Check next_steps is a list
        next_steps = result.get("next_steps", [])
        if not isinstance(next_steps, list) or len(next_steps) == 0:
            logger.warning("⚠️ No next steps provided")
            return False
        
        # Check safety concern is boolean
        is_safety = result.get("is_safety_concern")
        if not isinstance(is_safety, bool):
            logger.warning(f"⚠️ Safety concern not boolean: {is_safety}")
            # Don't fail on this, just fix it
            result["is_safety_concern"] = severity >= 7
        
        logger.info(f"✓ Validation passed: status={status}, severity={severity}, timeline={timeline}")
        return True
