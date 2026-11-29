"""Manual process readings for each configured line."""
from alembic import op
import sqlalchemy as sa
revision = '20261129_line_process'
down_revision = '20261126_plant_measurements'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('line_process_readings',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('line_id', sa.Integer(), sa.ForeignKey('lines.id'), nullable=False),
        sa.Column('aluminium_grade', sa.String(80)), sa.Column('uts_mpa', sa.Float()),
        sa.Column('emulsion_pct', sa.Float()), sa.Column('emulsion_temp_c', sa.Float()),
        sa.Column('stand_oil_level', sa.String(80)), sa.Column('stand_oil_grade', sa.String(120)),
        sa.Column('recorded_by', sa.String(100), nullable=False), sa.Column('recorded_at', sa.DateTime(), nullable=False))
    op.create_index('ix_line_process_latest', 'line_process_readings', ['line_id', 'id'])


def downgrade():
    raise RuntimeError('Manual process history is retained. Use a reviewed backup for rollback.')
