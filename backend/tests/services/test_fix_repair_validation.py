"""
Test suite for BaseAgent and validation mode functionality

Tests:
- BaseAgent abstract class requirements
- AgentType enum
- Fix & Repair validation mode
"""

import pytest
from agents.base_agent import BaseAgent, AgentType, AgentResponse
from services.fix_repair_service import fix_repair_service


class TestAgentType:
    """Test AgentType enum."""
    
    def test_agent_type_values(self):
        """Test that all expected agent types are defined."""
        assert AgentType.LLM_AGENT.value == "llm_agent"
        assert AgentType.SEQUENTIAL.value == "sequential_agent"
        assert AgentType.PARALLEL.value == "parallel_agent"
        assert AgentType.LOOP.value == "loop_agent"
        assert AgentType.CUSTOM.value == "custom_agent"


class TestBaseAgent:
    """Test BaseAgent abstract class."""
    
    def test_cannot_instantiate_base_agent(self):
        """BaseAgent is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            BaseAgent()
    
    def test_base_agent_standardize_response(self):
        """Test standard response format helper."""
        # Create a minimal concrete implementation for testing
        class TestAgent(BaseAgent):
            @property
            def agent_type(self):
                return AgentType.CUSTOM
            
            @property
            def agent_name(self):
                return "test_agent"
            
            async def execute(self, **kwargs):
                return AgentResponse(
                    success=True,
                    agent_name=self.agent_name,
                    result={}
                )
        
        agent = TestAgent()
        
        # Test success response
        response = agent._standardize_response(data={"result": "success"})
        assert response["status"] == "success"
        assert response["data"] == {"result": "success"}
        assert response["error_message"] is None
        
        # Test error response
        error_response = agent._standardize_response(
            data=None,
            status="error",
            error="Something went wrong"
        )
        assert error_response["status"] == "error"
        assert error_response["error_message"] == "Something went wrong"


class TestValidationMode:
    """Test Fix & Repair validation mode."""
    
    @pytest.mark.asyncio
    async def test_validation_mode_normal_condition(self):
        """Test validation mode with a normal condition."""
        result = await fix_repair_service.validate_condition(
            problem_description="Small hairline crack in drywall near door frame, no wider than 1/8 inch, not growing",
            time_duration="months"
        )
        
        assert result is not None
        assert result.get("mode") == "validate"
        assert "status" in result
        assert "severity_score" in result
        assert "safety" in result
        assert "timeline" in result
        assert "explanation" in result
        assert "next_steps" in result
        assert "professional_needed" in result
        assert "watch_for" in result
        assert "confidence" in result
        
        # For a small hairline crack, expect low severity
        assert result["severity_score"] <= 5
        assert result["status"] in ["normal", "monitor"]
    
    @pytest.mark.asyncio
    async def test_validation_mode_urgent_condition(self):
        """Test validation mode with an urgent condition."""
        result = await fix_repair_service.validate_condition(
            problem_description="Active water leak from ceiling, dripping onto floor, getting worse",
            time_duration="hours"
        )
        
        assert result is not None
        assert result.get("mode") == "validate"
        
        # For active water leak, expect high severity
        assert result["severity_score"] >= 7
        assert result["status"] in ["action_needed", "urgent"]
        assert result["professional_needed"] is True
        assert result["safety"] is False  # Water damage is a safety concern
    
    @pytest.mark.asyncio
    async def test_validation_mode_with_image(self):
        """Test validation mode with an image."""
        # Create a simple test image (1x1 pixel red square)
        from PIL import Image
        from io import BytesIO
        
        img = Image.new('RGB', (100, 100), color='red')
        img_bytes_io = BytesIO()
        img.save(img_bytes_io, format='PNG')
        img_bytes = img_bytes_io.getvalue()
        
        result = await fix_repair_service.validate_condition(
            problem_description="Reddish stain on ceiling",
            image_bytes_list=[img_bytes],
            time_duration="days"
        )
        
        assert result is not None
        assert result.get("mode") == "validate"
        assert "status" in result
    
    @pytest.mark.asyncio
    async def test_generate_fix_report_mode_routing(self):
        """Test that generate_fix_report correctly routes to validation mode."""
        result = await fix_repair_service.generate_fix_report(
            problem_description="Small crack in wall",
            mode="validate",
            urgency="weeks"
        )
        
        assert result is not None
        assert result.get("mode") == "validate"
        assert "status" in result
        assert "severity_score" in result
    
    @pytest.mark.asyncio
    async def test_generate_fix_report_default_diagnose_mode(self):
        """Test that generate_fix_report defaults to diagnose mode."""
        result = await fix_repair_service.generate_fix_report(
            problem_description="Leaky faucet"
        )
        
        assert result is not None
        # Diagnose mode returns these fields
        assert "problem_diagnosis" in result
        assert "safety_considerations" in result
        assert "repair_instructions" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
