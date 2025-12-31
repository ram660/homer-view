"""
Step Instruction Templates - Enhanced DIY Repair Instructions

Provides structured templates for generating high-quality, progressive
step-by-step instructions with visual checkpoints and safety warnings.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class InstructionStep:
    """Structured step in a repair instruction."""
    step_number: int
    title: str
    estimated_time_minutes: int
    difficulty: str  # "easy", "medium", "hard"
    instructions: List[str]
    visual_checkpoint: str
    safety_warnings: List[str]
    tools_needed: List[str]
    materials_needed: List[str]
    common_mistakes: List[str]
    pro_tips: List[str]
    image_prompt: Optional[str] = None


class StepInstructionTemplates:
    """Templates for generating structured repair instructions."""
    
    # Common safety checks by category
    SAFETY_CHECKS = {
        "plumbing": [
            "Turn off water supply at the main shutoff valve",
            "Place bucket or towels to catch water",
            "Wear safety glasses to protect from splashing"
        ],
        "electrical": [
            "Turn off power at the circuit breaker",
            "Use a voltage tester to verify power is off",
            "Never work on live circuits",
            "Wear rubber-soled shoes"
        ],
        "hvac": [
            "Turn off power to HVAC unit at breaker",
            "Allow system to cool down if recently running",
            "Wear work gloves when handling components"
        ],
        "general": [
            "Wear appropriate personal protective equipment (PPE)",
            "Work in well-ventilated area",
            "Keep workspace clean and organized"
        ]
    }
    
    # Common tools by category
    COMMON_TOOLS = {
        "plumbing": ["adjustable wrench", "pipe wrench", "plunger", "plumber's tape", "bucket"],
        "electrical": ["voltage tester", "wire strippers", "screwdrivers", "electrical tape", "flashlight"],
        "hvac": ["multimeter", "screwdrivers", "socket set", "flashlight"],
        "carpentry": ["hammer", "level", "measuring tape", "saw", "drill"],
        "drywall": ["utility knife", "drywall saw", "mud pan", "taping knife", "sanding block"],
        "painting": ["paint brush", "roller", "paint tray", "painter's tape", "drop cloth"]
    }
    
    # Time estimates by difficulty
    TIME_ESTIMATES = {
        "preparation": {"easy": 10, "medium": 20, "hard": 30},
        "diagnosis": {"easy": 5, "medium": 15, "hard": 30},
        "repair": {"easy": 15, "medium": 45, "hard": 120},
        "testing": {"easy": 5, "medium": 10, "hard": 20},
        "cleanup": {"easy": 5, "medium": 10, "hard": 15}
    }
    
    @classmethod
    def get_preparation_step(cls, category: str, difficulty: str = "medium") -> InstructionStep:
        """Generate a preparation step for the given category."""
        return InstructionStep(
            step_number=1,
            title="Prepare Your Workspace and Gather Materials",
            estimated_time_minutes=cls.TIME_ESTIMATES["preparation"][difficulty],
            difficulty=difficulty,
            instructions=[
                "Clear the work area of any obstacles or personal items",
                "Lay down protective covering (drop cloth, towels, or plastic sheeting)",
                "Gather all required tools and materials in one accessible location",
                "Ensure adequate lighting in the work area",
                "Review all safety warnings before beginning"
            ],
            visual_checkpoint="Work area is clear, well-lit, and all materials are within reach. Safety equipment is ready.",
            safety_warnings=cls.SAFETY_CHECKS.get(category, cls.SAFETY_CHECKS["general"]),
            tools_needed=cls.COMMON_TOOLS.get(category, []),
            materials_needed=["drop cloth or towels", "safety equipment"],
            common_mistakes=[
                "Starting work without proper lighting",
                "Not having all tools ready, causing mid-project trips to the store",
                "Skipping safety equipment setup"
            ],
            pro_tips=[
                "Take photos of the original setup before disassembly",
                "Label parts or take notes as you work for easier reassembly",
                "Have a small container ready for screws and small parts"
            ],
            image_prompt="Clean, organized workspace with tools laid out neatly, good lighting, and safety equipment visible"
        )
    
    @classmethod
    def get_diagnosis_step(cls, problem_description: str, likely_cause: str, difficulty: str = "medium") -> InstructionStep:
        """Generate a diagnosis step."""
        return InstructionStep(
            step_number=2,
            title="Diagnose the Problem",
            estimated_time_minutes=cls.TIME_ESTIMATES["diagnosis"][difficulty],
            difficulty=difficulty,
            instructions=[
                f"Carefully examine the area showing symptoms: {problem_description}",
                f"Look for signs indicating {likely_cause}",
                "Take photos or notes of what you observe",
                "Test the problem to understand when it occurs",
                "Identify the specific component that needs repair or replacement"
            ],
            visual_checkpoint=f"You can clearly see evidence of {likely_cause} and have identified the exact component needing attention.",
            safety_warnings=["Do not touch any components until you've confirmed power/water is off"],
            tools_needed=["flashlight", "camera/phone for photos"],
            materials_needed=[],
            common_mistakes=[
                "Rushing diagnosis and missing the root cause",
                "Not documenting the problem before starting repairs",
                "Assuming the cause without proper inspection"
            ],
            pro_tips=[
                "Use your phone's flashlight and camera to inspect hard-to-see areas",
                "Compare with photos of similar issues online to confirm diagnosis",
                "If unsure, consult with a professional before proceeding"
            ],
            image_prompt=f"Close-up photo showing clear evidence of {likely_cause} with annotations pointing to problem areas"
        )
    
    @classmethod
    def get_testing_step(cls, category: str, what_to_test: str, difficulty: str = "medium") -> InstructionStep:
        """Generate a testing/verification step."""
        return InstructionStep(
            step_number=99,  # Usually the second-to-last step
            title="Test Your Repair",
            estimated_time_minutes=cls.TIME_ESTIMATES["testing"][difficulty],
            difficulty="easy",
            instructions=[
                f"Slowly restore {what_to_test} (power, water, etc.)",
                "Monitor closely for any signs of the original problem",
                "Test functionality under normal operating conditions",
                "Check for any leaks, unusual sounds, or other issues",
                "Run through multiple cycles if applicable"
            ],
            visual_checkpoint="System operates normally with no signs of the original problem. No leaks, strange sounds, or other issues detected.",
            safety_warnings=[
                "Stay nearby during initial testing in case of problems",
                "Be ready to quickly shut off if issues arise",
                f"Do not leave the area until you've confirmed {what_to_test} is working properly"
            ],
            tools_needed=["flashlight for visual inspection"],
            materials_needed=[],
            common_mistakes=[
                "Not testing thoroughly before calling the job complete",
                "Walking away too soon without monitoring",
                "Testing only once instead of multiple cycles"
            ],
            pro_tips=[
                "Test during different conditions (hot/cold water, different loads, etc.)",
                "Document the successful repair with photos",
                "Keep notes on what you did for future reference"
            ],
            image_prompt="Person safely testing the repaired system, showing system operating normally with no visible problems"
        )
    
    @classmethod
    def get_cleanup_step(cls, category: str) -> InstructionStep:
        """Generate a cleanup step."""
        return InstructionStep(
            step_number=100,  # Final step
            title="Clean Up and Document",
            estimated_time_minutes=cls.TIME_ESTIMATES["cleanup"]["easy"],
            difficulty="easy",
            instructions=[
                "Collect all tools and unused materials",
                "Dispose of old parts and materials properly",
                "Clean the work area thoroughly",
                "Remove protective coverings",
                "Take 'after' photos of the completed repair",
                "Document the repair with date and what was done"
            ],
            visual_checkpoint="Work area is clean, tools are put away, and you have photographic documentation of the completed repair.",
            safety_warnings=[
                "Dispose of hazardous materials properly (old paint, chemicals, etc.)",
                "Check local regulations for disposal of specific items"
            ],
            tools_needed=["trash bags", "cleaning supplies"],
            materials_needed=[],
            common_mistakes=[
                "Leaving tools or materials scattered",
                "Not documenting the repair for future reference",
                "Improper disposal of old parts or materials"
            ],
            pro_tips=[
                "Keep a home maintenance log with all repairs documented",
                "Save receipts for materials in case of warranty issues",
                "Store leftover materials with labels for future touch-ups",
                "Share your experience to help others with similar issues"
            ],
            image_prompt="Clean, restored work area with all tools put away, showing the completed repair looking professional"
        )
    
    @classmethod
    def create_custom_step(
        cls,
        step_number: int,
        title: str,
        instructions: List[str],
        category: str,
        difficulty: str = "medium",
        estimated_minutes: int = 30,
        tools: Optional[List[str]] = None,
        materials: Optional[List[str]] = None,
        safety_warnings: Optional[List[str]] = None
    ) -> InstructionStep:
        """Create a custom instruction step with defaults filled in."""
        return InstructionStep(
            step_number=step_number,
            title=title,
            estimated_time_minutes=estimated_minutes,
            difficulty=difficulty,
            instructions=instructions,
            visual_checkpoint=f"Step {step_number} completed successfully. {title} is done correctly.",
            safety_warnings=safety_warnings or cls.SAFETY_CHECKS.get(category, []),
            tools_needed=tools or [],
            materials_needed=materials or [],
            common_mistakes=[],
            pro_tips=[],
            image_prompt=f"Clear photo showing {title} completed correctly"
        )
    
    @classmethod
    def generate_step_sequence(
        cls,
        category: str,
        problem_description: str,
        likely_cause: str,
        repair_steps: List[Dict[str, Any]],
        difficulty: str = "medium"
    ) -> List[InstructionStep]:
        """
        Generate a complete sequence of instruction steps.
        
        Args:
            category: Repair category (plumbing, electrical, etc.)
            problem_description: What the user is experiencing
            likely_cause: Diagnosed cause of the problem
            repair_steps: List of main repair steps to perform
            difficulty: Overall difficulty level
            
        Returns:
            Complete list of InstructionStep objects including prep, diagnosis, repair, test, cleanup
        """
        steps = []
        
        # Step 1: Preparation
        steps.append(cls.get_preparation_step(category, difficulty))
        
        # Step 2: Diagnosis
        steps.append(cls.get_diagnosis_step(problem_description, likely_cause, difficulty))
        
        # Steps 3-N: Main repair steps
        for i, repair_step in enumerate(repair_steps, start=3):
            step = cls.create_custom_step(
                step_number=i,
                title=repair_step.get("title", f"Repair Step {i-2}"),
                instructions=repair_step.get("instructions", []),
                category=category,
                difficulty=repair_step.get("difficulty", difficulty),
                estimated_minutes=repair_step.get("estimated_time", 30),
                tools=repair_step.get("tools", []),
                materials=repair_step.get("materials", []),
                safety_warnings=repair_step.get("safety_warnings")
            )
            
            # Add custom fields if provided
            step.visual_checkpoint = repair_step.get("visual_checkpoint", step.visual_checkpoint)
            step.common_mistakes = repair_step.get("common_mistakes", [])
            step.pro_tips = repair_step.get("pro_tips", [])
            step.image_prompt = repair_step.get("image_prompt")
            
            steps.append(step)
        
        # Second to last: Testing
        test_step = cls.get_testing_step(
            category,
            what_to_test="power" if category == "electrical" else "water" if category == "plumbing" else "system",
            difficulty=difficulty
        )
        test_step.step_number = len(steps) + 1
        steps.append(test_step)
        
        # Final: Cleanup
        cleanup_step = cls.get_cleanup_step(category)
        cleanup_step.step_number = len(steps) + 1
        steps.append(cleanup_step)
        
        return steps


# Example usage
if __name__ == "__main__":
    # Example: Generate steps for a leaky faucet repair
    repair_steps = [
        {
            "title": "Remove the Faucet Handle",
            "instructions": [
                "Locate the screw securing the handle (often under a decorative cap)",
                "Use appropriate screwdriver to remove the screw",
                "Gently pull the handle straight up to remove",
                "Set aside handle and screw in your parts container"
            ],
            "difficulty": "easy",
            "estimated_time": 10,
            "tools": ["screwdriver", "small container"],
            "visual_checkpoint": "Handle is removed, revealing the cartridge or valve stem underneath",
            "common_mistakes": ["Forcing the handle (may break internal parts)", "Losing the small screw"],
            "pro_tips": ["If handle is stuck, gentle wiggling while pulling helps", "Take a photo before removal"]
        },
        {
            "title": "Replace the Worn Washer or Cartridge",
            "instructions": [
                "Identify the type of valve (compression, cartridge, ceramic disk, or ball)",
                "Remove the old washer or cartridge",
                "Compare with new part to ensure correct replacement",
                "Install new washer or cartridge, ensuring proper orientation",
                "Apply plumber's grease to rubber parts"
            ],
            "difficulty": "medium",
            "estimated_time": 20,
            "tools": ["pliers", "replacement washer or cartridge"],
            "materials": ["replacement washer/cartridge", "plumber's grease"],
            "visual_checkpoint": "New washer or cartridge is seated properly with visible plumber's grease on rubber components",
            "common_mistakes": ["Installing cartridge backwards", "Forgetting plumber's grease", "Using wrong size washer"],
            "pro_tips": ["Bring old part to hardware store for exact match", "Plumber's grease extends part life"]
        }
    ]
    
    steps = StepInstructionTemplates.generate_step_sequence(
        category="plumbing",
        problem_description="dripping faucet in kitchen",
        likely_cause="worn washer or cartridge",
        repair_steps=repair_steps,
        difficulty="medium"
    )
    
    print(f"Generated {len(steps)} steps:")
    for step in steps:
        print(f"\nStep {step.step_number}: {step.title}")
        print(f"  Time: {step.estimated_time_minutes} min | Difficulty: {step.difficulty}")
        print(f"  Visual Checkpoint: {step.visual_checkpoint}")
