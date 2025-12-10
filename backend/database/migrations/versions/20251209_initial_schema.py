"""Initial schema - users, guides, transactions, activity, project_sessions

Revision ID: 001_initial
Revises: 
Create Date: 2025-12-09 12:00:00.000000

This migration creates all the core tables for the HomeView AI platform:
- users: User accounts and authentication
- guides: Saved DIY guides (user-centric, for billing/history)
- transactions: Billing and usage tracking
- activity: User activity analytics
- project_sessions: Session-based DIY projects with conversation history

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all initial tables."""
    
    # -------------------------------------------------------------------------
    # 1. Users table (authentication and account management)
    # -------------------------------------------------------------------------
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=True, default=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        
        # Usage limits and billing
        sa.Column('monthly_budget', sa.Float(), nullable=True, default=10.0),
        sa.Column('current_month_usage', sa.Float(), nullable=True, default=0.0),
        sa.Column('total_guides_generated', sa.Integer(), nullable=True, default=0),
        sa.Column('last_reset_date', sa.DateTime(), nullable=True),
        
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    
    # -------------------------------------------------------------------------
    # 2. Guides table (user-saved guides for billing and history)
    # -------------------------------------------------------------------------
    op.create_table(
        'guides',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('project_type', sa.String(length=64), nullable=True),
        sa.Column('guide_json', sa.Text(), nullable=True),
        sa.Column('cost', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_guides_id', 'guides', ['id'])
    op.create_index('ix_guides_user_id', 'guides', ['user_id'])
    
    # -------------------------------------------------------------------------
    # 3. Transactions table (billing events)
    # -------------------------------------------------------------------------
    op.create_table(
        'transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('amount', sa.Float(), nullable=True),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('transaction_type', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_transactions_id', 'transactions', ['id'])
    op.create_index('ix_transactions_user_id', 'transactions', ['user_id'])
    
    # -------------------------------------------------------------------------
    # 4. Activity table (user activity analytics)
    # -------------------------------------------------------------------------
    op.create_table(
        'activities',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('action_type', sa.String(), nullable=True),
        sa.Column('extra_data', sa.JSON(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.Column('session_id', sa.String(), nullable=True),
        sa.Column('ip_address', sa.String(), nullable=True),
        sa.Column('user_agent', sa.String(), nullable=True),

        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_action_type', 'activities', ['action_type'], unique=False)
    op.create_index('idx_user_timestamp', 'activities', ['user_id', 'timestamp'], unique=False)
    op.create_index('ix_activities_id', 'activities', ['id'], unique=False)
    op.create_index('ix_activities_user_id', 'activities', ['user_id'], unique=False)
    op.create_index('ix_activities_timestamp', 'activities', ['timestamp'], unique=False)
    op.create_index('ix_activities_action_type', 'activities', ['action_type'], unique=False)
    
    # -------------------------------------------------------------------------
    # 5. Project Sessions table (session-based DIY projects)
    # -------------------------------------------------------------------------
    op.create_table(
        'project_sessions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.String(length=64), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('project_name', sa.String(length=255), nullable=True, default='New Project'),
        sa.Column('project_type', sa.String(length=64), nullable=True, default='general'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        
        # JSON columns for flexible storage (JSONB on Postgres, TEXT on SQLite)
        sa.Column('messages', sa.JSON(), nullable=True),
        sa.Column('state', sa.JSON(), nullable=True),
        sa.Column('dimensions', sa.JSON(), nullable=True),
        sa.Column('guide_data', sa.JSON(), nullable=True),
        sa.Column('reference_images', sa.JSON(), nullable=True),
        
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_project_sessions_id', 'project_sessions', ['id'])
    op.create_index('ix_project_sessions_session_id', 'project_sessions', ['session_id'], unique=True)
    op.create_index('ix_project_sessions_user_id', 'project_sessions', ['user_id'])


def downgrade() -> None:
    """Drop all tables in reverse order."""
    
    op.drop_index('ix_project_sessions_user_id', table_name='project_sessions')
    op.drop_index('ix_project_sessions_session_id', table_name='project_sessions')
    op.drop_index('ix_project_sessions_id', table_name='project_sessions')
    op.drop_table('project_sessions')
    
    op.drop_index('ix_activities_action_type', table_name='activities')
    op.drop_index('ix_activities_timestamp', table_name='activities')
    op.drop_index('ix_activities_user_id', table_name='activities')
    op.drop_index('ix_activities_id', table_name='activities')
    op.drop_index('idx_user_timestamp', table_name='activities')
    op.drop_index('idx_action_type', table_name='activities')
    op.drop_table('activities')
    
    op.drop_index('ix_transactions_user_id', table_name='transactions')
    op.drop_index('ix_transactions_id', table_name='transactions')
    op.drop_table('transactions')
    
    op.drop_index('ix_guides_user_id', table_name='guides')
    op.drop_index('ix_guides_id', table_name='guides')
    op.drop_table('guides')
    
    op.drop_index('ix_users_email', table_name='users')
    op.drop_index('ix_users_id', table_name='users')
    op.drop_table('users')

