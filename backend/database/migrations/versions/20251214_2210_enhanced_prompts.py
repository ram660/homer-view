"""Add enhanced prompts support - comprehensive analysis storage

Revision ID: 002_enhanced_prompts
Revises: 001_initial
Create Date: 2025-12-14 22:10:00.000000

This migration adds comprehensive data storage for 500+ data points from enhanced prompts:
- Object inventory table (30-50+ objects per room)
- Material catalog table (10-20+ materials per room)
- Hazard details table (0-10+ hazards per room)
- Color palette table (7+ colors per room)
- Renovation opportunities table (5-15+ projects per room)
- Lighting fixtures table
- Analysis JSONB columns in transformations (for full API responses)

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_enhanced_prompts'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add enhanced prompts support tables and columns."""
    
    # ========================================================================
    # 1. CREATE TRANSFORMATIONS TABLE (if it doesn't exist)
    # ========================================================================
    # Note: This table may not exist yet. Create it first.
    op.create_table(
        'transformations',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('session_id', sa.String(), nullable=True),
        sa.Column('original_image_url', sa.Text(), nullable=True),
        sa.Column('transformed_image_url', sa.Text(), nullable=True),
        sa.Column('style', sa.String(100), nullable=True),
        sa.Column('prompt', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        # Enhanced analysis columns (JSONB for full API responses)
        sa.Column('dimension_analysis', sa.JSON(), nullable=True),
        sa.Column('hazard_analysis', sa.JSON(), nullable=True),
        sa.Column('condition_analysis', sa.JSON(), nullable=True),
        sa.Column('image_analysis', sa.JSON(), nullable=True),
        sa.Column('material_calculation', sa.JSON(), nullable=True),
        sa.Column('multi_image_metadata', sa.JSON(), nullable=True),
        sa.Column('image_count', sa.Integer(), server_default='1'),
        sa.Column('analysis_timestamp', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_transformations_user_id', 'transformations', ['user_id'])
    op.create_index('ix_transformations_session_id', 'transformations', ['session_id'])
    op.create_index('ix_transformations_created_at', 'transformations', ['created_at'])
    
    # ========================================================================
    # 2. CREATE OBJECT_INVENTORY TABLE
    # ========================================================================
    op.create_table(
        'object_inventory',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        sa.Column('session_id', sa.String(), nullable=True),
        
        # Object identification
        sa.Column('object_id', sa.String(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('subcategory', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('location', sa.String(), nullable=True),
        
        # Dimensions (JSONB for flexibility)
        sa.Column('dimensions', sa.JSON(), nullable=True),
        
        # Material
        sa.Column('material_composition', sa.JSON(), nullable=True),
        
        # Condition (0-10 score)
        sa.Column('condition_score', sa.Float(), nullable=True),
        sa.Column('condition_notes', sa.Text(), nullable=True),
        sa.Column('wear_level', sa.String(), nullable=True),
        sa.Column('visible_damage', sa.Text(), nullable=True),
        
        # Age
        sa.Column('estimated_age_years', sa.Integer(), nullable=True),
        sa.Column('era', sa.String(), nullable=True),
        
        # Brand
        sa.Column('brand', sa.String(), nullable=True),
        sa.Column('model', sa.String(), nullable=True),
        
        # Renovation
        sa.Column('action_recommendation', sa.String(), nullable=True),
        sa.Column('remaining_life_years', sa.Integer(), nullable=True),
        sa.Column('replacement_cost_cad_low', sa.Numeric(10, 2), nullable=True),
        sa.Column('replacement_cost_cad_high', sa.Numeric(10, 2), nullable=True),
        sa.Column('replacement_cost_cad_typical', sa.Numeric(10, 2), nullable=True),
        sa.Column('refinish_potential', sa.Boolean(), default=False),
        sa.Column('urgency_score', sa.Float(), nullable=True),
        
        # Metadata
        sa.Column('confidence', sa.Float(), default=0.7),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_object_inventory_transformation_id', 'object_inventory', ['transformation_id'])
    op.create_index('ix_object_inventory_category', 'object_inventory', ['category'])
    
    # ========================================================================
    # 3. CREATE MATERIAL_CATALOG TABLE
    # ========================================================================
    op.create_table(
        'material_catalog',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        sa.Column('session_id', sa.String(), nullable=True),
        
        # Surface identification
        sa.Column('surface_id', sa.String(), nullable=False),
        sa.Column('surface_name', sa.String(), nullable=False),
        
        # Material details
        sa.Column('material', sa.String(), nullable=False),
        sa.Column('quality_tier', sa.String(), nullable=True),
        sa.Column('finish', sa.String(), nullable=True),
        sa.Column('pattern', sa.String(), nullable=True),
        
        # Color
        sa.Column('color_name', sa.String(), nullable=True),
        sa.Column('hex_code', sa.String(7), nullable=True),
        sa.Column('paint_brand', sa.String(), nullable=True),
        sa.Column('paint_color_name', sa.String(), nullable=True),
        sa.Column('paint_code', sa.String(), nullable=True),
        sa.Column('undertones', sa.JSON(), nullable=True),
        sa.Column('lrv', sa.Integer(), nullable=True),
        
        # Coverage
        sa.Column('area_m2', sa.Numeric(10, 2), nullable=True),
        sa.Column('area_sqft', sa.Numeric(10, 2), nullable=True),
        sa.Column('percentage_space', sa.Numeric(5, 2), nullable=True),
        
        # Condition
        sa.Column('condition', sa.String(), nullable=True),
        sa.Column('wear_level', sa.String(), nullable=True),
        sa.Column('damage_notes', sa.Text(), nullable=True),
        sa.Column('repair_needs', sa.JSON(), nullable=True),
        
        # Market
        sa.Column('market_availability', sa.String(), nullable=True),
        sa.Column('cost_indicator', sa.String(), nullable=True),
        sa.Column('installation_complexity', sa.String(), nullable=True),
        sa.Column('replacement_options', sa.JSON(), nullable=True),
        sa.Column('modern_equivalent', sa.String(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_material_catalog_transformation_id', 'material_catalog', ['transformation_id'])
    op.create_index('ix_material_catalog_surface_name', 'material_catalog', ['surface_name'])
    
    # ========================================================================
    # 4. CREATE HAZARD_DETAILS TABLE
    # ========================================================================
    op.create_table(
        'hazard_details',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        sa.Column('session_id', sa.String(), nullable=True),
        
        # Hazard identification
        sa.Column('hazard_id', sa.String(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('subcategory', sa.String(), nullable=True),
        sa.Column('location', sa.String(), nullable=False),
        sa.Column('visual_evidence', sa.Text(), nullable=True),
        
        # Risk assessment
        sa.Column('risk_factors', sa.JSON(), nullable=True),
        sa.Column('requires_professional', sa.Boolean(), default=True),
        sa.Column('professional_type', sa.String(), nullable=True),
        sa.Column('professional_reasoning', sa.Text(), nullable=True),
        
        # Remediation
        sa.Column('remediation_complexity', sa.String(), nullable=True),
        sa.Column('remediation_hours', sa.Numeric(10, 2), nullable=True),
        sa.Column('remediation_cost_cad_low', sa.Numeric(10, 2), nullable=True),
        sa.Column('remediation_cost_cad_high', sa.Numeric(10, 2), nullable=True),
        
        # Compliance
        sa.Column('permit_required', sa.Boolean(), default=False),
        sa.Column('testing_required', sa.Boolean(), default=False),
        
        # Temporary measures
        sa.Column('temporary_mitigation', sa.Text(), nullable=True),
        
        # Metadata
        sa.Column('confidence', sa.Float(), default=0.7),
        sa.Column('severity', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_hazard_details_transformation_id', 'hazard_details', ['transformation_id'])
    op.create_index('ix_hazard_details_category', 'hazard_details', ['category'])
    op.create_index('ix_hazard_details_severity', 'hazard_details', ['severity'])
    
    # ========================================================================
    # 5. CREATE COLOR_PALETTE TABLE
    # ========================================================================
    op.create_table(
        'color_palette',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        
        # Color details
        sa.Column('color_name', sa.String(), nullable=False),
        sa.Column('hex_code', sa.String(7), nullable=False),
        sa.Column('pantone_match', sa.String(), nullable=True),
        sa.Column('paint_matches', sa.JSON(), nullable=True),
        sa.Column('percentage_visual_space', sa.Numeric(5, 2), nullable=True),
        sa.Column('surfaces', sa.JSON(), nullable=True),
        sa.Column('undertones', sa.JSON(), nullable=True),
        sa.Column('color_type', sa.String(), nullable=False),  # dominant or accent
        
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_color_palette_transformation_id', 'color_palette', ['transformation_id'])
    
    # ========================================================================
    # 6. CREATE RENOVATION_OPPORTUNITIES TABLE
    # ========================================================================
    op.create_table(
        'renovation_opportunities',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        
        # Project details
        sa.Column('project_name', sa.String(), nullable=False),
        sa.Column('project_type', sa.String(), nullable=False),  # quick_win, medium, major, layout_change
        sa.Column('description', sa.Text(), nullable=False),
        
        # Cost
        sa.Column('estimated_cost_cad_low', sa.Numeric(10, 2), nullable=True),
        sa.Column('estimated_cost_cad_high', sa.Numeric(10, 2), nullable=True),
        sa.Column('estimated_cost_cad_typical', sa.Numeric(10, 2), nullable=True),
        
        # Time
        sa.Column('estimated_time_hours', sa.Numeric(10, 2), nullable=True),
        sa.Column('estimated_time_days', sa.Integer(), nullable=True),
        sa.Column('estimated_time_weeks', sa.Integer(), nullable=True),
        
        # Feasibility
        sa.Column('diy_feasible', sa.Boolean(), default=False),
        sa.Column('professional_required', sa.Boolean(), default=True),
        sa.Column('permits_required', sa.Boolean(), default=False),
        sa.Column('structural_concerns', sa.JSON(), nullable=True),
        
        # Impact
        sa.Column('impact_score', sa.Numeric(3, 2), nullable=True),
        sa.Column('roi_potential', sa.String(), nullable=True),
        sa.Column('priority_rank', sa.Integer(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_renovation_opportunities_transformation_id', 'renovation_opportunities', ['transformation_id'])
    op.create_index('ix_renovation_opportunities_project_type', 'renovation_opportunities', ['project_type'])
    
    # ========================================================================
    # 7. CREATE LIGHTING_FIXTURES TABLE
    # ========================================================================
    op.create_table(
        'lighting_fixtures',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('transformation_id', sa.String(), nullable=False),
        
        # Fixture details
        sa.Column('fixture_id', sa.String(), nullable=False),
        sa.Column('type', sa.String(), nullable=False),
        sa.Column('quantity', sa.Integer(), default=1),
        sa.Column('location', sa.String(), nullable=True),
        sa.Column('bulb_type', sa.String(), nullable=True),
        sa.Column('color_temperature_k', sa.Integer(), nullable=True),
        sa.Column('estimated_lumens', sa.Integer(), nullable=True),
        sa.Column('condition', sa.String(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['transformation_id'], ['transformations.id'], ondelete='CASCADE')
    )
    op.create_index('ix_lighting_fixtures_transformation_id', 'lighting_fixtures', ['transformation_id'])


def downgrade() -> None:
    """Remove enhanced prompts support."""
    
    # Drop all new tables (in reverse order due to foreign keys)
    op.drop_table('lighting_fixtures')
    op.drop_table('renovation_opportunities')
    op.drop_table('color_palette')
    op.drop_table('hazard_details')
    op.drop_table('material_catalog')
    op.drop_table('object_inventory')
    op.drop_table('transformations')
