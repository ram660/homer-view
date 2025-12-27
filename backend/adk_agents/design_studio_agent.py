"""
Design Studio Agent (Spoke 3)

ParallelAgent that concurrently generates visual transformations and material specifications.

Based on Google ADK ParallelAgent pattern:
- Visualizer sub-agent: Gemini 3 Pro Image transformations
- Specifier sub-agent: Material selection + BOM creation
- Runs in parallel for efficiency
- Aggregates into DesignPackage

This replaces the sequential image generation in old diy_thinking_agent.py
"""

import logging
from typing import List, Dict, Any, Optional
import base64
from datetime import datetime

from models.project_state import ProjectState, MaterialSpec, DesignArtifact
from prompt_configs.prompts_config import PROMPTS

logger = logging.getLogger(__name__)


class DesignStudioAgent:
    """
    Parallel design generation agent.
    
    Two concurrent sub-agents:
    1. Visualizer: Generates photorealistic transformations
    2. Specifier: Selects materials and creates Bill of Materials
    
    Output: DesignPackage with images + materials
    """
    
    def __init__(self, gemini_client, image_gen_service, enable_code_exec=True):
        """
        Initialize with Gemini client and image generation service.
        
        Args:
            gemini_client: Configured Google GenAI client
            image_gen_service: Image generation service (from existing codebase)
            enable_code_exec: Enable code execution for material calculations (default: True)
        """
        self.name = "DesignStudioAgent"
        self.client = gemini_client
        self.image_service = image_gen_service
        
        # FEATURE: Code Execution for accurate material calculations
        self.enable_code_exec = enable_code_exec
        if self.enable_code_exec:
            try:
                from google.genai.types import Tool, CodeExecution
                self.code_exec_tool = Tool(code_execution=CodeExecution())
                logger.info(f"{self.name} initialized with CODE EXECUTION (ParallelAgent pattern)")
            except ImportError:
                logger.warning("Code execution not available, using static formulas")
                self.code_exec_tool = None
                self.enable_code_exec = False
        else:
            self.code_exec_tool = None
            logger.info(f"{self.name} initialized (ParallelAgent pattern)")

    
    async def run(
        self,
        project_state: ProjectState,
        reference_image: bytes
    ) -> Dict[str, Any]:
        """
        Generate design concepts in parallel.
        
        Args:
            project_state: Current project state with dimensions and compliance
            reference_image: Primary uploaded image for transformation
            
        Returns:
            DesignPackage with artifacts and materials
        """
        logger.info(f"🎨 {self.name} starting parallel design generation")
        
        project_state.log_agent_action(
            agent_name=self.name,
            action="parallel_start",
            data={"prompt": project_state.user_prompt[:100]}
        )
        
        try:
            # Run sub-agents in parallel
            import asyncio
            
            visualizer_task = asyncio.create_task(
                self._run_visualizer(project_state, reference_image)
            )
            
            specifier_task = asyncio.create_task(
                self._run_specifier(project_state)
            )
            
            # Wait for both to complete
            visuals, materials = await asyncio.gather(visualizer_task, specifier_task)
            
            # Aggregate results
            design_package = {
                "design_artifacts": visuals,
                "bill_of_materials": materials,
                "total_material_cost": sum(m.total_cost_cad or 0 for m in materials)
            }
            
            project_state.log_agent_action(
                agent_name=self.name,
                action="parallel_complete",
                data={
                    "artifacts_generated": len(visuals),
                    "materials_specified": len(materials),
                    "total_cost": design_package["total_material_cost"]
                }
            )
            
            logger.info(f"✅ {self.name} complete: {len(visuals)} images, {len(materials)} materials, ${design_package['total_material_cost']:.0f}")
            
            return design_package
            
        except Exception as e:
            logger.error(f"❌ {self.name} parallel execution failed: {e}")
            project_state.log_agent_action(
                agent_name=self.name,
                action="error",
                data={"error": str(e)}
            )
            raise
    
    async def _run_visualizer(
        self,
        project_state: ProjectState,
        reference_image: bytes
    ) -> List[DesignArtifact]:
        """
        VISUALIZER SUB-AGENT: Generate photorealistic transformations.
        
        Uses:
        - Gemini 3 Pro Image for high-quality rendering
        - Context from compliance (preserve code-required features)
        - Dimensions for spatial accuracy
        """
        logger.info("🖼️  Visualizer sub-agent starting")
        
        artifacts = []
        
        try:
            # Build transformation prompt
            prompt = self._build_transformation_prompt(project_state)
            
            # TODO: Replace with actual image generation service call
            # For now, create placeholder artifact
            artifact = DesignArtifact(
                artifact_id=f"design_{datetime.utcnow().timestamp()}",
                artifact_type="rendering",
                gcs_uri=f"gs://homview-designs/{project_state.project_id}/transform_1.png",
                caption=f"Modern {project_state.project_type} transformation",
                generated_by_agent="DesignStudio.Visualizer",
                tags=["transformation", "design", project_state.project_type]
            )
            
            artifacts.append(artifact)
            
            logger.info(f"✅ Visualizer generated {len(artifacts)} designs")
            
        except Exception as e:
            logger.warning(f"Visualizer error: {e}")
        
        return artifacts
    
    async def _run_specifier(
        self,
        project_state: ProjectState
    ) -> List[MaterialSpec]:
        """
        SPECIFIER SUB-AGENT: Select materials and calculate quantities.
        
        ENHANCED: Uses code execution for accurate calculations when enabled.
        
        Considers:
        - Project dimensions (calculate quantities with code execution)
        - Compliance requirements (must use code-approved materials)
        - Budget constraints
        - User style preferences
        """
        logger.info("📋 Specifier sub-agent starting")
        
        materials = []
        
        try:
            # Calculate material quantities from dimensions
            if project_state.dimensions:
                area_sqft = project_state.dimensions.total_area_sqft or 0
                room_length = project_state.dimensions.room_length_ft
                room_width = project_state.dimensions.room_width_ft
                ceiling_height = project_state.dimensions.ceiling_height_ft
                
                # Example: Flooring calculation WITH CODE EXECUTION
                if "floor" in project_state.user_prompt.lower():
                    if self.enable_code_exec and self.code_exec_tool:
                        # Use code execution for accuracy
                        flooring_calc = await self._calculate_flooring_with_code(room_length, room_width)
                        flooring_sqft = flooring_calc["total_sqft"]
                        calc_code = flooring_calc.get("code", "")
                    else:
                        # Fallback to static formula
                        flooring_sqft = area_sqft * 1.10
                        calc_code = None
                    
                    flooring = MaterialSpec(
                        category="Flooring",
                        item_name="Luxury Vinyl Plank - Modern Oak",
                        sku="LVP-OAK-001",
                        quantity_needed=flooring_sqft,
                        unit="sqft",
                        waste_factor=0.10,  # 10% waste
                        unit_price_cad=4.50,
                        vendor_name="Home Depot",
                        alternatives=["Laminate - $2.99/sqft", "Hardwood - $8.99/sqft"],
                        calculation_code=calc_code
                    )
                    materials.append(flooring)
                
                # Example: Paint calculation WITH CODE EXECUTION
                if "paint" in project_state.user_prompt.lower():
                    if self.enable_code_exec and self.code_exec_tool:
                        # Use code execution
                        paint_calc = await self._calculate_paint_with_code(
                            room_length, room_width, ceiling_height
                        )
                        gallons_needed = paint_calc["gallons_needed"]
                        calc_code = paint_calc.get("code", "")
                    else:
                        # Fallback to static formula
                        wall_area = (room_length + room_width) * 2 * ceiling_height
                        gallons_needed = (wall_area * 2) / 400
                        calc_code = None
                    
                    paint = MaterialSpec(
                        category="Paint",
                        item_name="Benjamin Moore Regal Select - Eggshell White",
                        sku="PAINT-WHT-EGG",
                        quantity_needed=gallons_needed,
                        unit="gallon",
                        waste_factor=0.05,
                        unit_price_cad=68.00,
                        vendor_name="Benjamin Moore",
                        alternatives=["Behr Premium Plus - $42/gal"],
                        calculation_code=calc_code
                    )
                    materials.append(paint)
            
            logger.info(f"✅ Specifier created BOM with {len(materials)} materials")
            
        except Exception as e:
            logger.warning(f"Specifier error: {e}")
        
        return materials
    
    def _build_transformation_prompt(self, project_state: ProjectState) -> str:
        """Build the visual transformation prompt for Gemini 3 Pro Image"""

        # Extract key requirements
        room_type = project_state.project_type
        user_vision = project_state.user_prompt

        # Incorporate compliance constraints
        constraints = []
        for finding in project_state.compliance_findings:
            if "clearance" in finding.requirement.lower():
                constraints.append(finding.requirement)

        compliance_text = ', '.join(constraints) if constraints else 'N/A'

        prompt = PROMPTS.design_studio.transformation_builder.format(
            room_type=room_type,
            user_vision=user_vision,
            compliance_constraints=compliance_text,
            area_sqft=project_state.dimensions.total_area_sqft if project_state.dimensions else 'unknown'
        )

        return prompt

    async def _calculate_flooring_with_code(
        self,
        room_length_ft: float,
        room_width_ft: float
    ) -> Dict[str, Any]:
        """
        Calculate flooring quantities using code execution for accuracy.

        Args:
            room_length_ft: Room length in feet
            room_width_ft: Room width in feet

        Returns:
            Dict with total_sqft, code, and calculation details
        """
        prompt = f"""Calculate the exact flooring quantity needed for a room:
- Room length: {room_length_ft} feet
- Room width: {room_width_ft} feet

Requirements:
1. Calculate base area in square feet
2. Add 10% waste factor for cuts and mistakes
3. Subtract standard doorway area (3 feet × 0.25 feet per doorway, assume 1 doorway)
4. Round up to nearest whole number

Write Python code to calculate the exact flooring quantity needed.
Return the final quantity in square feet."""

        try:
            from google.genai import types

            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(code_execution=types.ToolCodeExecution())],
                    temperature=0.1  # Low temperature for deterministic calculations
                )
            )

            # Extract code and results
            code_executed = None
            code_result = None

            for part in response.candidates[0].content.parts:
                if hasattr(part, 'executable_code') and part.executable_code:
                    code_executed = part.executable_code.code
                if hasattr(part, 'code_execution_result') and part.code_execution_result:
                    code_result = part.code_execution_result.output

            # Extract the final quantity from the response text or code result
            total_sqft = self._extract_quantity_from_result(response.text, code_result)

            logger.info(f"✅ Flooring calculation: {total_sqft} sqft (code execution)")

            return {
                "total_sqft": total_sqft,
                "code": code_executed,
                "result": code_result,
                "calculation_method": "code_execution",
                "accuracy": "high"
            }

        except Exception as e:
            logger.warning(f"Code execution failed for flooring: {e}, using fallback")
            # Fallback to static formula
            total_sqft = (room_length_ft * room_width_ft) * 1.10
            return {
                "total_sqft": total_sqft,
                "code": None,
                "result": None,
                "calculation_method": "static_formula",
                "accuracy": "medium"
            }

    async def _calculate_paint_with_code(
        self,
        room_length_ft: float,
        room_width_ft: float,
        ceiling_height_ft: float
    ) -> Dict[str, Any]:
        """
        Calculate paint quantities using code execution for accuracy.

        Args:
            room_length_ft: Room length in feet
            room_width_ft: Room width in feet
            ceiling_height_ft: Ceiling height in feet

        Returns:
            Dict with gallons_needed, code, and calculation details
        """
        prompt = f"""Calculate the exact paint quantity needed for a room:
- Room length: {room_length_ft} feet
- Room width: {room_width_ft} feet
- Ceiling height: {ceiling_height_ft} feet

Requirements:
1. Calculate total wall area: (length + width) × 2 × ceiling_height
2. Subtract standard door area (21 sqft per door, assume 1 door)
3. Subtract standard window area (15 sqft per window, assume 2 windows)
4. Apply 2 coats of paint
5. Paint coverage: 400 sqft per gallon
6. Add 5% waste factor
7. Round up to nearest 0.5 gallon

Write Python code to calculate the exact paint quantity needed.
Return the final quantity in gallons."""

        try:
            from google.genai import types

            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(code_execution=types.ToolCodeExecution())],
                    temperature=0.1  # Low temperature for deterministic calculations
                )
            )

            # Extract code and results
            code_executed = None
            code_result = None

            for part in response.candidates[0].content.parts:
                if hasattr(part, 'executable_code') and part.executable_code:
                    code_executed = part.executable_code.code
                if hasattr(part, 'code_execution_result') and part.code_execution_result:
                    code_result = part.code_execution_result.output

            # Extract the final quantity from the response text or code result
            gallons_needed = self._extract_quantity_from_result(response.text, code_result)

            logger.info(f"✅ Paint calculation: {gallons_needed} gallons (code execution)")

            return {
                "gallons_needed": gallons_needed,
                "code": code_executed,
                "result": code_result,
                "calculation_method": "code_execution",
                "accuracy": "high"
            }

        except Exception as e:
            logger.warning(f"Code execution failed for paint: {e}, using fallback")
            # Fallback to static formula
            wall_area = (room_length_ft + room_width_ft) * 2 * ceiling_height_ft
            gallons_needed = (wall_area * 2) / 400
            return {
                "gallons_needed": gallons_needed,
                "code": None,
                "result": None,
                "calculation_method": "static_formula",
                "accuracy": "medium"
            }

    def _extract_quantity_from_result(self, response_text: str, code_result: Optional[str]) -> float:
        """
        Extract numerical quantity from response text or code execution result.

        Args:
            response_text: The full response text from Gemini
            code_result: The code execution result output

        Returns:
            Extracted quantity as float
        """
        import re

        # Try to extract from code result first (most reliable)
        if code_result:
            # Look for numbers in the code result
            numbers = re.findall(r'\d+\.?\d*', code_result)
            if numbers:
                return float(numbers[-1])  # Take the last number (usually the final result)

        # Fallback to extracting from response text
        if response_text:
            # Look for patterns like "X sqft" or "X gallons" or "X.X"
            patterns = [
                r'(\d+\.?\d*)\s*(?:square feet|sqft|sq ft)',
                r'(\d+\.?\d*)\s*(?:gallons?|gal)',
                r'final.*?(\d+\.?\d*)',
                r'total.*?(\d+\.?\d*)',
                r'(\d+\.?\d*)'
            ]

            for pattern in patterns:
                matches = re.findall(pattern, response_text.lower())
                if matches:
                    return float(matches[-1])

        # If all else fails, return 0
        logger.warning("Could not extract quantity from result, returning 0")
        return 0.0


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    import asyncio
    from models.project_state import ProjectState, ProjectPhase, RoomDimensions, ComplianceFinding, SeverityLevel
    
    async def test_design_studio():
        """Test the Design Studio Agent"""
        
        # Mock project state
        project = ProjectState(
            project_id="test-design",
            session_id="session-design",
            user_id="user-test",
            project_type="kitchen",
            user_prompt="Modern white cabinets with quartz countertops",
            current_phase=ProjectPhase.DESIGN,
            dimensions=RoomDimensions(
                room_length_ft=12.0,
                room_width_ft=10.0,
                ceiling_height_ft=8.0,
                total_area_sqft=120.0,
                confidence_score=0.85
            ),
            compliance_findings=[
                ComplianceFinding(
                    finding_id="comp_1",
                    code_reference="BC Building Code 9.10.15",
                    requirement="Minimum 42 inches clearance for kitchen island",
                    applies_to_project=True,
                    reason="Island planned in design",
                    severity=SeverityLevel.HIGH,
                    consequences="Code violation if not met",
                    confidence_score=0.9
                )
            ]
        )
        
        # Mock reference image
        mock_image = b"reference_image_bytes"
        
        # Initialize agent
        agent = DesignStudioAgent(gemini_client=None, image_gen_service=None)  # Mock
        
        # Run parallel generation
        design_package = await agent.run(
            project_state=project,
            reference_image=mock_image
        )
        
        print("Design Package Results:")
        print(f"  Artifacts: {len(design_package['design_artifacts'])}")
        print(f"  Materials: {len(design_package['bill_of_materials'])}")
        print(f"  Total Cost: ${design_package['total_material_cost']:.2f}")
        print("\nMaterials:")
        for mat in design_package['bill_of_materials']:
            print(f"  - {mat.item_name}: {mat.quantity_needed:.1f} {mat.unit} @ ${mat.unit_price_cad}/u = ${mat.total_cost_cad:.2f}")
    
    asyncio.run(test_design_studio())
