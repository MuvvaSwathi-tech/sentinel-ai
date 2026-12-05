"""Add detection and investigation fields to incidents."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_incident_investigation"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("incidents", sa.Column("event_ids", sa.JSON(), nullable=False, server_default="[]"))
    op.add_column("incidents", sa.Column("detection_reason", sa.Text(), nullable=True))
    op.add_column("incidents", sa.Column("investigation", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("incidents", "investigation")
    op.drop_column("incidents", "detection_reason")
    op.drop_column("incidents", "event_ids")
