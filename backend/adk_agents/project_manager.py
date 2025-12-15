"""
Project Manager - Root Orchestrator Agent

This is the Hub in the Hub-and-Spoke architecture.
It enforces linear phase transitions and delegates to specialized sub-agents.

Based on Google ADK SequentialAgent pattern from travel-concierge sample.
"""

import logging
from typing import AsyncGenerator, Dict, Any, Optional
from datetime import datetime

from models.project_state import ProjectState, ProjectPhase
from models.diy_guide import DIYGuide

logger = logging.getLogger(__name__)


class ProjectManagerAgent:
    """
    Root orchestrator that maintains ProjectState and routes to specialized agents.
    
    This agent has NO creative logic - it is pure orchestration.
    All intelligence is delegated to sub-agents.
    
    Phase Flow:
        INTAKE → COMPLIANCE → DESIGN → SOURCING → EXECUTION
    """
    
    def __init__(self):
        """Initialize the Project Manager with sub-agent references"""
        self.name = "ProjectManager"
        
        # Sub-agents will be imported and initialized after we create them
        self.intake_agent = None  # TODO: IntakeVisionAgent
        self.compliance_agent = None  # TODO: ComplianceLoopAgent
        self.design_agent = None  # TODO: DesignStudioAgent
        self.sourcing_agent = None  # TODO: SourcingAgent
        
        logger.info(f"{self.name} initialized (Hub-and-Spoke orchestrator)")
    
    async def run(
        self,
        project_state: ProjectState,
        user_message: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Execute the renovation workflow based on current phase.
        
        Args:
            project_state: Current project state from Firestore
            user_message: Optional user input for current turn
            
        Yields:
            Streaming events (thinking updates, phase transitions, etc.)
        """
        logger.info(f"🎬 ProjectManager starting from phase: {project_state.current_phase}")
        
        # Log the orchestration decision
        project_state.log_agent_action(
            agent_name=self.name,
            action="orchestrate",
            data={
                "current_phase": project_state.current_phase.value,
                "user_message": user_message[:100] if user_message else None
            }
        )
        
        # Phase routing logic
        try:
            if project_state.current_phase == ProjectPhase.INTAKE:
                yield {"type": "phase_start", "phase": "INTAKE", "message": "Starting project intake and analysis"}
                
                # Route to Intake Agent
                if user_message:
                    # TODO: Replace with actual IntakeVisionAgent
                    yield {"type": "thinking", "message": "Analyzing uploaded images and user requirements..."}
                    
                    # Placeholder: In real implementation, call intake_agent.run()
                    # For now, auto-advance to next phase for demonstration
                    project_state.advance_phase(ProjectPhase.COMPLIANCE)
                    yield {"type": "phase_complete", "phase": "INTAKE"}
            
            elif project_state.current_phase == ProjectPhase.COMPLIANCE:
                yield {"type": "phase_start", "phase": "COMPLIANCE", "message": "Checking building codes and permits"}
                
                # Route to Compliance Loop Agent
                # TODO: Replace with actual ComplianceLoopAgent
                yield {"type": "thinking", "message": "Searching municipal codes for your zip code..."}
                
                # Placeholder: In real implementation, call compliance_agent.run()
                project_state.advance_phase(ProjectPhase.DESIGN)
                yield {"type": "phase_complete", "phase": "COMPLIANCE"}
            
            elif project_state.current_phase == ProjectPhase.DESIGN:
                yield {"type": "phase_start", "phase": "DESIGN", "message": "Generating design concepts"}
                
                # Route to Design Studio Agent (ParallelAgent)
                # TODO: Replace with actual DesignStudioAgent
                yield {"type": "thinking", "message": "Creating visual transformations and material specifications..."}
                
                # Placeholder
                project_state.advance_phase(ProjectPhase.SOURCING)
                yield {"type": "phase_complete", "phase": "DESIGN"}
            
            elif project_state.current_phase == ProjectPhase.SOURCING:
                yield {"type": "phase_start", "phase": "SOURCING", "message": "Finding materials and pricing"}
                
                # Route to Sourcing Agent
                # TODO: Replace with actual SourcingAgent
                yield {"type": "thinking", "message": "Querying vendor agents for real-time pricing..."}
                
                # Placeholder
                project_state.advance_phase(ProjectPhase.EXECUTION)
                yield {"type": "phase_complete", "phase": "SOURCING"}
            
            elif project_state.current_phase == ProjectPhase.EXECUTION:
                yield {"type": "phase_start", "phase": "EXECUTION", "message": "Generating DIY guide"}
                
                # This is where the existing DIY guide logic would go
                yield {"type": "thinking", "message": "Creating step-by-step instructions..."}
                
                # Placeholder
                project_state.advance_phase(ProjectPhase.COMPLETED)
                yield {"type": "phase_complete", "phase": "EXECUTION"}
            
            elif project_state.current_phase == ProjectPhase.COMPLETED:
                yield {"type": "status", "message": "Project completed! Review your renovation plan."}
            
            # Final state update
            yield {
                "type": "state_updated",
                "project_id": project_state.project_id,
                "current_phase": project_state.current_phase.value,
                "updated_at": project_state.updated_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ ProjectManager error: {e}")
            yield {
                "type": "error",
                "error": str(e),
                "phase": project_state.current_phase.value
            }
            raise
    
    def validate_phase_transition(
        self,
        from_phase: ProjectPhase,
        to_phase: ProjectPhase,
        project_state: ProjectState
    ) -> tuple[bool, Optional[str]]:
        """
        Validate that phase transition is allowed.
        
        Args:
            from_phase: Current phase
            to_phase: Desired next phase
            project_state: Current project state
            
        Returns:
            (is_valid, error_message)
        """
        # Enforce linear progression
        phase_order = list(ProjectPhase)
        from_idx = phase_order.index(from_phase)
        to_idx = phase_order.index(to_phase)
        
        if to_idx != from_idx + 1:
            return False, f"Cannot skip from {from_phase.value} to {to_phase.value}"
        
        # Phase-specific validation
        if to_phase == ProjectPhase.COMPLIANCE:
            if not project_state.dimensions:
                return False, "Cannot proceed to COMPLIANCE without room dimensions"
        
        elif to_phase == ProjectPhase.DESIGN:
            if not project_state.compliance_findings:
                return False, "Cannot proceed to DESIGN without compliance check"
        
        elif to_phase == ProjectPhase.SOURCING:
            if not project_state.design_artifacts:
                return False, "Cannot proceed to SOURCING without approved design"
        
        elif to_phase == ProjectPhase.EXECUTION:
            if not project_state.bill_of_materials:
                return False, "Cannot proceed to EXECUTION without materials list"
        
        return True, None


# ============================================================================
# Example Usage (for testing)
# ============================================================================

async def main():
    """
    Example of how the ProjectManager would be used.
    
    In production, this would be called by the FastAPI endpoint.
    """
    from models.project_state import ProjectState, ProjectPhase, RoomDimensions
    
    # Create a new project
    project = ProjectState(
        project_id="test-123",
        session_id="session-456",
        user_id="user-789",
        project_type="kitchen",
        user_prompt="I want to remodel my kitchen with modern white cabinets",
        current_phase=ProjectPhase.INTAKE
    )
    
    # Initialize orchestrator
    manager = ProjectManagerAgent()
    
    # Run the workflow
    async for event in manager.run(project, user_message="Start remodel"):
        print(f"Event: {event}")
    
    print(f"\nFinal phase: {project.current_phase}")
    print(f"Phase history: {project.phase_history}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
