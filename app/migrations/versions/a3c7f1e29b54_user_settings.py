"""user settings: unique username, message chat and date

Revision ID: a3c7f1e29b54
Revises: be0310babba3
Create Date: 2026-12-08 21:30:12.418530

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a3c7f1e29b54'
down_revision = 'be0310babba3'
branch_labels = None
depends_on = None


def upgrade():
    # Прибираємо тимчасові таблиці, які могли залишитися після невдалих міграцій
    op.execute('DROP TABLE IF EXISTS _alembic_tmp_message')
    op.execute('DROP TABLE IF EXISTS _alembic_tmp_user')

    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_user_username', ['username'])

    with op.batch_alter_table('message', schema=None) as batch_op:
        batch_op.add_column(sa.Column('chat_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True))
        batch_op.create_foreign_key('fk_message_chat_id', 'chat', ['chat_id'], ['id'])


def downgrade():
    with op.batch_alter_table('message', schema=None) as batch_op:
        batch_op.drop_constraint('fk_message_chat_id', type_='foreignkey')
        batch_op.drop_column('created_at')
        batch_op.drop_column('chat_id')

    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.drop_constraint('uq_user_username', type_='unique')
