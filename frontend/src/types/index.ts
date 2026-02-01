// Base types
export interface BaseEntity {
  id: string;
  created_at: string;
  updated_at: string;
}

export interface PageData<T> {
  data: T[];
  total_pages: number;
  total_elements: number;
  has_next: boolean;
}

// Auth types
export interface LoginRequest {
  email: string;
  password: string;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthResponse extends Token {
  user: User;
}

// User types
export type Authority = 'SYS_ADMIN' | 'TENANT_ADMIN' | 'CUSTOMER_USER';

export interface User extends BaseEntity {
  email: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
  authority: Authority;
  tenant_id?: string;
  customer_id?: string;
  additional_info?: Record<string, any>;
}

export interface UserCreate {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
  authority: Authority;
  tenant_id?: string;
  customer_id?: string;
}

export interface UserUpdate {
  first_name?: string;
  last_name?: string;
  phone?: string;
  additional_info?: Record<string, any>;
}

// Tenant types
export interface Tenant extends BaseEntity {
  title: string;
  region?: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
  additional_info?: Record<string, any>;
}

export interface TenantCreate {
  title: string;
  region?: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
}

export interface TenantUpdate {
  title?: string;
  region?: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
  additional_info?: Record<string, any>;
}

// Customer types
export interface Customer extends BaseEntity {
  title: string;
  tenant_id: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
  additional_info?: Record<string, any>;
}

export interface CustomerCreate {
  title: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
}

export interface CustomerUpdate {
  title?: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
  additional_info?: Record<string, any>;
}

// Device types
export interface Device extends BaseEntity {
  name: string;
  device_type: string;
  label?: string;
  tenant_id: string;
  customer_id?: string;
  is_gateway: boolean;
  additional_info?: Record<string, any>;
}

export interface DeviceCreate {
  name: string;
  device_type: string;
  label?: string;
  is_gateway?: boolean;
  additional_info?: Record<string, any>;
}

export interface DeviceUpdate {
  name?: string;
  device_type?: string;
  label?: string;
  is_gateway?: boolean;
  additional_info?: Record<string, any>;
}

export interface DeviceCredentials {
  id: string;
  device_id: string;
  credentials_type: 'ACCESS_TOKEN' | 'X509_CERTIFICATE' | 'MQTT_BASIC';
  credentials_id: string;
  credentials_value?: string;
}

// Asset types
export interface Asset extends BaseEntity {
  name: string;
  asset_type: string;
  label?: string;
  tenant_id: string;
  customer_id?: string;
  additional_info?: Record<string, any>;
}

export interface AssetCreate {
  name: string;
  asset_type: string;
  label?: string;
  additional_info?: Record<string, any>;
}

export interface AssetUpdate {
  name?: string;
  asset_type?: string;
  label?: string;
  additional_info?: Record<string, any>;
}

// Alarm types
export type AlarmSeverity = 'CRITICAL' | 'MAJOR' | 'MINOR' | 'WARNING' | 'INDETERMINATE';
export type AlarmStatus = 'ACTIVE_UNACK' | 'ACTIVE_ACK' | 'CLEARED_UNACK' | 'CLEARED_ACK';

export interface Alarm extends BaseEntity {
  alarm_type: string;
  originator_id: string;
  originator_type: string;
  severity: AlarmSeverity;
  status: AlarmStatus;
  start_time: string;
  end_time?: string;
  ack_time?: string;
  clear_time?: string;
  details?: Record<string, any>;
  propagate: boolean;
  tenant_id: string;
  customer_id?: string;
}

// Dashboard types
export interface Dashboard extends BaseEntity {
  title: string;
  tenant_id: string;
  configuration?: DashboardConfiguration;
  assigned_customers?: string[];
}

export interface DashboardConfiguration {
  widgets?: Widget[];
  states?: Record<string, any>;
  settings?: Record<string, any>;
}

export interface Widget {
  id: string;
  type: string;
  title: string;
  config: WidgetConfig;
  layout?: WidgetLayout;
}

export interface WidgetConfig {
  datasources?: DataSource[];
  settings?: Record<string, any>;
  actions?: Record<string, any>;
}

export interface DataSource {
  type: string;
  entity_type?: string;
  entity_id?: string;
  dataKeys?: DataKey[];
}

export interface DataKey {
  name: string;
  type: string;
  label?: string;
  color?: string;
  settings?: Record<string, any>;
}

export interface WidgetLayout {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface DashboardCreate {
  title: string;
  configuration?: DashboardConfiguration;
}

export interface DashboardUpdate {
  title?: string;
  configuration?: DashboardConfiguration;
}

// Rule Chain types
export interface RuleChain extends BaseEntity {
  name: string;
  tenant_id: string;
  is_root: boolean;
  is_debug_mode: boolean;
  configuration?: Record<string, any>;
  first_rule_node_id?: string;
  nodes?: RuleNode[];
  connections?: RuleNodeConnection[];
}

export interface RuleNode {
  id: string;
  rule_chain_id: string;
  node_type: string;
  name: string;
  configuration?: Record<string, any>;
  additional_info?: Record<string, any>;
}

export interface RuleNodeConnection {
  id: string;
  rule_chain_id: string;
  from_node_id: string;
  to_node_id: string;
  relation_type: string;
}

export interface RuleChainCreate {
  name: string;
  is_debug_mode?: boolean;
  configuration?: Record<string, any>;
}

export interface RuleChainUpdate {
  name?: string;
  is_debug_mode?: boolean;
  configuration?: Record<string, any>;
}

// Telemetry types
export interface TelemetryEntry {
  ts: number;
  value: any;
}

export interface Telemetry {
  [key: string]: TelemetryEntry[];
}

export interface AttributeEntry {
  key: string;
  value: any;
  last_update_ts?: number;
}

// Entity Relation types
export interface EntityRelation {
  id: string;
  from_id: string;
  from_type: string;
  to_id: string;
  to_type: string;
  relation_type: string;
  relation_type_group: string;
  additional_info?: Record<string, any>;
}
