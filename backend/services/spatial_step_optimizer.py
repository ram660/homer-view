"""
Spatial Step Optimizer
======================

Reorders DIY tutorial steps based on actual room geometry, hazards, and spatial constraints.

Key Features:
- Hazard-first sequencing: Critical repairs before cosmetic work
- Zone-based optimization: Large rooms divided into logical work zones
- Dependency tracking: Paint after drywall, install before finishing
- Spatial efficiency: Minimize movement, group nearby tasks
- Prep step injection: Add missing critical steps (damage repair, surface prep)

Author: HomeView AI - Unified Intelligence System
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from enum import Enum
import json


class StepPriority(Enum):
    """Step priority levels"""
    CRITICAL = 1      # Hazard mitigation, structural repairs
    FOUNDATION = 2    # Prep work, demolition, surface repair
    PRIMARY = 3       # Main installation work
    FINISHING = 4     # Paint, trim, final touches
    CLEANUP = 5       # Final cleanup, inspection


class WorkZone(Enum):
    """Work zones for large rooms"""
    FLOOR = "floor"
    WALLS = "walls"
    CEILING = "ceiling"
    CABINETS = "cabinets"
    FIXTURES = "fixtures"
    APPLIANCES = "appliances"


@dataclass
class OptimizedStep:
    """A tutorial step optimized for this specific room"""
    step_number: int
    original_step_number: int
    title: str
    description: str
    priority: StepPriority
    zone: Optional[WorkZone]
    estimated_time_hours: float
    requires_professional: bool
    dependencies: List[int]  # Step numbers that must come before
    spatial_notes: List[str]  # Room-specific adjustments
    
    def to_dict(self) -> dict:
        return {
            "step_number": self.step_number,
            "original_step_number": self.original_step_number,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.name,
            "zone": self.zone.value if self.zone else None,
            "estimated_time_hours": self.estimated_time_hours,
            "requires_professional": self.requires_professional,
            "dependencies": self.dependencies,
            "spatial_notes": self.spatial_notes
        }


@dataclass
class OptimizedTimeline:
    """Complete optimized project timeline"""
    steps: List[OptimizedStep]
    total_time_hours: float
    critical_path_steps: List[int]  # Steps that determine total time
    professional_help_needed: bool
    spatial_adjustments_summary: str
    
    def to_dict(self) -> dict:
        return {
            "steps": [step.to_dict() for step in self.steps],
            "total_time_hours": self.total_time_hours,
            "critical_path_steps": self.critical_path_steps,
            "professional_help_needed": self.professional_help_needed,
            "spatial_adjustments_summary": self.spatial_adjustments_summary
        }


class SpatialStepOptimizer:
    """
    Optimizes DIY tutorial steps based on room geometry and conditions.
    
    Example:
        optimizer = SpatialStepOptimizer()
        timeline = optimizer.optimize_steps(
            tutorial_steps=[...],
            room_analysis={...},
            spatial_data={...}
        )
    """
    
    def __init__(self):
        # Step dependency rules (step type -> required prerequisite types)
        self.dependencies = {
            "paint": ["drywall_repair", "surface_prep", "primer"],
            "install_flooring": ["subfloor_repair", "floor_leveling", "demolition"],
            "install_cabinets": ["wall_repair", "plumbing_rough_in", "electrical_rough_in"],
            "install_countertop": ["install_cabinets", "plumbing_hookup"],
            "install_backsplash": ["install_countertop"],
            "install_trim": ["paint", "flooring"],
            "install_fixtures": ["electrical_final", "plumbing_final"],
        }
        
        # Step types that require professional help
        self.professional_required = {
            "electrical_panel", "gas_line", "structural_beam", 
            "load_bearing_wall", "hvac_duct", "asbestos_abatement"
        }
    
    def optimize_steps(
        self,
        tutorial_steps: List[Dict],
        room_analysis: Dict,
        spatial_data: Dict
    ) -> OptimizedTimeline:
        """
        Optimize tutorial steps for this specific room.
        
        Args:
            tutorial_steps: Steps from YouTube video analysis
            room_analysis: Comprehensive room analysis (500+ fields)
            spatial_data: Room dimensions, geometry
        
        Returns:
            OptimizedTimeline with reordered, enhanced steps
        """
        # Step 1: Inject critical prep steps based on hazards
        enhanced_steps = self._inject_hazard_fixes(tutorial_steps, room_analysis)
        
        # Step 2: Inject damage repair steps
        enhanced_steps = self._inject_damage_repairs(enhanced_steps, room_analysis)
        
        # Step 3: Assign priorities to all steps
        prioritized_steps = self._assign_priorities(enhanced_steps, room_analysis)
        
        # Step 4: Assign work zones based on spatial data
        zoned_steps = self._assign_zones(prioritized_steps, spatial_data)
        
        # Step 5: Optimize sequence (priority ΓåÆ zone ΓåÆ dependencies)
        optimized_steps = self._optimize_sequence(zoned_steps)
        
        # Step 6: Adjust time estimates for room size/condition
        final_steps = self._adjust_time_estimates(optimized_steps, spatial_data, room_analysis)
        
        # Step 7: Generate summary
        total_time = sum(step.estimated_time_hours for step in final_steps)
        professional_needed = any(step.requires_professional for step in final_steps)
        critical_path = self._find_critical_path(final_steps)
        
        adjustments_summary = self._generate_adjustments_summary(
            original_count=len(tutorial_steps),
            final_count=len(final_steps),
            room_analysis=room_analysis,
            spatial_data=spatial_data
        )
        
        return OptimizedTimeline(
            steps=final_steps,
            total_time_hours=total_time,
            critical_path_steps=critical_path,
            professional_help_needed=professional_needed,
            spatial_adjustments_summary=adjustments_summary
        )
    
    def _inject_hazard_fixes(
        self,
        steps: List[Dict],
        room_analysis: Dict
    ) -> List[Dict]:
        """Inject critical hazard mitigation steps at the beginning"""
        hazards = room_analysis.get("hazards", [])
        critical_hazards = [h for h in hazards if h.get("severity") in ["CRITICAL", "HIGH"]]
        
        injected_steps = []
        
        for hazard in critical_hazards:
            hazard_type = hazard.get("type", "unknown")
            
            if hazard_type == "asbestos":
                injected_steps.append({
                    "title": "Professional Asbestos Abatement",
                    "description": f"Hire certified contractor to remove asbestos from {hazard.get('location')}. REQUIRED by law before any work begins.",
                    "time_minutes": 480,  # 8 hours
                    "step_type": "asbestos_abatement",
                    "is_injected": True,
                    "requires_professional": True
                })
            
            elif hazard_type == "electrical":
                injected_steps.append({
                    "title": "Fix Electrical Hazard",
                    "description": f"Address {hazard.get('description')} at {hazard.get('location')}. Turn off power at breaker.",
                    "time_minutes": 60,
                    "step_type": "electrical_repair",
                    "is_injected": True,
                    "requires_professional": hazard.get("severity") == "CRITICAL"
                })
            
            elif hazard_type == "water_damage":
                injected_steps.append({
                    "title": "Repair Water Damage",
                    "description": f"Fix water damage at {hazard.get('location')}. Must dry completely before proceeding.",
                    "time_minutes": 240,  # 4 hours
                    "step_type": "water_damage_repair",
                    "is_injected": True,
                    "requires_professional": False
                })
            
            elif hazard_type == "mold":
                injected_steps.append({
                    "title": "Mold Remediation",
                    "description": f"Remove mold from {hazard.get('location')}. Use N95 mask, seal area, kill with bleach solution.",
                    "time_minutes": 180,  # 3 hours
                    "step_type": "mold_removal",
                    "is_injected": True,
                    "requires_professional": hazard.get("severity") == "CRITICAL"
                })
        
        return injected_steps + steps
    
    def _inject_damage_repairs(
        self,
        steps: List[Dict],
        room_analysis: Dict
    ) -> List[Dict]:
        """Inject damage repair steps before finishing work"""
        condition = room_analysis.get("condition_assessment", {})
        
        injected_steps = []
        
        # Wall damage
        wall_condition = condition.get("walls", {}).get("condition")
        if wall_condition in ["poor", "fair"]:
            injected_steps.append({
                "title": "Repair Wall Damage",
                "description": f"Patch holes, fix cracks in walls. Condition: {wall_condition}",
                "time_minutes": 120,
                "step_type": "drywall_repair",
                "is_injected": True,
                "requires_professional": False
            })
        
        # Floor damage
        floor_condition = condition.get("flooring", {}).get("condition")
        if floor_condition in ["poor", "fair"]:
            injected_steps.append({
                "title": "Repair Subfloor",
                "description": f"Fix subfloor damage before new flooring. Condition: {floor_condition}",
                "time_minutes": 180,
                "step_type": "subfloor_repair",
                "is_injected": True,
                "requires_professional": False
            })
        
        # Insert after hazard fixes but before main work
        return steps[:len([s for s in steps if s.get("is_injected")])] + injected_steps + steps[len([s for s in steps if s.get("is_injected")]):]
    
    def _assign_priorities(
        self,
        steps: List[Dict],
        room_analysis: Dict
    ) -> List[Dict]:
        """Assign priority levels to all steps"""
        for step in steps:
            step_type = step.get("step_type", "")
            
            # Critical: Hazard fixes
            if step.get("requires_professional") or step_type in self.professional_required:
                step["priority"] = StepPriority.CRITICAL
            
            # Foundation: Prep, demo, structural
            elif any(keyword in step_type for keyword in ["demolition", "removal", "prep", "repair"]):
                step["priority"] = StepPriority.FOUNDATION
            
            # Finishing: Paint, trim, cleanup
            elif any(keyword in step_type for keyword in ["paint", "trim", "caulk", "cleanup"]):
                step["priority"] = StepPriority.FINISHING
            
            # Primary: Everything else
            else:
                step["priority"] = StepPriority.PRIMARY
        
        return steps
    
    def _assign_zones(
        self,
        steps: List[Dict],
        spatial_data: Dict
    ) -> List[Dict]:
        """Assign work zones based on step type and room layout"""
        for step in steps:
            step_type = step.get("step_type", "").lower()
            title = step.get("title", "").lower()
            
            # Floor zone
            if any(keyword in step_type or keyword in title for keyword in ["floor", "tile", "hardwood", "laminate"]):
                step["zone"] = WorkZone.FLOOR
            
            # Wall zone
            elif any(keyword in step_type or keyword in title for keyword in ["wall", "drywall", "paint"]):
                step["zone"] = WorkZone.WALLS
            
            # Ceiling zone
            elif any(keyword in step_type or keyword in title for keyword in ["ceiling", "lighting"]):
                step["zone"] = WorkZone.CEILING
            
            # Cabinet zone
            elif any(keyword in step_type or keyword in title for keyword in ["cabinet", "countertop", "backsplash"]):
                step["zone"] = WorkZone.CABINETS
            
            # Fixtures zone
            elif any(keyword in step_type or keyword in title for keyword in ["sink", "faucet", "toilet", "fixture"]):
                step["zone"] = WorkZone.FIXTURES
            
            # Appliances zone
            elif any(keyword in step_type or keyword in title for keyword in ["appliance", "stove", "refrigerator", "dishwasher"]):
                step["zone"] = WorkZone.APPLIANCES
            
            else:
                step["zone"] = None
        
        return steps
    
    def _optimize_sequence(self, steps: List[Dict]) -> List[OptimizedStep]:
        """Sort steps by priority ΓåÆ dependencies ΓåÆ zone"""
        # First, sort by priority
        sorted_steps = sorted(steps, key=lambda s: s.get("priority", StepPriority.PRIMARY).value)
        
        # Build optimized steps with dependency tracking
        optimized = []
        step_index = 1
        remaining_steps = list(sorted_steps)
        
        while remaining_steps:
            # Find next step with all dependencies satisfied
            added_this_round = False
            
            for step in list(remaining_steps):
                step_type = step.get("step_type", "")
                can_add = True
                dependencies = []
                
                # Check if this step has dependencies
                for dep_type, prerequisites in self.dependencies.items():
                    if dep_type in step_type:
                        # Find prerequisite steps
                        for prereq in prerequisites:
                            prereq_satisfied = False
                            
                            # Check if prereq is in optimized steps
                            for prev_step in optimized:
                                if prereq in prev_step.title.lower() or prereq in prev_step.description.lower():
                                    dependencies.append(prev_step.step_number)
                                    prereq_satisfied = True
                                    break
                            
                            # Check if prereq is in remaining steps (block if not satisfied)
                            if not prereq_satisfied:
                                for remaining in remaining_steps:
                                    remaining_type = remaining.get("step_type", "")
                                    remaining_title = remaining.get("title", "").lower()
                                    if prereq in remaining_type or prereq in remaining_title:
                                        can_add = False
                                        break
                
                # Add step if dependencies satisfied
                if can_add:
                    optimized_step = OptimizedStep(
                        step_number=step_index,
                        original_step_number=step.get("step_number", step_index),
                        title=step.get("title", "Unknown Step"),
                        description=step.get("description", ""),
                        priority=step.get("priority", StepPriority.PRIMARY),
                        zone=step.get("zone"),
                        estimated_time_hours=step.get("time_minutes", 60) / 60.0,
                        requires_professional=step.get("requires_professional", False),
                        dependencies=dependencies,
                        spatial_notes=[]
                    )
                    
                    optimized.append(optimized_step)
                    remaining_steps.remove(step)
                    step_index += 1
                    added_this_round = True
            
            # Prevent infinite loop if no step can be added
            if not added_this_round and remaining_steps:
                # Add next step anyway (circular dependency or missing prereq)
                step = remaining_steps.pop(0)
                optimized_step = OptimizedStep(
                    step_number=step_index,
                    original_step_number=step.get("step_number", step_index),
                    title=step.get("title", "Unknown Step"),
                    description=step.get("description", ""),
                    priority=step.get("priority", StepPriority.PRIMARY),
                    zone=step.get("zone"),
                    estimated_time_hours=step.get("time_minutes", 60) / 60.0,
                    requires_professional=step.get("requires_professional", False),
                    dependencies=[],
                    spatial_notes=[]
                )
                optimized.append(optimized_step)
                step_index += 1
        
        return optimized
    
    def _adjust_time_estimates(
        self,
        steps: List[OptimizedStep],
        spatial_data: Dict,
        room_analysis: Dict
    ) -> List[OptimizedStep]:
        """Adjust time estimates based on room size and condition"""
        dimensions = spatial_data.get("dimensions", {})
        floor_area = dimensions.get("floor_area_m2", 15.0)
        
        # Reference area (typical kitchen)
        reference_area = 15.0  # m┬▓
        size_multiplier = floor_area / reference_area
        
        # Condition adjustment
        condition = room_analysis.get("condition_assessment", {}).get("overall_condition", "good")
        condition_multipliers = {
            "excellent": 1.0,
            "good": 1.0,
            "fair": 1.2,
            "poor": 1.5
        }
        condition_multiplier = condition_multipliers.get(condition, 1.0)
        
        for step in steps:
            # Floor/wall work scales with room size
            if step.zone in [WorkZone.FLOOR, WorkZone.WALLS, WorkZone.CEILING]:
                step.estimated_time_hours *= size_multiplier
            
            # All work takes longer in poor condition
            step.estimated_time_hours *= condition_multiplier
            
            # Add spatial notes
            if size_multiplier > 1.3:
                step.spatial_notes.append(f"ΓÜá∩╕Å Large room ({floor_area:.1f}m┬▓) - allow extra time")
            
            if condition_multiplier > 1.1:
                step.spatial_notes.append(f"ΓÜá∩╕Å {condition.capitalize()} condition - expect delays for repairs")
        
        return steps
    
    def _find_critical_path(self, steps: List[OptimizedStep]) -> List[int]:
        """Find steps on critical path (determine total project time)"""
        # Simple heuristic: Steps with dependencies or high time
        critical = []
        
        for step in steps:
            if step.dependencies or step.estimated_time_hours > 4.0:
                critical.append(step.step_number)
        
        return critical
    
    def _generate_adjustments_summary(
        self,
        original_count: int,
        final_count: int,
        room_analysis: Dict,
        spatial_data: Dict
    ) -> str:
        """Generate human-readable summary of optimizations"""
        injected = final_count - original_count
        hazards = len(room_analysis.get("hazards", []))
        condition = room_analysis.get("condition_assessment", {}).get("overall_condition", "unknown")
        floor_area = spatial_data.get("dimensions", {}).get("floor_area_m2", 0)
        
        summary_parts = []
        
        if injected > 0:
            summary_parts.append(f"Added {injected} critical prep steps")
        
        if hazards > 0:
            summary_parts.append(f"Prioritized {hazards} hazard fixes")
        
        if condition in ["fair", "poor"]:
            summary_parts.append(f"Extended timeline for {condition} condition")
        
        if floor_area > 20:
            summary_parts.append(f"Scaled for large room ({floor_area:.1f}m┬▓)")
        
        return " | ".join(summary_parts) if summary_parts else "No major adjustments needed"


# Example usage
if __name__ == "__main__":
    # Sample data
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Remove Old Cabinets",
            "description": "Unscrew and remove existing cabinets",
            "time_minutes": 120,
            "step_type": "demolition"
        },
        {
            "step_number": 2,
            "title": "Install New Cabinets",
            "description": "Hang upper cabinets, then lower cabinets",
            "time_minutes": 240,
            "step_type": "install_cabinets"
        },
        {
            "step_number": 3,
            "title": "Install Countertop",
            "description": "Measure, cut, and install quartz countertop",
            "time_minutes": 180,
            "step_type": "install_countertop"
        },
        {
            "step_number": 4,
            "title": "Paint Walls",
            "description": "Prime and paint walls with 2 coats",
            "time_minutes": 300,
            "step_type": "paint"
        }
    ]
    
    room_analysis = {
        "hazards": [
            {
                "type": "electrical",
                "severity": "HIGH",
                "location": "outlet near sink",
                "description": "Missing GFCI protection"
            }
        ],
        "condition_assessment": {
            "overall_condition": "fair",
            "walls": {"condition": "fair"},
            "flooring": {"condition": "good"}
        }
    }
    
    spatial_data = {
        "dimensions": {
            "floor_area_m2": 18.5,
            "width_m": 4.2,
            "length_m": 4.4
        }
    }
    
    # Optimize
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    # Display
    print("\n" + "="*60)
    print("OPTIMIZED PROJECT TIMELINE")
    print("="*60)
    print(f"\nTotal Time: {timeline.total_time_hours:.1f} hours")
    print(f"Professional Help Needed: {'Yes' if timeline.professional_help_needed else 'No'}")
    print(f"Adjustments: {timeline.spatial_adjustments_summary}")
    print(f"\nSteps ({len(timeline.steps)} total):")
    print("-"*60)
    
    for step in timeline.steps:
        icon = "≡ƒöº" if not step.requires_professional else "≡ƒæ╖"
        deps = f" (after steps {', '.join(map(str, step.dependencies))})" if step.dependencies else ""
        notes = f"\n    Notes: {'; '.join(step.spatial_notes)}" if step.spatial_notes else ""
        
        print(f"\n{icon} Step {step.step_number}: {step.title}")
        print(f"    Priority: {step.priority.name} | Zone: {step.zone.value if step.zone else 'General'}")
        print(f"    Time: {step.estimated_time_hours:.1f}h{deps}")
        print(f"    {step.description}{notes}")
