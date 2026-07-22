"""add_phone_and_uploaded_videos

Revision ID: 321653b1c0d0
Revises: fc34583ad455
"""
from alembic import op
import sqlalchemy as sa

revision = '321653b1c0d0'
down_revision = 'fc34583ad455'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phone', sa.String(length=20), nullable=True))
    op.create_table(
        'uploaded_videos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('exercise_id', sa.Integer(), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['exercise_id'], ['exercises.id'], ),
        sa.ForeignKeyConstraint(['session_id'], ['exercise_sessions.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_uploaded_videos_id'), 'uploaded_videos', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_uploaded_videos_id'), table_name='uploaded_videos')
    op.drop_table('uploaded_videos')
    op.drop_column('users', 'phone')