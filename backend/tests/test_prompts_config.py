"""
Tests for Centralized Prompts Configuration

Validates that all prompts are properly formatted, accessible,
and work correctly with variable substitution.
"""

import pytest
from prompt_configs.prompts_config import (
    PROMPTS,
    PromptsConfig,
    PromptTemplate,
    IntakeVisionPrompts,
    VisualTransformationPrompts,
    CompliancePrompts,
    CostEstimationPrompts,
    ProductSourcingPrompts,
    ValidationPrompts,
    DesignStudioPrompts,
    StepImagePrompts,
    CostAnalysisPrompts,
)


class TestPromptTemplate:
    """Test PromptTemplate dataclass"""
    
    def test_prompt_template_creation(self):
        """Test creating a PromptTemplate"""
        template = PromptTemplate(
            description="Test prompt",
            model="gemini-2.5-flash-flash",
            temperature=0.5,
            template="Hello {name}, welcome to {location}!"
        )
        
        assert template.description == "Test prompt"
        assert template.model == "gemini-2.5-flash-flash"
        assert template.temperature == 0.5
        assert "{name}" in template.template
    
    def test_prompt_template_format(self):
        """Test formatting a prompt with variables"""
        template = PromptTemplate(
            description="Greeting",
            model="gemini-2.5-flash-flash",
            temperature=0.3,
            template="Hello {name}, you are in {location}."
        )
        
        formatted = template.format(name="Alice", location="Vancouver")
        assert formatted == "Hello Alice, you are in Vancouver."
    
    def test_prompt_template_missing_variable(self):
        """Test that missing variables raise KeyError"""
        template = PromptTemplate(
            description="Test",
            model="gemini-2.5-flash-flash",
            temperature=0.3,
            template="Hello {name}"
        )
        
        with pytest.raises(KeyError):
            template.format()  # Missing 'name' variable


class TestIntakeVisionPrompts:
    """Test IntakeVisionAgent prompts"""
    
    def test_dimension_extraction_prompt_exists(self):
        """Test dimension extraction prompt is accessible"""
        prompt = PROMPTS.intake_vision.dimension_extraction
        
        assert isinstance(prompt, PromptTemplate)
        assert "dimension" in prompt.description.lower()
        assert prompt.temperature <= 0.3  # Should be deterministic
    
    def test_dimension_extraction_format(self):
        """Test dimension extraction prompt formatting"""
        formatted = PROMPTS.intake_vision.dimension_extraction.format(
            room_type="kitchen",
            project_type="kitchen renovation"
        )
        
        assert "kitchen" in formatted
        assert "dimension" in formatted.lower()
        assert len(formatted) > 100  # Should be comprehensive
    
    def test_hazard_detection_prompt_exists(self):
        """Test hazard detection prompt is accessible"""
        prompt = PROMPTS.intake_vision.hazard_detection
        
        assert isinstance(prompt, PromptTemplate)
        assert "hazard" in prompt.description.lower()
        assert prompt.temperature <= 0.3
    
    def test_hazard_detection_format(self):
        """Test hazard detection prompt formatting"""
        formatted = PROMPTS.intake_vision.hazard_detection.format(
            project_type="bathroom renovation"
        )
        
        assert "bathroom" in formatted.lower()
        assert "asbestos" in formatted.lower()
        assert "lead" in formatted.lower()
        assert "electrical" in formatted.lower()
    
    def test_condition_assessment_prompt_exists(self):
        """Test condition assessment prompt is accessible"""
        prompt = PROMPTS.intake_vision.condition_assessment
        
        assert isinstance(prompt, PromptTemplate)
        assert prompt.model == "gemini-2.5-flash-flash"


class TestVisualTransformationPrompts:
    """Test VisualTransformationAgent prompts"""
    
    def test_transformation_base_prompt(self):
        """Test transformation base prompt"""
        prompt = PROMPTS.visual_transformation.transformation_base
        
        assert isinstance(prompt, PromptTemplate)
        assert "dimension_lock" in prompt.template
        assert "preserve" in prompt.template.lower()
        assert "negative constraints" in prompt.template.lower()
    
    def test_dimension_lock_with_measurements(self):
        """Test dimension lock prompt with known measurements"""
        formatted = PROMPTS.visual_transformation.dimension_lock_template.format(
            width_m=4.2,
            length_m=3.5,
            ceiling_height_m=2.7,
            area_sqm=14.7
        )
        
        assert "4.2" in formatted
        assert "3.5" in formatted
        assert "2.7" in formatted
        assert "14.7" in formatted
    
    def test_camera_position_standard(self):
        """Test standard camera position prompt"""
        formatted = PROMPTS.visual_transformation.camera_position_standard.format()
        
        assert "camera" in formatted.lower()
        assert "perspective" in formatted.lower()
    
    def test_lighting_natural_day(self):
        """Test natural daylight lighting prompt"""
        formatted = PROMPTS.visual_transformation.lighting_natural_day.format()
        
        assert "lighting" in formatted.lower()
        assert "natural" in formatted.lower()
    
    def test_image_analysis_prompt(self):
        """Test image analysis prompt"""
        formatted = PROMPTS.visual_transformation.image_analysis.format()
        
        assert "analyze" in formatted.lower()
        assert "json" in formatted.lower()
        assert "spatial_analysis" in formatted


class TestCompliancePrompts:
    """Test ComplianceLoopAgent prompts"""
    
    def test_code_search_query_prompt(self):
        """Test building code search query generation"""
        formatted = PROMPTS.compliance.code_search_query.format(
            code_category="electrical",
            location="Vancouver, BC",
            project_type="kitchen",
            project_scope="Installing new outlets"
        )
        
        assert "electrical" in formatted
        assert "Vancouver" in formatted
        assert "kitchen" in formatted
    
    def test_code_validation_prompt(self):
        """Test code validation prompt"""
        formatted = PROMPTS.compliance.code_validation.format(
            project_type="bathroom",
            project_details="Installing GFCI outlets",
            building_codes="BC Building Code 2012"
        )
        
        assert "bathroom" in formatted
        assert "GFCI" in formatted
        assert "BC Building Code" in formatted


class TestCostEstimationPrompts:
    """Test cost estimation prompts"""
    
    def test_material_calculation_prompt(self):
        """Test material calculation with code execution"""
        formatted = PROMPTS.cost_estimation.material_calculation.format(
            project_type="kitchen",
            width_m=4.0,
            length_m=3.5,
            ceiling_height_m=2.7,
            floor_area_m2=14.0,
            material_list="Flooring, Paint"
        )
        
        assert "4.0" in formatted
        assert "3.5" in formatted
        assert "code execution" in formatted.lower()
    
    def test_pricing_validation_prompt(self):
        """Test pricing validation prompt"""
        formatted = PROMPTS.cost_estimation.pricing_validation.format(
            bill_of_materials="Ceramic Tile: $500"
        )
        
        assert "Ceramic Tile" in formatted
        assert "market" in formatted.lower()


class TestProductSourcingPrompts:
    """Test product sourcing prompts"""
    
    def test_product_search_query_prompt(self):
        """Test product search URL generation"""
        formatted = PROMPTS.product_sourcing.product_search_query.format(
            material_name="White Subway Tile",
            style="modern",
            room_type="bathroom",
            specifications="3x6 inch, glossy"
        )
        
        assert "White Subway Tile" in formatted
        assert "modern" in formatted
    
    def test_tutorial_recommendations_prompt(self):
        """Test tutorial recommendations"""
        formatted = PROMPTS.product_sourcing.tutorial_recommendations.format(
            task_description="Install bathroom vanity",
            project_type="bathroom",
            skill_level="beginner"
        )
        
        assert "bathroom vanity" in formatted
        assert "beginner" in formatted


class TestValidationPrompts:
    """Test validation prompts"""
    
    def test_dimension_accuracy_check_prompt(self):
        """Test dimension validation prompt"""
        formatted = PROMPTS.validation.dimension_accuracy_check.format(
            width_m=4.2,
            length_m=3.5,
            ceiling_height_m=2.7,
            floor_area_m2=14.7
        )
        
        assert "4.2" in formatted
        assert "accuracy" in formatted.lower()


class TestDesignStudioPrompts:
    """Test DesignStudioAgent prompts"""
    
    def test_transformation_builder_prompt(self):
        """Test transformation builder prompt"""
        formatted = PROMPTS.design_studio.transformation_builder.format(
            room_type="kitchen",
            user_vision="Modern white cabinets",
            compliance_constraints="42-inch island clearance",
            area_sqft=120
        )
        
        assert "kitchen" in formatted
        assert "Modern white cabinets" in formatted
        assert "42-inch" in formatted
        assert "120" in formatted


class TestStepImagePrompts:
    """Test DIY step image generation prompts"""
    
    def test_assembly_step_prompt(self):
        """Test assembly step diagram prompt"""
        formatted = PROMPTS.step_images.assembly_step.format(
            step_number=1,
            step_title="Attach legs to table",
            instruction_text="1. Align leg bracket\n2. Insert screws",
            annotations="- Use drill\n- Torque to 20 ft-lbs",
            dimension_constraint=""
        )
        
        assert "STEP 1" in formatted
        assert "Attach legs" in formatted
        assert "Align leg bracket" in formatted
    
    def test_renovation_step_prompt(self):
        """Test renovation step visualization prompt"""
        formatted = PROMPTS.step_images.renovation_step.format(
            project_type="kitchen",
            step_number=2,
            step_title="Paint walls",
            instruction_text="1. Prime walls\n2. Apply 2 coats",
            annotations="",
            dimension_constraint=""
        )
        
        assert "kitchen" in formatted
        assert "STEP 2" in formatted
        assert "Paint walls" in formatted
    
    def test_repair_step_prompt(self):
        """Test repair step diagram prompt"""
        formatted = PROMPTS.step_images.repair_step.format(
            step_number=3,
            step_title="Replace GFCI outlet",
            instruction_text="1. Turn off power\n2. Test voltage",
            annotations="- Wear gloves",
            dimension_constraint=""
        )
        
        assert "STEP 3" in formatted
        assert "GFCI" in formatted
        assert "safety" in formatted.lower()


class TestCostAnalysisPrompts:
    """Test cost analysis prompts"""
    
    def test_renovation_cost_estimate_prompt(self):
        """Test renovation cost estimation prompt"""
        formatted = PROMPTS.cost_analysis.renovation_cost_estimate.format(
            transformation_prompt="Paint walls white",
            style="modern"
        )
        
        assert "Paint walls white" in formatted
        assert "modern" in formatted
        assert "Vancouver" in formatted
        assert "SCOPE ADHERENCE" in formatted
    
    def test_palette_extraction_prompt(self):
        """Test color palette extraction prompt"""
        formatted = PROMPTS.cost_analysis.palette_extraction.format()
        
        assert "color palette" in formatted.lower()
        assert "json" in formatted.lower()


class TestPromptsConfig:
    """Test PromptsConfig singleton"""
    
    def test_prompts_global_instance(self):
        """Test global PROMPTS instance is initialized"""
        assert isinstance(PROMPTS, PromptsConfig)
    
    def test_all_categories_exist(self):
        """Test all prompt categories are accessible"""
        assert hasattr(PROMPTS, 'intake_vision')
        assert hasattr(PROMPTS, 'visual_transformation')
        assert hasattr(PROMPTS, 'compliance')
        assert hasattr(PROMPTS, 'cost_estimation')
        assert hasattr(PROMPTS, 'product_sourcing')
        assert hasattr(PROMPTS, 'validation')
        assert hasattr(PROMPTS, 'design_studio')
        assert hasattr(PROMPTS, 'step_images')
        assert hasattr(PROMPTS, 'cost_analysis')
    
    def test_get_prompt_method(self):
        """Test universal get_prompt method"""
        prompt = PROMPTS.get_prompt(
            'intake_vision',
            'dimension_extraction',
            room_type='kitchen',
            project_type='kitchen renovation'
        )
        
        assert isinstance(prompt, str)
        assert "kitchen" in prompt
    
    def test_get_prompt_invalid_category(self):
        """Test get_prompt with invalid category raises error"""
        with pytest.raises(ValueError, match="Unknown category"):
            PROMPTS.get_prompt('nonexistent', 'some_prompt')
    
    def test_get_prompt_invalid_name(self):
        """Test get_prompt with invalid prompt name raises error"""
        with pytest.raises(ValueError, match="Unknown prompt"):
            PROMPTS.get_prompt('intake_vision', 'nonexistent_prompt')


class TestPromptQuality:
    """Test prompt quality metrics"""
    
    def test_all_prompts_have_descriptions(self):
        """Test that all prompts have descriptions"""
        categories = [
            PROMPTS.intake_vision,
            PROMPTS.visual_transformation,
            PROMPTS.compliance,
            PROMPTS.cost_estimation,
            PROMPTS.product_sourcing,
            PROMPTS.validation,
            PROMPTS.design_studio,
            PROMPTS.step_images,
            PROMPTS.cost_analysis,
        ]
        
        for category in categories:
            for attr_name in dir(category):
                if not attr_name.startswith('_'):
                    attr = getattr(category, attr_name)
                    if isinstance(attr, PromptTemplate):
                        assert attr.description, f"{attr_name} missing description"
                        assert len(attr.description) > 10, f"{attr_name} description too short"
    
    def test_all_prompts_have_models(self):
        """Test that all prompts specify a model"""
        categories = [
            PROMPTS.intake_vision,
            PROMPTS.visual_transformation,
            PROMPTS.compliance,
            PROMPTS.cost_estimation,
            PROMPTS.product_sourcing,
            PROMPTS.validation,
            PROMPTS.design_studio,
            PROMPTS.step_images,
            PROMPTS.cost_analysis,
        ]
        
        for category in categories:
            for attr_name in dir(category):
                if not attr_name.startswith('_'):
                    attr = getattr(category, attr_name)
                    if isinstance(attr, PromptTemplate):
                        assert attr.model, f"{attr_name} missing model"
                        assert "gemini" in attr.model.lower() or attr.model == "", f"{attr_name} invalid model"
    
    def test_temperature_ranges(self):
        """Test that all prompts have reasonable temperature values"""
        categories = [
            PROMPTS.intake_vision,
            PROMPTS.visual_transformation,
            PROMPTS.compliance,
            PROMPTS.cost_estimation,
            PROMPTS.product_sourcing,
            PROMPTS.validation,
            PROMPTS.design_studio,
            PROMPTS.step_images,
            PROMPTS.cost_analysis,
        ]
        
        for category in categories:
            for attr_name in dir(category):
                if not attr_name.startswith('_'):
                    attr = getattr(category, attr_name)
                    if isinstance(attr, PromptTemplate):
                        assert 0.0 <= attr.temperature <= 1.0, f"{attr_name} invalid temperature: {attr.temperature}"
    
    def test_prompts_not_empty(self):
        """Test that all prompt templates are not empty"""
        categories = [
            PROMPTS.intake_vision,
            PROMPTS.visual_transformation,
            PROMPTS.compliance,
            PROMPTS.cost_estimation,
            PROMPTS.product_sourcing,
            PROMPTS.validation,
            PROMPTS.design_studio,
            PROMPTS.step_images,
            PROMPTS.cost_analysis,
        ]
        
        for category in categories:
            for attr_name in dir(category):
                if not attr_name.startswith('_'):
                    attr = getattr(category, attr_name)
                    if isinstance(attr, PromptTemplate):
                        assert attr.template, f"{attr_name} has empty template"
                        assert len(attr.template) > 20, f"{attr_name} template too short"


class TestPromptConsistency:
    """Test consistency across prompts"""
    
    def test_json_output_prompts_contain_schema(self):
        """Test that prompts requesting JSON include schema examples"""
        json_prompts = [
            PROMPTS.intake_vision.dimension_extraction,
            PROMPTS.intake_vision.hazard_detection,
            PROMPTS.intake_vision.condition_assessment,
            PROMPTS.visual_transformation.image_analysis,
            PROMPTS.compliance.code_validation,
        ]
        
        for prompt in json_prompts:
            # Should have JSON keyword
            assert "json" in prompt.template.lower(), f"{prompt.description} missing JSON keyword"
    
    def test_temperature_by_task_type(self):
        """Test temperature appropriate for task type"""
        # Deterministic tasks (measurement, analysis) should have low temperature
        deterministic_prompts = [
            PROMPTS.intake_vision.dimension_extraction,
            PROMPTS.compliance.code_search_query,
            PROMPTS.cost_estimation.material_calculation,
        ]
        
        for prompt in deterministic_prompts:
            assert prompt.temperature <= 0.3, f"{prompt.description} should be deterministic (temp <= 0.3)"
        
        # Creative tasks can have higher temperature
        creative_prompts = [
            PROMPTS.step_images.landscaping_step,
        ]
        
        for prompt in creative_prompts:
            assert prompt.temperature >= 0.3, f"{prompt.description} can be more creative"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
