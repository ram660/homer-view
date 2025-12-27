"""
BaseAgent - Abstract base class for all HomerView.AI agents

Implements Google Cloud ADK patterns:
- Agent type classification (LLM, Sequential, Parallel, Loop, Custom)
- ReAct orchestration (Reason → Act → Observe → Loop)
- Standard tool response format
- Execution tracing for debugging
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from enum import Enum
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """
    Google ADK agent type classification.
    
    Based on Google's Agent Development Kit framework:
    - LLM_AGENT: Dynamic reasoning with LLM (e.g., Fix & Repair, Design Ideas)
    - SEQUENTIAL: Execute steps in fixed order (A → B → C)
    - PARALLEL: Execute steps simultaneously (A + B + C)
    - LOOP: Iterative refinement until condition met
    - CUSTOM: Custom Python logic beyond standard patterns
    """
    LLM_AGENT = "llm_agent"
    SEQUENTIAL = "sequential_agent"
    PARALLEL = "parallel_agent"
    LOOP = "loop_agent"
    CUSTOM = "custom_agent"


class AgentResponse(BaseModel):
    """
    Standard response format for all agents.
    
    Attributes:
        success: Whether execution completed successfully
        agent_name: Unique identifier of the agent
        result: Main result data
        react_trace: Full execution trace (Reason/Act/Observe steps) for debugging
        metadata: Optional additional metadata
    """
    success: bool
    agent_name: str
    result: Dict[str, Any]
    react_trace: List[Dict[str, Any]] = []
    metadata: Optional[Dict[str, Any]] = None


class BaseAgent(ABC):
    """
    Abstract base class for all HomerView.AI agents.
    
    Implements Google Cloud ADK patterns for consistent agent behavior:
    1. ReAct orchestration loop
    2. Standard tool interface
    3. Execution tracing
    4. Type classification
    
    Example:
        class FixRepairAgent(BaseAgent):
            @property
            def agent_type(self) -> AgentType:
                return AgentType.LLM_AGENT
            
            @property
            def agent_name(self) -> str:
                return "fix_repair"
            
            async def execute(self, **kwargs) -> AgentResponse:
                # Implementation
                pass
    """
    
    @property
    @abstractmethod
    def agent_type(self) -> AgentType:
        """
        Agent type classification.
        
        Returns:
            AgentType enum value indicating agent behavior pattern
        """
        pass
    
    @property
    @abstractmethod
    def agent_name(self) -> str:
        """
        Unique agent identifier.
        
        Returns:
            String identifier used for logging and routing
        """
        pass
    
    # ========================================================================
    # ReAct Loop Methods (Google ADK Pattern)
    # ========================================================================
    
    async def reason(self, state: Dict[str, Any]) -> str:
        """
        Step 1 of ReAct loop: Reason about current state and form hypothesis.
        
        Assess the goal and current situation, then decide what action to take next.
        
        Args:
            state: Current agent state with context and history
            
        Returns:
            Thought/reasoning trace explaining the next action
        """
        # Default implementation - override in subclasses for custom reasoning
        logger.debug(f"[{self.agent_name}] Reasoning step: {state}")
        return "Processing request with available context"
    
    async def act(self, thought: str, available_tools: List[Any]) -> Dict[str, Any]:
        """
        Step 2 of ReAct loop: Select and invoke appropriate tool.
        
        Based on the reasoning from step 1, execute the chosen action.
        
        Args:
            thought: Reasoning from previous step
            available_tools: List of tools the agent can use
            
        Returns:
            Result from tool invocation
        """
        # Default implementation - override in subclasses
        logger.debug(f"[{self.agent_name}] Action: {thought}")
        return {"status": "success", "data": {}}
    
    async def observe(self, tool_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Step 3 of ReAct loop: Process tool output and update state.
        
        Integrate the action result into context for next reasoning step.
        
        Args:
            tool_result: Output from the previous action
            
        Returns:
            Updated state incorporating the observation
        """
        # Default implementation - override in subclasses
        logger.debug(f"[{self.agent_name}] Observation: {tool_result.get('status')}")
        return tool_result
    
    # ========================================================================
    # Tool Response Standardization
    # ========================================================================
    
    def _standardize_response(
        self,
        data: Any,
        status: str = "success",
        error: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create standard tool response format.
        
        All tools should return this format for consistency:
        {
            "status": "success" | "error",
            "data": <result data>,
            "error_message": <optional error description>
        }
        
        Args:
            data: Result data from tool execution
            status: "success" or "error"
            error: Optional error message
            
        Returns:
            Standardized response dictionary
        """
        return {
            "status": status,
            "data": data,
            "error_message": error
        }
    
    # ========================================================================
    # Main Execution Entry Point
    # ========================================================================
    
    @abstractmethod
    async def execute(self, **kwargs) -> AgentResponse:
        """
        Main execution entry point for the agent.
        
        This method should implement the agent's core logic, potentially using
        the ReAct loop methods (reason/act/observe) for complex workflows.
        
        Args:
            **kwargs: Agent-specific parameters
            
        Returns:
            AgentResponse with success status, results, and execution trace
        """
        pass
    
    # ========================================================================
    # Utility Methods
    # ========================================================================
    
    def _is_complete(self, state: Dict[str, Any]) -> bool:
        """
        Check if agent execution should terminate.
        
        Default implementation checks for 'complete' flag in state.
        Override for custom completion logic.
        
        Args:
            state: Current agent state
            
        Returns:
            True if execution should stop, False to continue
        """
        return state.get("complete", False)
    
    def _log_trace(self, step_type: str, content: Any, state: Dict[str, Any]) -> None:
        """
        Log execution trace for debugging.
        
        Args:
            step_type: "thought", "action", or "observation"
            content: Step content
            state: Current state
        """
        if "steps" not in state:
            state["steps"] = []
        
        state["steps"].append({
            "type": step_type,
            "content": content,
            "agent": self.agent_name
        })
        
        logger.debug(f"[{self.agent_name}] {step_type}: {str(content)[:100]}")
