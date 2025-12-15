"""
ADK Agent Tests

Unit tests demonstrating the testing approach for ADK agents.
Uses pytest and mock Firestore for isolated testing.
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from models.project_state import (
    ProjectState,
    ProjectPhase,
    RoomDimensions,
    SafetyHazard,
    SeverityLevel,
)
from adk_agents.intake_vision_agent import IntakeVisionAgent
from adk_agents.compliance_loop_agent import ComplianceLoopAgent
from adk_agents.project_manager import ProjectManagerAgent


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def sample_project_state():
    """Create a sample project state for testing"""
    return ProjectState(
        project_id="test-proj-123",
        session_id="test-sess-456",
        user_id="test-user-789",
        project_type="kitchen",
        user_prompt="Modernize kitchen with white cabinets",
        zip_code="V6B 1A1",
        budget_cap_cad=10000.0,
        current_phase=ProjectPhase.INTAKE,
    )


@pytest.fixture
def mock_gemini_client():
    """Mock Gemini client for testing"""
    mock = Mock()
    return mock


@pytest.fixture
def sample_image_bytes():
    """Sample image data for testing"""
    return [b"fake_image_data_1", b"fake_image_data_2"]


# ============================================================================
# IntakeVisionAgent Tests
# ============================================================================

class TestIntakeVisionAgent:
    """Tests for the Intake & Vision Agent"""

    @pytest.mark.asyncio
    async def test_dimension_extraction(
        self, sample_project_state, mock_gemini_client, sample_image_bytes
    ):
        """Test that dimensions are extracted from images"""
        agent = IntakeVisionAgent(mock_gemini_client)

        results = await agent.run(
            sample_project_state, sample_image_bytes, "Remodel kitchen"
        )

        # Verify dimensions were extracted
        assert results["dimensions"] is not None
        assert isinstance(results["dimensions"], RoomDimensions)
        assert results["dimensions"].total_area_sqft > 0
        assert 0.0 <= results["dimensions"].confidence_score <= 1.0

    @pytest.mark.asyncio
    async def test_safety_hazard_detection(
        self, sample_project_state, mock_gemini_client, sample_image_bytes
    ):
        """Test that safety hazards are identified"""
        agent = IntakeVisionAgent(mock_gemini_client)

        results = await agent.run(
            sample_project_state, sample_image_bytes, "Remodel kitchen"
        )

        # Verify hazards were checked
        assert "safety_hazards" in results
        assert isinstance(results["safety_hazards"], list)

        # If hazards found, verify structure
        if results["safety_hazards"]:
            hazard = results["safety_hazards"][0]
            assert isinstance(hazard, SafetyHazard)
            assert hazard.hazard_type in [
                "potential_asbestos",
                "lead_paint",
                "electrical",
                "structural",
                "mold",
            ]

    @pytest.mark.asyncio
    async def test_diy_suitability_check(
        self, sample_project_state, mock_gemini_client, sample_image_bytes
    ):
        """Test DIY suitability assessment"""
        agent = IntakeVisionAgent(mock_gemini_client)

        results = await agent.run(
            sample_project_state, sample_image_bytes, "Remodel kitchen"
        )

        # Verify suitability decision
        assert "project_suitable_for_diy" in results
        assert isinstance(results["project_suitable_for_diy"], bool)
        assert "suitability_notes" in results

    @pytest.mark.asyncio
    async def test_critical_hazard_makes_unsuitable(self, mock_gemini_client):
        """Test that CRITICAL hazards mark project as unsuitable"""
        agent = IntakeVisionAgent(mock_gemini_client)

        # Create hazards with one CRITICAL
        hazards = [
            SafetyHazard(
                hazard_id="haz_critical",
                hazard_type="structural_failure",
                severity=SeverityLevel.CRITICAL,
                location="Load-bearing wall",
                description="Critical structural damage",
                immediate_action_required=True,
                immediate_action="Evacuate and call structural engineer",
                requires_professional=True,
                estimated_risk_level=10.0,
            )
        ]

        is_suitable = await agent._check_suitability(hazards, "Test condition")

        assert is_suitable is False


# ============================================================================
# ComplianceLoopAgent Tests
# ============================================================================

class TestComplianceLoopAgent:
    """Tests for the Compliance Loop Agent"""

    @pytest.mark.asyncio
    async def test_loop_terminates_at_max_iterations(
        self, sample_project_state, mock_gemini_client
    ):
        """Test that loop doesn't exceed max iterations"""
        mock_search = Mock()
        agent = ComplianceLoopAgent(mock_gemini_client, mock_search)
        agent.max_iterations = 3  # Set low for testing

        # Mock the evaluator to always return low confidence (force max iterations)
        with patch.object(agent, "_evaluate_findings") as mock_eval:
            mock_eval.return_value = {
                "findings": [],
                "all_answered": False,
                "avg_confidence": 0.5,  # Below threshold
                "refined_questions": [{"question": "test"}],
            }

            results = await agent.run(sample_project_state)

            # Verify it stopped at max iterations
            assert results["iterations_used"] <= agent.max_iterations

    @pytest.mark.asyncio
    async def test_high_confidence_terminates_early(
        self, sample_project_state, mock_gemini_client
    ):
        """Test that high confidence terminates loop early"""
        mock_search = Mock()
        agent = ComplianceLoopAgent(mock_gemini_client, mock_search)

        # Mock evaluator to return high confidence immediately
        with patch.object(agent, "_evaluate_findings") as mock_eval:
            mock_eval.return_value = {
                "findings": [Mock()],
                "all_answered": True,
                "avg_confidence": 0.95,  # Above threshold
                "refined_questions": [],
            }

            results = await agent.run(sample_project_state)

            # Should terminate in 1 iteration
            assert results["iterations_used"] == 1
            assert results["final_confidence"] >= 0.9

    @pytest.mark.asyncio
    async def test_compliance_findings_have_citations(
        self, sample_project_state, mock_gemini_client
    ):
        """Test that compliance findings include source citations"""
        mock_search = Mock()
        agent = ComplianceLoopAgent(mock_gemini_client, mock_search)

        results = await agent.run(sample_project_state)

        # Verify findings have citations
        for finding in results["compliance_findings"]:
            assert hasattr(finding, "code_reference")
            assert hasattr(finding, "source_url")
            assert hasattr(finding, "confidence_score")


# ============================================================================
# ProjectManager Tests
# ============================================================================

class TestProjectManagerAgent:
    """Tests for the Project Manager orchestrator"""

    def test_phase_validation_prevents_skipping(self, sample_project_state):
        """Test that you cannot skip phases"""
        manager = ProjectManagerAgent()

        # Try to skip from INTAKE to DESIGN (should fail)
        is_valid, error = manager.validate_phase_transition(
            ProjectPhase.INTAKE, ProjectPhase.DESIGN, sample_project_state
        )

        assert is_valid is False
        assert "skip" in error.lower()

    def test_phase_validation_enforces_prerequisites(self):
        """Test that phase prerequisites are enforced"""
        manager = ProjectManagerAgent()

        # Create project...without dimensions
        project = ProjectState(
            project_id="test",
            session_id="test",
            user_id="test",
            project_type="kitchen",
            user_prompt="test",
            current_phase=ProjectPhase.INTAKE,
            dimensions=None,  # Missing dimensions
        )

        # Try to move to COMPLIANCE without dimensions
        is_valid, error = manager.validate_phase_transition(
            ProjectPhase.INTAKE, ProjectPhase.COMPLIANCE, project
        )

        assert is_valid is False
        assert "dimensions" in error.lower()

    @pytest.mark.asyncio
    async def test_phase_advance_logs_history(self, sample_project_state):
        """Test that phase transitions are logged"""
        initial_history_length = len(sample_project_state.phase_history)

        sample_project_state.advance_phase(ProjectPhase.COMPLIANCE)

        assert len(sample_project_state.phase_history) == initial_history_length + 1
        assert sample_project_state.current_phase == ProjectPhase.COMPLIANCE

        last_entry = sample_project_state.phase_history[-1]
        assert last_entry["from"] == "INTAKE"
        assert last_entry["to"] == "COMPLIANCE"
        assert "timestamp" in last_entry


# ============================================================================
# Integration Tests
# ============================================================================

class TestADKIntegration:
    """End-to-end integration tests"""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_full_workflow_phases(self, sample_project_state, mock_gemini_client):
        """Test complete workflow progression through all phases"""
        manager = ProjectManagerAgent()

        # Initialize at INTAKE
        assert sample_project_state.current_phase == ProjectPhase.INTAKE

        # Simulate completing INTAKE
        sample_project_state.dimensions = RoomDimensions(
            room_length_ft=12.0,
            room_width_ft=10.0,
            ceiling_height_ft=8.0,
            total_area_sqft=120.0,
            confidence_score=0.85,
        )

        # Advance to COMPLIANCE
        sample_project_state.advance_phase(ProjectPhase.COMPLIANCE)
        assert sample_project_state.current_phase == ProjectPhase.COMPLIANCE

        # Test that full history is tracked
        assert len(sample_project_state.phase_history) >= 1


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--asyncio-mode=auto"])
