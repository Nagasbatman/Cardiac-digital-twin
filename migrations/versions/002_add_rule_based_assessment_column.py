"""Add rule_based_assessment column and nullable probability to pulse.risk_assessments.

Revision ID: 002_rule_based_assessment
Revises: 001_pulse_schema_tables
Create Date: 2026-11-19

Changes:
- Add nullable JSONB column `rule_based_assessment` to `pulse.risk_assessments`.
- Alter `risk_probability` and `positive` to be nullable in `pulse.risk_assessments`
  to cleanly support anomaly-review cases without storing fabricated zero-risk values.
- Update check constraint `ck_risk_assessments_risk_probability` to allow NULL.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_rule_based_assessment'
down_revision: Union[str, None] = '001_pulse_schema_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add nullable JSONB column for rule-based clinical assessment
    op.add_column(
        'risk_assessments',
        sa.Column('rule_based_assessment', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        schema='pulse'
    )

    # 2. Allow NULL for risk_probability and positive to support anomaly-review cases
    op.alter_column(
        'risk_assessments',
        'risk_probability',
        existing_type=sa.Float(),
        nullable=True,
        schema='pulse'
    )
    op.alter_column(
        'risk_assessments',
        'positive',
        existing_type=sa.Boolean(),
        nullable=True,
        schema='pulse'
    )

    # 3. Update check constraint to explicitly allow NULL probability
    op.drop_constraint('ck_risk_assessments_risk_probability', 'risk_assessments', schema='pulse', type_='check')
    op.create_check_constraint(
        'ck_risk_assessments_risk_probability',
        'risk_assessments',
        'risk_probability IS NULL OR (risk_probability >= 0.0 AND risk_probability <= 1.0)',
        schema='pulse'
    )


def downgrade() -> None:
    # 1. Restore original probability check constraint
    op.drop_constraint('ck_risk_assessments_risk_probability', 'risk_assessments', schema='pulse', type_='check')
    op.create_check_constraint(
        'ck_risk_assessments_risk_probability',
        'risk_assessments',
        'risk_probability >= 0.0 AND risk_probability <= 1.0',
        schema='pulse'
    )

    # 2. Drop only the rule_based_assessment column (leaving risk_probability and positive nullable to protect existing rows)
    op.drop_column('risk_assessments', 'rule_based_assessment', schema='pulse')

