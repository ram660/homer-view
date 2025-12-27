"""
Workflow Executor - Intelligent workflow execution with automatic parallelization

Executes workflow steps with optimal parallelization based on dependencies:
- Steps with no dependencies run first
- Steps with satisfied dependencies run as soon as possible
- Independent steps run in parallel
"""

import logging
import asyncio
from typing import Dict, Any, List, Callable, Optional, Set
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class WorkflowStep:
    """Represents a single workflow step"""
    name: str
    func: Callable
    kwargs: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    result: Any = None
    completed: bool = False
    failed: bool = False
    error: Optional[Exception] = None


class WorkflowExecutor:
    """
    Execute workflow steps with optimal parallelization.
    
    Automatically determines execution order based on dependencies
    and runs independent steps in parallel.
    
    Example:
        executor = WorkflowExecutor()
        executor.add_step("analyze", analyze_func, {})
        executor.add_step("materials", research_materials, {}, ["analyze"])
        executor.add_step("labor", estimate_labor, {}, ["analyze"])
        executor.add_step("tools", calculate_tools, {}, ["analyze"])
        executor.add_step("scenarios", generate_scenarios, {}, 
                         ["materials", "labor", "tools"])
        
        results = await executor.execute()
        # Automatically parallelizes materials/labor/tools!
    """
    
    def __init__(self):
        self.steps: Dict[str, WorkflowStep] = {}
        self.execution_log: List[str] = []
    
    def add_step(
        self,
        name: str,
        func: Callable,
        kwargs: Optional[Dict[str, Any]] = None,
        dependencies: Optional[List[str]] = None
    ) -> 'WorkflowExecutor':
        """
        Add a step to the workflow.
        
        Args:
            name: Unique step name
            func: Async function to execute
            kwargs: Keyword arguments to pass to func
            dependencies: List of step names that must complete first
            
        Returns:
            Self for chaining
        """
        if name in self.steps:
            raise ValueError(f"Step '{name}' already exists")
        
        # Validate dependencies exist
        deps = dependencies or []
        for dep in deps:
            if dep not in self.steps and dep != name:
                logger.warning(f"⚠️ Step '{name}' depends on '{dep}' which hasn't been added yet")
        
        self.steps[name] = WorkflowStep(
            name=name,
            func=func,
            kwargs=kwargs or {},
            dependencies=deps
        )
        
        logger.info(f"📝 Added step '{name}' (depends on: {deps or 'none'})")
        return self
    
    def _get_ready_steps(self) -> List[WorkflowStep]:
        """Get steps that are ready to execute (dependencies satisfied)"""
        ready = []
        
        for step in self.steps.values():
            if step.completed or step.failed:
                continue
            
            # Check if all dependencies are completed
            deps_satisfied = all(
                self.steps[dep].completed
                for dep in step.dependencies
                if dep in self.steps
            )
            
            if deps_satisfied:
                ready.append(step)
        
        return ready
    
    def _inject_dependency_results(self, step: WorkflowStep) -> Dict[str, Any]:
        """
        Inject results from dependent steps into kwargs.
        
        If a dependency name matches a kwarg name, inject its result.
        """
        kwargs = step.kwargs.copy()
        
        for dep_name in step.dependencies:
            if dep_name in self.steps:
                dep_step = self.steps[dep_name]
                if dep_step.completed and dep_step.result is not None:
                    # Inject if kwarg exists
                    if dep_name in kwargs:
                        kwargs[dep_name] = dep_step.result
                    # Also make available as {dep_name}_result
                    kwargs[f"{dep_name}_result"] = dep_step.result
        
        return kwargs
    
    async def _execute_step(self, step: WorkflowStep) -> None:
        """Execute a single step"""
        try:
            logger.info(f"▶️  Executing step: {step.name}")
            
            # Inject dependency results
            kwargs = self._inject_dependency_results(step)
            
            # Execute the function
            result = await step.func(**kwargs)
            
            step.result = result
            step.completed = True
            
            self.execution_log.append(f"✅ {step.name}")
            logger.info(f"✅ Step '{step.name}' completed")
            
        except Exception as e:
            step.failed = True
            step.error = e
            
            self.execution_log.append(f"❌ {step.name}: {str(e)}")
            logger.error(f"❌ Step '{step.name}' failed: {e}", exc_info=True)
    
    async def execute(
        self,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Execute all workflow steps with optimal parallelization.
        
        Args:
            progress_callback: Optional callback(message, percent) for progress
            
        Returns:
            Dict mapping step names to their results
        """
        logger.info("="*80)
        logger.info(f"🚀 Starting workflow execution ({len(self.steps)} steps)")
        logger.info("="*80)
        
        total_steps = len(self.steps)
        completed_count = 0
        
        while True:
            # Get steps ready to execute
            ready_steps = self._get_ready_steps()
            
            if not ready_steps:
                # Check if all steps are complete
                all_complete = all(
                    step.completed or step.failed
                    for step in self.steps.values()
                )
                
                if all_complete:
                    break
                else:
                    # Deadlock detection
                    incomplete = [
                        step.name for step in self.steps.values()
                        if not step.completed and not step.failed
                    ]
                    logger.error(f"❌ Deadlock detected! Incomplete steps: {incomplete}")
                    raise RuntimeError(f"Workflow deadlock: {incomplete}")
            
            # Execute ready steps in parallel
            if len(ready_steps) > 1:
                logger.info(f"⚡ Running {len(ready_steps)} steps in parallel: {[s.name for s in ready_steps]}")
            
            await asyncio.gather(*[
                self._execute_step(step)
                for step in ready_steps
            ])
            
            # Update progress
            completed_count += len(ready_steps)
            if progress_callback:
                progress_pct = int((completed_count / total_steps) * 100)
                await progress_callback(
                    f"Completed {completed_count}/{total_steps} steps",
                    progress_pct
                )
        
        # Compile results
        results = {}
        failed_steps = []
        
        for name, step in self.steps.items():
            if step.completed:
                results[name] = step.result
            elif step.failed:
                failed_steps.append((name, step.error))
        
        # Log execution summary
        logger.info("="*80)
        logger.info(f"📊 Workflow execution complete")
        logger.info(f"✅ Successful: {len(results)}/{total_steps}")
        if failed_steps:
            logger.warning(f"❌ Failed: {len(failed_steps)}")
            for name, error in failed_steps:
                logger.warning(f"  - {name}: {error}")
        logger.info(f"📝 Execution order: {' → '.join(self.execution_log)}")
        logger.info("="*80)
        
        return results
    
    def visualize(self) -> str:
        """
        Generate a text visualization of the workflow graph.
        
        Returns:
            ASCII diagram of workflow
        """
        lines = ["Workflow Dependency Graph:", ""]
        
        # Group by dependency level
        levels: List[List[str]] = []
        remaining = set(self.steps.keys())
        
        while remaining:
            current_level = []
            for name in list(remaining):
                step = self.steps[name]
                deps_in_remaining = [d for d in step.dependencies if d in remaining]
                if not deps_in_remaining:
                    current_level.append(name)
                    remaining.remove(name)
            
            if current_level:
                levels.append(current_level)
            else:
                # Circular dependency
                lines.append(f"⚠️  Circular dependency detected: {remaining}")
                break
        
        # Render levels
        for i, level in enumerate(levels):
            if len(level) > 1:
                lines.append(f"Level {i} (parallel): {', '.join(level)}")
            else:
                lines.append(f"Level {i}: {level[0]}")
            
            # Show dependencies
            for name in level:
                deps = self.steps[name].dependencies
                if deps:
                    lines.append(f"  ↑ depends on: {', '.join(deps)}")
        
        return "\n".join(lines)


# Example usage function
async def example_workflow():
    """Example of using WorkflowExecutor"""
    
    async def analyze():
        await asyncio.sleep(1)
        return {"analysis": "complete"}
    
    async def research_materials(analysis_result):
        await asyncio.sleep(2)
        return {"materials": "found"}
    
    async def estimate_labor(analysis_result):
        await asyncio.sleep(1)
        return {"labor": "estimated"}
    
    async def calculate_tools(analysis_result):
        await asyncio.sleep(1.5)
        return {"tools": "calculated"}
    
    async def generate_scenarios(materials_result, labor_result, tools_result):
        await asyncio.sleep(0.5)
        return {"scenarios": "generated"}
    
    executor = WorkflowExecutor()
    executor.add_step("analyze", analyze)
    executor.add_step("materials", research_materials, {}, ["analyze"])
    executor.add_step("labor", estimate_labor, {}, ["analyze"])
    executor.add_step("tools", calculate_tools, {}, ["analyze"])
    executor.add_step("scenarios", generate_scenarios, {}, 
                     ["materials", "labor", "tools"])
    
    print(executor.visualize())
    print()
    
    results = await executor.execute()
    print(f"\nResults: {results}")


if __name__ == "__main__":
    asyncio.run(example_workflow())
