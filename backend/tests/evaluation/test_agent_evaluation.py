"""
ADK Agent Evaluation Tests

Integrates with Google ADK evaluation framework to validate agent behavior.
Tests both trajectory (tool usage) and final response quality.
"""

import pytest
from pathlib import Path
from google.adk.evaluation.agent_evaluator import AgentEvaluator


class TestTransformationAgent:
    """Test Design Studio transformation agent."""
    
    @pytest.mark.asyncio
    async def test_simple_modern_transformation(self):
        """Test modern style transformation with basic functionality."""
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.visual_transformation_agent",
            eval_dataset_file_path_or_dir="tests/evaluation/transformation_agent/simple_modern.test.json",
        )
    
    @pytest.mark.asyncio
    async def test_transformation_eval_set(self):
        """Run comprehensive transformation evaluation set."""
        eval_set_path = "tests/evaluation/transformation_agent/transformation_eval_set.evalset.json"
        
        if not Path(eval_set_path).exists():
            pytest.skip(f"Eval set not found: {eval_set_path}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.visual_transformation_agent",
            eval_dataset_file_path_or_dir=eval_set_path,
        )


class TestIntakeVisionAgent:
    """Test intake vision analysis agent."""
    
    @pytest.mark.asyncio
    async def test_dimension_extraction(self):
        """Test spatial dimension extraction accuracy."""
        test_file = "tests/evaluation/intake_vision_agent/dimension_extraction.test.json"
        
        if not Path(test_file).exists():
            pytest.skip(f"Test file not found: {test_file}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.intake_vision_agent",
            eval_dataset_file_path_or_dir=test_file,
        )
    
    @pytest.mark.asyncio
    async def test_hazard_detection(self):
        """Test safety hazard detection capabilities."""
        test_file = "tests/evaluation/intake_vision_agent/hazard_detection.test.json"
        
        if not Path(test_file).exists():
            pytest.skip(f"Test file not found: {test_file}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.intake_vision_agent",
            eval_dataset_file_path_or_dir=test_file,
        )


class TestComplianceLoopAgent:
    """Test building code compliance agent."""
    
    @pytest.mark.asyncio
    async def test_building_code_check(self):
        """Test building code validation with Google Search grounding."""
        test_file = "tests/evaluation/compliance_loop_agent/building_code_check.test.json"
        
        if not Path(test_file).exists():
            pytest.skip(f"Test file not found: {test_file}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.compliance_loop_agent",
            eval_dataset_file_path_or_dir=test_file,
        )
    
    @pytest.mark.asyncio
    async def test_compliance_eval_set(self):
        """Run comprehensive compliance evaluation set."""
        eval_set_path = "tests/evaluation/compliance_loop_agent/compliance_eval_set.evalset.json"
        
        if not Path(eval_set_path).exists():
            pytest.skip(f"Eval set not found: {eval_set_path}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.compliance_loop_agent",
            eval_dataset_file_path_or_dir=eval_set_path,
        )


class TestProjectManagerAgent:
    """Test hub orchestrator agent."""
    
    @pytest.mark.asyncio
    async def test_full_workflow_orchestration(self):
        """Test complete renovation workflow orchestration."""
        test_file = "tests/evaluation/project_manager_agent/full_workflow.test.json"
        
        if not Path(test_file).exists():
            pytest.skip(f"Test file not found: {test_file}")
        
        await AgentEvaluator.evaluate(
            agent_module="adk_agents.project_manager",
            eval_dataset_file_path_or_dir=test_file,
        )


@pytest.mark.asyncio
async def test_all_agents_directory():
    """Run all test files in evaluation directory."""
    eval_dir = Path("tests/evaluation")
    
    if not eval_dir.exists():
        pytest.skip("Evaluation directory not found")
    
    # Find all .test.json and .evalset.json files
    test_files = list(eval_dir.rglob("*.test.json")) + list(eval_dir.rglob("*.evalset.json"))
    
    if not test_files:
        pytest.skip("No test files found")
    
    for test_file in test_files:
        print(f"\n🔍 Evaluating: {test_file.relative_to(eval_dir)}")
        
        # Determine agent module from directory structure
        agent_dir = test_file.parent.name
        agent_module_map = {
            "transformation_agent": "adk_agents.visual_transformation_agent",
            "intake_vision_agent": "adk_agents.intake_vision_agent",
            "compliance_loop_agent": "adk_agents.compliance_loop_agent",
            "project_manager_agent": "adk_agents.project_manager"
        }
        
        agent_module = agent_module_map.get(agent_dir, "adk_agents.project_manager")
        
        try:
            await AgentEvaluator.evaluate(
                agent_module=agent_module,
                eval_dataset_file_path_or_dir=str(test_file),
            )
            print(f"✅ Passed: {test_file.name}")
        except Exception as e:
            print(f"❌ Failed: {test_file.name} - {str(e)}")
            raise
