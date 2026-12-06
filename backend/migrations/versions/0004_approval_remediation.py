"""Add approval and remediation audit state."""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0004_approval_remediation"
down_revision: Union[str, None] = "0003_knowledge_vectors"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("incidents", sa.Column("approval_status", sa.String(20), nullable=False, server_default="not_requested"))
    op.add_column("incidents", sa.Column("remediation_status", sa.String(20), nullable=False, server_default="not_started"))
    op.add_column("incidents", sa.Column("verification", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("incidents", "verification")
    op.drop_column("incidents", "remediation_status")
    op.drop_column("incidents", "approval_status")
