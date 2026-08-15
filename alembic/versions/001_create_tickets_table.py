"""Create tickets table

Revision ID: 001_create_tickets
Revises: 
Create Date: 2026-08-11 14:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '001_create_tickets'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table(
        'tickets',
        sa.Column('ticket_id', sa.String(length=64), nullable=False, primary_key=True),
        sa.Column('session_id', sa.String(length=128), nullable=False),
        sa.Column('created_at', sa.String(length=64), nullable=False),
        sa.Column('updated_at', sa.String(length=64), nullable=False),
        sa.Column('customer_query', sa.Text(), nullable=False),
        sa.Column('primary_intent', sa.String(length=64), nullable=False),
        sa.Column('matched_intents', sa.JSON(), nullable=False),
        sa.Column('sentiment', sa.String(length=32), nullable=False),
        sa.Column('urgency', sa.String(length=32), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=False),
        sa.Column('retrieved_doc_ids', sa.JSON(), nullable=False),
        sa.Column('retrieved_doc_titles', sa.JSON(), nullable=False),
        sa.Column('ai_suggested_response', sa.Text(), nullable=False),
        sa.Column('escalate', sa.Boolean(), nullable=False, default=False),
        sa.Column('priority', sa.String(length=32), nullable=False, default='low'),
        sa.Column('escalation_reason', sa.Text(), nullable=True),
        sa.Column('assigned_team', sa.String(length=64), nullable=False, default='General Customer Care'),
        sa.Column('status', sa.String(length=32), nullable=False, default='open'),
        sa.Column('agent_notes', sa.Text(), nullable=True),
        sa.Column('assigned_agent', sa.String(length=64), nullable=True),
    )
    op.create_index('ix_tickets_ticket_id', 'tickets', ['ticket_id'], unique=True)
    op.create_index('ix_tickets_session_id', 'tickets', ['session_id'], unique=False)
    op.create_index('ix_tickets_primary_intent', 'tickets', ['primary_intent'], unique=False)
    op.create_index('ix_tickets_escalate', 'tickets', ['escalate'], unique=False)
    op.create_index('ix_tickets_priority', 'tickets', ['priority'], unique=False)
    op.create_index('ix_tickets_assigned_team', 'tickets', ['assigned_team'], unique=False)
    op.create_index('ix_tickets_status', 'tickets', ['status'], unique=False)

def downgrade() -> None:
    op.drop_index('ix_tickets_status', table_name='tickets')
    op.drop_index('ix_tickets_assigned_team', table_name='tickets')
    op.drop_index('ix_tickets_priority', table_name='tickets')
    op.drop_index('ix_tickets_escalate', table_name='tickets')
    op.drop_index('ix_tickets_primary_intent', table_name='tickets')
    op.drop_index('ix_tickets_session_id', table_name='tickets')
    op.drop_index('ix_tickets_ticket_id', table_name='tickets')
    op.drop_table('tickets')
