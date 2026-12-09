from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "parse_tasks" not in inspector.get_table_names():
        op.create_table(
            "parse_tasks",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
            sa.Column("source_url", sa.Text(), nullable=False),
            sa.Column("status", sa.String(length=24), nullable=False, server_default="queued"),
            sa.Column("platform", sa.String(length=80), nullable=True),
            sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
            sa.Column("error", sa.Text(), nullable=True),
            sa.Column("download_status", sa.String(length=24), nullable=False, server_default="not_requested"),
            sa.Column("file_path", sa.Text(), nullable=True),
            sa.Column("file_name", sa.Text(), nullable=True),
            sa.Column("download_error", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )
    else:
        existing = {column["name"] for column in inspector.get_columns("parse_tasks")}
        if "download_status" not in existing:
            op.add_column("parse_tasks", sa.Column("download_status", sa.String(24), nullable=False, server_default="not_requested"))
        if "file_path" not in existing:
            op.add_column("parse_tasks", sa.Column("file_path", sa.Text(), nullable=True))
        if "file_name" not in existing:
            op.add_column("parse_tasks", sa.Column("file_name", sa.Text(), nullable=True))
        if "download_error" not in existing:
            op.add_column("parse_tasks", sa.Column("download_error", sa.Text(), nullable=True))
    indexes = {index["name"] for index in sa.inspect(bind).get_indexes("parse_tasks")}
    if "ix_parse_tasks_status" not in indexes:
        op.create_index("ix_parse_tasks_status", "parse_tasks", ["status"])

def downgrade():
    # Safe downgrade only removes the index and columns added by this revision.
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "parse_tasks" in inspector.get_table_names():
        indexes = {index["name"] for index in inspector.get_indexes("parse_tasks")}
        if "ix_parse_tasks_status" in indexes:
            op.drop_index("ix_parse_tasks_status", table_name="parse_tasks")
        columns = {column["name"] for column in inspector.get_columns("parse_tasks")}
        for name in ("download_error", "file_name", "file_path", "download_status"):
            if name in columns:
                op.drop_column("parse_tasks", name)
