"""schedule stage (SPEC-013)

Revision ID: c3d1e5a7b913
Revises: a806a60a6c1b
Create Date: 2026-12-07 10:00:00

"""
from typing import Sequence, Union

from alembic import op

revision: str = 'c3d1e5a7b913'
down_revision: Union[str, Sequence[str], None] = 'a806a60a6c1b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

OLD = "'intake', 'coverage', 'evidence', 'policy_match', 'prepare', 'human_review', 'submit', 'follow_up', 'closed'"
NEW = "'intake', 'coverage', 'evidence', 'policy_match', 'prepare', 'human_review', 'submit', 'follow_up', 'schedule', 'closed'"


def upgrade() -> None:
    op.drop_constraint('ck_cases_stage', 'cases', type_='check')
    op.create_check_constraint('ck_cases_stage', 'cases', f"stage IN ({NEW})")


def downgrade() -> None:
    op.drop_constraint('ck_cases_stage', 'cases', type_='check')
    op.create_check_constraint('ck_cases_stage', 'cases', f"stage IN ({OLD})")
