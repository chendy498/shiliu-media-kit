from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0003_security'
down_revision = '0002_users'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('users', sa.Column('token_version', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('users', sa.Column('email_verified', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column('users', sa.Column('mfa_secret_encrypted', sa.Text(), nullable=True))
    op.add_column('users', sa.Column('mfa_enabled', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column('users', sa.Column('storage_quota_bytes', sa.BigInteger(), nullable=False, server_default=str(5 * 1024**3)))
    op.create_table('audit_logs', sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True), sa.Column('actor_user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True), sa.Column('action', sa.String(100), nullable=False), sa.Column('target', sa.String(255), nullable=True), sa.Column('ip_address', sa.String(64), nullable=True), sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))
    op.create_index('ix_audit_logs_actor_user_id', 'audit_logs', ['actor_user_id'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])

def downgrade():
    op.drop_table('audit_logs')
    for name in ('storage_quota_bytes', 'mfa_enabled', 'mfa_secret_encrypted', 'email_verified', 'token_version'):
        op.drop_column('users', name)
