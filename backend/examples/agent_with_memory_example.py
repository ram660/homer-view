"""
Example: Using BaseAgent with Memory and Evaluation

Demonstrates how to create an agent that uses:
- BaseAgent pattern with ReAct loop
- 3-layer memory architecture
- Evaluation framework for benchmarking
"""

import asyncio
from agents import BaseAgent, AgentType, AgentResponse, AgentMemory, AgentEvaluator


class ExampleRepairAgent(BaseAgent):
    """
    Example agent implementing BaseAgent pattern.
    
    This agent demonstrates:
    - ReAct loop execution
    - Memory integration
    - Tool standardization
    """
    
    def __init__(self):
        """Initialize agent with memory."""
        self.memory = AgentMemory(agent_name="example_repair", session_id="demo_session")
    
    @property
    def agent_type(self) -> AgentType:
        """Agent type classification."""
        return AgentType.LLM_AGENT
    
    @property
    def agent_name(self) -> str:
        """Unique agent identifier."""
        return "example_repair"
    
    async def execute(self, problem_description: str, **kwargs) -> AgentResponse:
        """
        Main execution entry point.
        
        Demonstrates ReAct loop and memory usage.
        """
        # Initialize state
        state = {
            "problem": problem_description,
            "steps": [],
            "complete": False
        }
        
        # Save initial state to transactional memory
        self.memory.log_transaction("execute_start", {"problem": problem_description})
        
        # === ReAct Loop ===
        max_iterations = 3
        iteration = 0
        
        while not self._is_complete(state) and iteration < max_iterations:
            # Step 1: Reason
            thought = await self.reason(state)
            self._log_trace("thought", thought, state)
            
            # Step 2: Act
            available_tools = ["diagnose", "assess_safety", "find_solution"]
            action_result = await self.act(thought, available_tools)
            self._log_trace("action", action_result, state)
            
            # Step 3: Observe
            observation = await self.observe(action_result)
            self._log_trace("observation", observation, state)
            
            # Update state
            state["complete"] = True  # Simple completion for demo
            iteration += 1
        
        # Store knowledge in long-term memory
        self.memory.store_knowledge(
            key=f"repair_{problem_description[:20]}",
            value={"diagnosis": "Example diagnosis", "solution": "Example solution"},
            metadata={"problem_type": "demo"}
        )
        
        # Log final transaction
        self.memory.log_transaction("execute_complete", {"iterations": iteration})
        
        # Return response
        return AgentResponse(
            success=True,
            agent_name=self.agent_name,
            result={
                "diagnosis": "Example diagnosis",
                "solution": "Example solution",
                "iterations": iteration
            },
            react_trace=state.get("steps", []),
            metadata=self.memory.get_memory_stats()
        )
    
    async def reason(self, state: dict) -> str:
        """
        ReAct Step 1: Reason about current state.
        
        Check working memory for context.
        """
        # Check working memory for previous diagnoses
        cached_diagnosis = self.memory.get_context("last_diagnosis")
        
        if cached_diagnosis:
            return f"Similar problem seen before: {cached_diagnosis}"
        else:
            return "Analyzing problem from scratch"
    
    async def act(self, thought: str, available_tools: list) -> dict:
        """
        ReAct Step 2: Select and invoke tool.
        
        Uses standardized response format.
        """
        # Simulate tool invocation
        result = {
            "diagnosis": "Worn washer",
            "severity": "minor"
        }
        
        # Cache in working memory (expires in 1 hour)
        self.memory.set_context("last_diagnosis", result, ttl_seconds=3600)
        
        # Return standardized response
        return self._standardize_response(
            data=result,
            status="success"
        )
    
    async def observe(self, tool_result: dict) -> dict:
        """
        ReAct Step 3: Process tool output.
        
        Update state based on observation.
        """
        if tool_result.get("status") == "success":
            return {
                "observation": "Tool executed successfully",
                "data": tool_result.get("data")
            }
        else:
            return {
                "observation": "Tool failed",
                "error": tool_result.get("error_message")
            }


async def demo_agent_with_memory():
    """
    Demo 1: Agent with memory integration.
    """
    print("=" * 60)
    print("DEMO 1: Agent with Memory Integration")
    print("=" * 60)
    
    agent = ExampleRepairAgent()
    
    # Execute agent
    response = await agent.execute(problem_description="Leaky faucet")
    
    print(f"\n✅ Execution completed:")
    print(f"  Success: {response.success}")
    print(f"  Result: {response.result}")
    print(f"\n📊 Memory Stats: {response.metadata}")
    
    # Check memory
    stats = agent.memory.get_memory_stats()
    print(f"\n💾 Memory Usage:")
    print(f"  Long-term entries: {stats['long_term_entries']}")
    print(f"  Working entries: {stats['working_entries']}")
    print(f"  Transactions: {stats['transactions']}")
    
    # Search knowledge
    results = agent.memory.search_knowledge("diagnosis")
    print(f"\n🔍 Knowledge Search Results: {len(results)} found")


async def demo_agent_evaluation():
    """
    Demo 2: Agent evaluation and benchmarking.
    """
    print("\n" + "=" * 60)
    print("DEMO 2: Agent Evaluation Framework")
    print("=" * 60)
    
    # Create agent and evaluator
    agent = ExampleRepairAgent()
    evaluator = AgentEvaluator("example_repair")
    
    # Add test cases
    evaluator.add_test_case(
        test_id="test_faucet_leak",
        input_data={"problem_description": "Leaky faucet"},
        expected_output={"diagnosis": "Worn washer", "solution": "Example solution"},
        accuracy_threshold=0.7,
        max_latency_ms=1000
    )
    
    evaluator.add_test_case(
        test_id="test_clogged_drain",
        input_data={"problem_description": "Clogged drain"},
        expected_output={"diagnosis": "Example diagnosis", "solution": "Example solution"},
        accuracy_threshold=0.7
    )
    
    # Run benchmark
    print("\n🏁 Running benchmark...")
    report = await evaluator.run_benchmark(agent.execute, verbose=True)
    
    # Display results
    print(f"\n📊 Benchmark Results:")
    print(f"  Total Tests: {report.total_tests}")
    print(f"  Passed: {report.passed_tests}")
    print(f"  Failed: {report.failed_tests}")
    print(f"  Pass Rate: {report.pass_rate:.1f}%")
    print(f"  Avg Accuracy: {report.avg_accuracy:.2%}")
    print(f"  Avg Latency: {report.avg_latency_ms:.0f}ms")
    
    print(f"\n💡 Recommendations:")
    for rec in report.recommendations:
        print(f"  {rec}")


async def main():
    """Run all demos."""
    await demo_agent_with_memory()
    await demo_agent_evaluation()
    
    print("\n" + "=" * 60)
    print("All demos complete! ✅")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
