"""Account-scoped provider audit and ledger history. Existing records remain untouched."""
from alembic import op
import sqlalchemy as sa
revision="0011"
down_revision="0010"
branch_labels=None
depends_on=None

def upgrade():
    op.create_table("provider_sync_events",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("account_id",sa.Integer(),sa.ForeignKey("accounts.id",ondelete="CASCADE"),nullable=False),
        sa.Column("action",sa.String(30),nullable=False),
        sa.Column("message",sa.Text(),nullable=False),
        sa.Column("imported",sa.Integer(),nullable=False),
        sa.Column("created_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_provider_sync_events_account_id","provider_sync_events",["account_id"])
    op.create_table("provider_ledgers",
        sa.Column("account_id",sa.Integer(),sa.ForeignKey("accounts.id",ondelete="CASCADE"),primary_key=True),
        sa.Column("external_id",sa.String(64),primary_key=True),
        sa.Column("payload",sa.Text(),nullable=False))

def downgrade():
    op.drop_table("provider_ledgers")
    op.drop_table("provider_sync_events")
