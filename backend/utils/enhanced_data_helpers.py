"""
Helper methods for leveraging enhanced analysis data throughout the pipeline
"""

def generate_damage_specific_youtube_queries(enhanced_analysis, transformation_prompt, project_type):
    """
    Generate YouTube search queries based on identified damages.
    
    Returns list of specific queries like:
    - "how to repair drywall hole in bedroom"
    - "fix water damage on drywall"
    - "repair peeling paint on walls"
    """
    queries = []
    
    if not enhanced_analysis or not enhanced_analysis.damage:
        # Fallback to generic
        return [f"{transformation_prompt} {project_type}"]
    
    # Get top 3 damages by severity
    damages_sorted = sorted(
        enhanced_analysis.damage.damages,
        key=lambda d: d.severity,
        reverse=True
    )[:3]
    
    for damage in damages_sorted:
        # Build specific query
        damage_type_readable = damage.type.value.replace("_", " ")
        
        # Add context
        if damage.urgency.value == "immediate":
            urgency_word = "emergency"
        elif damage.urgency.value == "within_week":
            urgency_word = "quick"
        else:
            urgency_word = ""
        
        # Build query
        query = f"{urgency_word} how to repair {damage_type_readable}".strip()
        
        # Add location context if specific
        if damage.location.wall and project_type not in ["kitchen", "bathroom"]:
            query += f" in {project_type}"
        
        queries.append(query)
    
    # Add a general query for comprehensive coverage
    queries.append(f"{project_type} renovation guide")
    
    return queries


def validate_material_costs_against_preestimate(llm_materials, enhanced_analysis, logger):
    """
    Validate LLM-generated material costs against enhanced analysis pre-estimates.
    
    Returns:
        (validated_materials, warnings)
    """
    warnings = []
    
    if not enhanced_analysis or not enhanced_analysis.cost:
        return llm_materials, warnings
    
    pre_estimate = enhanced_analysis.cost.materials_estimate_cad
    
    # Calculate LLM total
    llm_total = sum(
        float(m.get('estimated_cost', 0))
        for m in llm_materials
    )
    
    # Check if within reasonable range (allow 50% deviation)
    deviation_pct = ((llm_total - pre_estimate.typical) / pre_estimate.typical) * 100 if pre_estimate.typical > 0 else 0
    
    if llm_total > pre_estimate.max * 1.5:
        warnings.append({
            "type": "cost_overestimate",
            "severity": "high",
            "message": f"LLM material cost ${llm_total:.0f} significantly exceeds pre-estimate ${pre_estimate.max:.0f}",
            "deviation_pct": deviation_pct,
            "recommendation": "Review material quantities - may be overestimating waste or duplicating items"
        })
        logger.warning(f"⚠️ Material cost mismatch: LLM=${llm_total:.0f}, Pre-estimate=${pre_estimate.typical:.0f} (±{deviation_pct:.0f}%)")
    
    elif llm_total < pre_estimate.min * 0.5:
        warnings.append({
            "type": "cost_underestimate",
            "severity": "medium",
            "message": f"LLM material cost ${llm_total:.0f} below pre-estimate ${pre_estimate.min:.0f}",
            "deviation_pct": abs(deviation_pct),
            "recommendation": "May be missing materials or underestimating quantities"
        })
        logger.warning(f"⚠️ Material cost suspiciously low: LLM=${llm_total:.0f}, Expected=${pre_estimate.typical:.0f}")
    
    else:
        logger.info(f"✅ Material costs validated: LLM=${llm_total:.0f} within expected range ${pre_estimate.min:.0f}-${pre_estimate.max:.0f}")
    
    return llm_materials, warnings


def inject_safety_hazards_into_steps(guide_data, enhanced_analysis):
    """
    Inject safety hazards from enhanced analysis into relevant guide steps.
    
    Modifies guide_data in-place to add safety warnings to specific steps.
    """
    if not enhanced_analysis or not enhanced_analysis.safety:
        return
    
    if not enhanced_analysis.safety.critical_hazards and not enhanced_analysis.safety.warnings:
        return
    
    steps = guide_data.get('steps', [])
    
    # Map hazards to steps based on keywords
    for step in steps:
        step_title = step.get('title', '').lower()
        step_instructions = ' '.join(step.get('instructions', [])).lower()
        step_text = f"{step_title} {step_instructions}"
        
        step_safety_hazards = []
        
        # Check critical hazards
        for hazard in enhanced_analysis.safety.critical_hazards:
            hazard_keywords = hazard.type.lower().split("_")
            
            # If step mentions hazard keywords
            if any(keyword in step_text for keyword in hazard_keywords):
                step_safety_hazards.append({
                    "id": hazard.hazard_id,
                    "type": hazard.type,
                    "severity": hazard.severity.value,
                    "description": hazard.description,
                    "immediate_action": hazard.immediate_action,
                    "requires_professional": hazard.requires_professional,
                    "risk_level": hazard.estimated_risk_level
                })
        
        # Check warnings
        for warning in enhanced_analysis.safety.warnings:
            warning_keywords = warning.type.lower().split("_")
            
            if any(keyword in step_text for keyword in warning_keywords):
                step_safety_hazards.append({
                    "id": f"WARN_{warning.type}",
                    "type": warning.type,
                    "severity": warning.severity.value,
                    "description": ' '.join(warning.indicators) if warning.indicators else warning.recommendation,
                    "immediate_action": warning.recommendation,
                    "requires_professional": False,
                    "risk_level": warning.estimated_risk_level
                })
        
        # Add ALL hazards as general warnings if no specific match
        if not step_safety_hazards and step.get('step_number') == 1:
            # Add all critical hazards to first step as general awareness
            for hazard in enhanced_analysis.safety.critical_hazards:
                step_safety_hazards.append({
                    "id": hazard.hazard_id,
                    "type": hazard.type,
                    "severity": hazard.severity.value,
                    "description": f"⚠️ PROJECT-WIDE: {hazard.description}",
                    "immediate_action": hazard.immediate_action,
                    "requires_professional": hazard.requires_professional,
                    "risk_level": hazard.estimated_risk_level
                })
        
        # Inject into step
        if step_safety_hazards:
            step['safety_hazards'] = step_safety_hazards
            # Flag if any require professional
            if any(h.get('requires_professional') for h in step_safety_hazards):
                step['professional_recommended'] = True


def prefill_cost_calculator_from_analysis(enhanced_analysis):
    """
    Generate pre-filled cost calculator defaults from enhanced analysis.
    
    Returns dict of calculator default values.
    """
    if not enhanced_analysis:
        return {}
    
    defaults = {}
    
    if enhanced_analysis.damage:
        defaults['damaged_area_sqm'] = enhanced_analysis.damage.total_damaged_area_sqm
        defaults['overall_severity'] = enhanced_analysis.damage.overall_severity_score
    
    if enhanced_analysis.cost:
        defaults['materials_min'] = enhanced_analysis.cost.materials_estimate_cad.min
        defaults['materials_typical'] = enhanced_analysis.cost.materials_estimate_cad.typical
        defaults['materials_max'] = enhanced_analysis.cost.materials_estimate_cad.max
        tools_cost = enhanced_analysis.cost.tools_estimate_cad.get('assume_basic_tools', 0)
        defaults['tools_cost'] = float(tools_cost) if isinstance(tools_cost, (int, float)) else 0
        prof_total = enhanced_analysis.cost.professional_estimate_cad.get('total', 0)
        defaults['professional_total'] = float(prof_total) if isinstance(prof_total, (int, float)) else 0
        defaults['savings_potential'] = enhanced_analysis.cost.savings_potential_cad
    
    if enhanced_analysis.skill:
        defaults['skill_level_required'] = enhanced_analysis.skill.required_skill_level
        defaults['time_hours'] = enhanced_analysis.skill.time_commitment.total_hours
        defaults['spread_over_days'] = enhanced_analysis.skill.time_commitment.spread_over_days
        defaults['diy_suitable'] = enhanced_analysis.skill.suitable_for_diy
    
    return defaults
