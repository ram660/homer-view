"""
Test Result Validation System

Comprehensive tests for the result validation framework.
"""

import pytest
from pathlib import Path
from services.result_validator import (
    DimensionValidator,
    PromptQualityValidator,
    PricingValidator,
    ProductRelevanceValidator,
    FlowIntegrityValidator,
    ResultValidator
)


class TestDimensionValidator:
    """Test dimension extraction validation"""
    
    def test_valid_dimensions(self):
        """Test validation of correct dimensions"""
        dimensions = {
            'width_m': 4.2,
            'length_m': 3.8,
            'ceiling_height_m': 2.7,
            'floor_area_m2': 16.0
        }
        
        result = DimensionValidator.validate(dimensions)
        
        assert result.is_valid
        assert result.score >= 0.8
        assert len(result.issues) == 0
    
    def test_dimension_out_of_range(self):
        """Test detection of unrealistic dimensions"""
        dimensions = {
            'width_m': 15.0,  # Too wide
            'length_m': 3.8,
            'ceiling_height_m': 5.0,  # Too high
            'floor_area_m2': 16.0
        }
        
        result = DimensionValidator.validate(dimensions)
        
        assert not result.is_valid
        assert result.score < 0.8
        assert len(result.issues) > 0
        assert any('out of realistic range' in issue for issue in result.issues)
    
    def test_area_inconsistency(self):
        """Test detection of area calculation errors"""
        dimensions = {
            'width_m': 4.0,
            'length_m': 3.0,
            'ceiling_height_m': 2.7,
            'floor_area_m2': 50.0  # Should be ~12, not 50
        }
        
        result = DimensionValidator.validate(dimensions)
        
        assert len(result.warnings) > 0
        assert any('Area inconsistency' in warning for warning in result.warnings)
    
    def test_ground_truth_comparison(self):
        """Test validation against known correct dimensions"""
        dimensions = {
            'width_m': 4.3,  # 2.4% error
            'length_m': 3.9,  # 2.6% error
            'ceiling_height_m': 2.8,  # 3.7% error
            'floor_area_m2': 16.8
        }
        
        ground_truth = {
            'width_m': 4.2,
            'length_m': 3.8,
            'ceiling_height_m': 2.7,
            'floor_area_m2': 15.96
        }
        
        result = DimensionValidator.validate(dimensions, ground_truth=ground_truth)
        
        assert result.is_valid
        assert 'ground_truth_avg_accuracy' in result.metadata
        assert result.metadata['ground_truth_avg_accuracy'] > 95.0


class TestPromptQualityValidator:
    """Test prompt generation quality validation"""
    
    def test_high_quality_prompt(self):
        """Test validation of well-crafted prompt"""
        prompt = """
        Transform this 4.2m × 3.8m kitchen to modern style with white shaker cabinets,
        quartz countertops, and subway tile backsplash. Preserve exact room dimensions,
        window positions, and floor area of 16.0m².
        """
        
        context = {
            'style': 'modern',
            'room_type': 'kitchen',
            'dimensions': {'width_m': 4.2, 'length_m': 3.8}
        }
        
        result = PromptQualityValidator.validate(prompt, context)
        
        assert result.is_valid
        assert result.score >= 0.8
        assert result.metadata['has_dimension_constraints']
        assert result.metadata['includes_measurements']
    
    def test_vague_prompt(self):
        """Test detection of low-quality prompt"""
        prompt = "Make this kitchen look nicer and better"
        
        context = {
            'style': 'modern',
            'room_type': 'kitchen'
        }
        
        result = PromptQualityValidator.validate(prompt, context)
        
        assert result.score < 0.7
        assert result.metadata['vague_term_count'] >= 2
    
    def test_missing_style(self):
        """Test detection of missing style term"""
        prompt = "Transform this kitchen with white cabinets"
        
        context = {'style': 'modern'}
        
        result = PromptQualityValidator.validate(prompt, context)
        
        assert not result.is_valid
        assert any("missing expected style" in issue for issue in result.issues)


class TestPricingValidator:
    """Test pricing accuracy validation"""
    
    def test_valid_pricing(self):
        """Test validation of correct pricing"""
        cost_estimate = {
            'materials': [
                {
                    'name': 'Ceramic Floor Tile (12x12)',
                    'quantity': 45.0,
                    'unit': 'sq ft',
                    'unit_cost_cad': 3.50,
                    'total_cost_cad': 157.50
                },
                {
                    'name': 'Paint (White)',
                    'quantity': 2,
                    'unit': 'gallon',
                    'unit_cost_cad': 45.00,
                    'total_cost_cad': 90.00
                }
            ],
            'estimated_labor_hours': 16,
            'estimated_labor_cost': 800
        }
        
        result = PricingValidator.validate(cost_estimate)
        
        assert result.is_valid
        assert result.score >= 0.8
        assert result.metadata['material_count'] == 2
        assert result.metadata['implied_hourly_rate'] == 50.0
    
    def test_math_error(self):
        """Test detection of calculation errors"""
        cost_estimate = {
            'materials': [
                {
                    'name': 'Ceramic Floor Tile',
                    'quantity': 45.0,
                    'unit': 'sq ft',
                    'unit_cost_cad': 3.50,
                    'total_cost_cad': 200.00  # Should be 157.50
                }
            ],
            'estimated_labor_hours': 0,
            'estimated_labor_cost': 0
        }
        
        result = PricingValidator.validate(cost_estimate)
        
        assert not result.is_valid
        assert len(result.issues) > 0
    
    def test_unrealistic_pricing(self):
        """Test detection of prices outside market ranges"""
        cost_estimate = {
            'materials': [
                {
                    'name': 'Ceramic Floor Tile',
                    'quantity': 45.0,
                    'unit': 'sq ft',
                    'unit_cost_cad': 25.00,  # Way too high
                    'total_cost_cad': 1125.00
                }
            ],
            'estimated_labor_hours': 0,
            'estimated_labor_cost': 0
        }
        
        result = PricingValidator.validate(cost_estimate)
        
        assert len(result.warnings) > 0
        assert any('seems too high' in warning for warning in result.warnings)


class TestFlowIntegrityValidator:
    """Test execution flow validation"""
    
    def test_complete_flow(self):
        """Test validation of complete execution"""
        execution_log = [
            {'type': 'session_start', 'session_id': 'test_123', 'timestamp': '2025-12-13T10:00:00Z'},
            {'type': 'llm_prompt', 'data': {'prompt': 'Extract dimensions'}, 'timestamp': '2025-12-13T10:00:01Z'},
            {'type': 'llm_response', 'data': {'dimensions': {'width_m': 4.2}}, 'timestamp': '2025-12-13T10:00:03Z'},
            {'type': 'image_generation', 'data': {}, 'timestamp': '2025-12-13T10:00:10Z'},
            {'type': 'session_end', 'session_id': 'test_123', 'timestamp': '2025-12-13T10:00:15Z'}
        ]
        
        result = FlowIntegrityValidator.validate(execution_log)
        
        assert result.is_valid
        assert result.score >= 0.9
        assert result.metadata['event_count'] == 5
    
    def test_missing_events(self):
        """Test detection of missing required events"""
        execution_log = [
            {'type': 'llm_prompt', 'data': {}, 'timestamp': '2025-12-13T10:00:00Z'},
            # Missing session_start and session_end
        ]
        
        result = FlowIntegrityValidator.validate(execution_log)
        
        assert not result.is_valid
        assert any('Missing required events' in issue for issue in result.issues)
    
    def test_error_detection(self):
        """Test detection of errors in execution"""
        execution_log = [
            {'type': 'session_start', 'session_id': 'test_123', 'timestamp': '2025-12-13T10:00:00Z'},
            {'type': 'error', 'data': {'error': 'Generation failed'}, 'timestamp': '2025-12-13T10:00:05Z'},
            {'type': 'session_end', 'session_id': 'test_123', 'timestamp': '2025-12-13T10:00:06Z'}
        ]
        
        result = FlowIntegrityValidator.validate(execution_log)
        
        assert not result.is_valid
        assert result.metadata['error_count'] == 1
        assert any('Error in execution' in issue for issue in result.issues)


class TestResultValidator:
    """Test comprehensive result validation"""
    
    def test_complete_validation(self):
        """Test end-to-end validation of session"""
        session_data = {
            'session_id': 'transform_test123',
            'style': 'modern',
            'dimensions': {
                'width_m': 4.2,
                'length_m': 3.8,
                'ceiling_height_m': 2.7,
                'floor_area_m2': 16.0,
                'room_type': 'kitchen'
            },
            'cost_estimate': {
                'materials': [
                    {
                        'name': 'Ceramic Floor Tile',
                        'quantity': 45.0,
                        'unit': 'sq ft',
                        'unit_cost_cad': 3.50,
                        'total_cost_cad': 157.50
                    }
                ],
                'estimated_labor_hours': 16,
                'estimated_labor_cost': 800
            },
            'product_links': {
                'home_depot': 'https://homedepot.ca/search?q=modern+kitchen',
                'lowes': 'https://lowes.ca/search?q=modern+kitchen'
            },
            'tutorial_links': [
                {'title': 'DIY Kitchen Renovation', 'url': 'https://youtube.com/watch?v=example'}
            ]
        }
        
        execution_log = [
            {'type': 'session_start', 'session_id': 'transform_test123', 'timestamp': '2025-12-13T10:00:00Z'},
            {
                'type': 'llm_prompt',
                'data': {
                    'prompt': 'Transform this 4.2m × 3.8m kitchen to modern style. Preserve exact dimensions.'
                },
                'timestamp': '2025-12-13T10:00:01Z'
            },
            {
                'type': 'llm_response',
                'data': {'dimensions': session_data['dimensions']},
                'timestamp': '2025-12-13T10:00:03Z'
            },
            {'type': 'image_generation', 'data': {}, 'timestamp': '2025-12-13T10:00:10Z'},
            {'type': 'session_end', 'session_id': 'transform_test123', 'timestamp': '2025-12-13T10:00:15Z'}
        ]
        
        report = ResultValidator.validate_session(session_data, execution_log)
        
        assert report.overall_score >= 0.7
        assert report.dimension_accuracy.is_valid
        assert report.flow_integrity.is_valid
        assert len(report.critical_issues) == 0
    
    def test_recommendations_generated(self):
        """Test that recommendations are generated for low scores"""
        session_data = {
            'session_id': 'test_poor_quality',
            'style': 'modern',
            'dimensions': {},  # Missing dimensions
            'cost_estimate': {},  # Missing cost data
            'product_links': {},  # No links
            'tutorial_links': []
        }
        
        execution_log = [
            {'type': 'session_start', 'session_id': 'test_poor_quality', 'timestamp': '2025-12-13T10:00:00Z'},
            {'type': 'session_end', 'session_id': 'test_poor_quality', 'timestamp': '2025-12-13T10:00:05Z'}
        ]
        
        report = ResultValidator.validate_session(session_data, execution_log)
        
        assert report.overall_score < 0.5
        assert len(report.recommendations) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
