from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_users"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False, server_default="user"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.add_column("parse_tasks", sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key("fk_parse_tasks_user_id_users", "parse_tasks", "users",
                          ["user_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_parse_tasks_user_id", "parse_tasks", ["user_id"])
    op.create_index("ix_parse_tasks_user_created", "parse_tasks", ["user_id", "created_at"])

def downgrade():
    op.drop_index("ix_parse_tasks_user_created", table_name="parse_tasks")
    op.drop_index("ix_parse_tasks_user_id", table_name="parse_tasks")
    op.drop_constraint("fk_parse_tasks_user_id_users", "parse_tasks", type_="foreignkey")
    op.drop_column("parse_tasks", "user_id")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
