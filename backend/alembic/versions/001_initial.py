"""Initial migration

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('first_name', sa.String(100), nullable=True),
        sa.Column('last_name', sa.String(100), nullable=True),
        sa.Column('phone', sa.String(50), nullable=True),
        sa.Column('role', sa.String(50), nullable=False, server_default='CUSTOMER_USER'),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_customer_id', 'users', ['customer_id'])

    # Create customers table
    op.create_table(
        'customers',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('phone', sa.String(50), nullable=True),
        sa.Column('country', sa.String(100), nullable=True),
        sa.Column('state', sa.String(100), nullable=True),
        sa.Column('city', sa.String(100), nullable=True),
        sa.Column('address', sa.String(500), nullable=True),
        sa.Column('zip', sa.String(20), nullable=True),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_customers_title', 'customers', ['title'])

    # Create devices table
    op.create_table(
        'devices',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('type', sa.String(50), nullable=False, server_default='DEVICE'),
        sa.Column('label', sa.String(255), nullable=True),
        sa.Column('device_profile_type', sa.String(100), nullable=True),
        sa.Column('transport_type', sa.String(50), nullable=False, server_default='MQTT'),
        sa.Column('access_token', sa.String(255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_gateway', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('device_data', postgresql.JSONB(), nullable=True),
        sa.Column('firmware_info', postgresql.JSONB(), nullable=True),
        sa.Column('software_info', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ondelete='SET NULL'),
    )
    op.create_index('ix_devices_name', 'devices', ['name'])
    op.create_index('ix_devices_access_token', 'devices', ['access_token'], unique=True)
    op.create_index('ix_devices_customer_id', 'devices', ['customer_id'])

    # Create assets table
    op.create_table(
        'assets',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('type', sa.String(100), nullable=False, server_default='DEFAULT'),
        sa.Column('label', sa.String(255), nullable=True),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ondelete='SET NULL'),
    )
    op.create_index('ix_assets_name', 'assets', ['name'])
    op.create_index('ix_assets_customer_id', 'assets', ['customer_id'])

    # Create alarms table
    op.create_table(
        'alarms',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('type', sa.String(255), nullable=False),
        sa.Column('originator_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('originator_type', sa.String(50), nullable=False),
        sa.Column('severity', sa.String(50), nullable=False, server_default='WARNING'),
        sa.Column('status', sa.String(50), nullable=False, server_default='ACTIVE_UNACK'),
        sa.Column('start_ts', sa.BigInteger(), nullable=False),
        sa.Column('end_ts', sa.BigInteger(), nullable=True),
        sa.Column('ack_ts', sa.BigInteger(), nullable=True),
        sa.Column('clear_ts', sa.BigInteger(), nullable=True),
        sa.Column('details', postgresql.JSONB(), nullable=True),
        sa.Column('propagate', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('propagate_to_owner', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('propagate_to_tenant', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_alarms_originator', 'alarms', ['originator_id', 'originator_type'])
    op.create_index('ix_alarms_status', 'alarms', ['status'])
    op.create_index('ix_alarms_severity', 'alarms', ['severity'])

    # Create dashboards table
    op.create_table(
        'dashboards',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('configuration', postgresql.JSONB(), nullable=True),
        sa.Column('image', sa.Text(), nullable=True),
        sa.Column('mobile_hide', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('mobile_order', sa.Integer(), nullable=True),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ondelete='SET NULL'),
    )
    op.create_index('ix_dashboards_title', 'dashboards', ['title'])
    op.create_index('ix_dashboards_customer_id', 'dashboards', ['customer_id'])

    # Create rule_chains table
    op.create_table(
        'rule_chains',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('type', sa.String(50), nullable=False, server_default='CORE'),
        sa.Column('is_root', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('is_debug', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('first_rule_node_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('configuration', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_rule_chains_name', 'rule_chains', ['name'])
    op.create_index('ix_rule_chains_is_root', 'rule_chains', ['is_root'])

    # Create rule_nodes table
    op.create_table(
        'rule_nodes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('rule_chain_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('type', sa.String(100), nullable=False),
        sa.Column('configuration', postgresql.JSONB(), nullable=True),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('debug_mode', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['rule_chain_id'], ['rule_chains.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_rule_nodes_rule_chain_id', 'rule_nodes', ['rule_chain_id'])

    # Create relations table
    op.create_table(
        'relations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('from_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('from_type', sa.String(50), nullable=False),
        sa.Column('to_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('to_type', sa.String(50), nullable=False),
        sa.Column('relation_type', sa.String(100), nullable=False),
        sa.Column('type_group', sa.String(100), nullable=True),
        sa.Column('additional_info', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_relations_from', 'relations', ['from_id', 'from_type'])
    op.create_index('ix_relations_to', 'relations', ['to_id', 'to_type'])
    op.create_unique_constraint(
        'uq_relations_from_to_type',
        'relations',
        ['from_id', 'from_type', 'to_id', 'to_type', 'relation_type']
    )

    # Create attributes table
    op.create_table(
        'attributes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entity_type', sa.String(50), nullable=False),
        sa.Column('attribute_type', sa.String(50), nullable=False),
        sa.Column('attribute_key', sa.String(255), nullable=False),
        sa.Column('bool_v', sa.Boolean(), nullable=True),
        sa.Column('str_v', sa.Text(), nullable=True),
        sa.Column('long_v', sa.BigInteger(), nullable=True),
        sa.Column('dbl_v', sa.Float(), nullable=True),
        sa.Column('json_v', postgresql.JSONB(), nullable=True),
        sa.Column('last_update_ts', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_attributes_entity', 'attributes', ['entity_id', 'entity_type'])
    op.create_unique_constraint(
        'uq_attributes_entity_key',
        'attributes',
        ['entity_id', 'entity_type', 'attribute_type', 'attribute_key']
    )

    # Create telemetry table (for TimescaleDB hypertable)
    op.create_table(
        'telemetry',
        sa.Column('ts', sa.DateTime(timezone=True), nullable=False),
        sa.Column('entity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entity_type', sa.String(50), nullable=False),
        sa.Column('key', sa.String(255), nullable=False),
        sa.Column('bool_v', sa.Boolean(), nullable=True),
        sa.Column('str_v', sa.Text(), nullable=True),
        sa.Column('long_v', sa.BigInteger(), nullable=True),
        sa.Column('dbl_v', sa.Float(), nullable=True),
        sa.Column('json_v', postgresql.JSONB(), nullable=True),
        sa.PrimaryKeyConstraint('ts', 'entity_id', 'key'),
    )
    op.create_index('ix_telemetry_entity', 'telemetry', ['entity_id', 'entity_type'])
    op.create_index('ix_telemetry_ts', 'telemetry', ['ts'])

    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entity_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('entity_type', sa.String(50), nullable=True),
        sa.Column('entity_name', sa.String(255), nullable=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('user_name', sa.String(255), nullable=True),
        sa.Column('action_type', sa.String(50), nullable=False),
        sa.Column('action_data', postgresql.JSONB(), nullable=True),
        sa.Column('action_status', sa.String(50), nullable=False),
        sa.Column('action_failure_details', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_id', 'entity_type'])
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])

    # Add foreign key from users to customers
    op.create_foreign_key(
        'fk_users_customer_id',
        'users', 'customers',
        ['customer_id'], ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    op.drop_constraint('fk_users_customer_id', 'users', type_='foreignkey')
    op.drop_table('audit_logs')
    op.drop_table('telemetry')
    op.drop_table('attributes')
    op.drop_table('relations')
    op.drop_table('rule_nodes')
    op.drop_table('rule_chains')
    op.drop_table('dashboards')
    op.drop_table('alarms')
    op.drop_table('assets')
    op.drop_table('devices')
    op.drop_table('users')
    op.drop_table('customers')
