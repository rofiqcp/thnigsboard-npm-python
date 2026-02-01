// API endpoints
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
export const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/ws';
export const MQTT_BROKER_URL = import.meta.env.VITE_MQTT_URL || 'ws://localhost:9001';

// Storage keys
export const STORAGE_KEYS = {
  TOKEN: 'iot_access_token',
  REFRESH_TOKEN: 'iot_refresh_token',
  USER: 'iot_user',
  THEME: 'iot_theme',
  SIDEBAR_COLLAPSED: 'iot_sidebar_collapsed',
} as const;

// Pagination defaults
export const DEFAULT_PAGE_SIZE = 10;
export const PAGE_SIZE_OPTIONS = [10, 25, 50, 100];

// Date format constants
export const DATE_FORMATS = {
  DEFAULT: 'MMM d, yyyy HH:mm',
  DATE_ONLY: 'MMM d, yyyy',
  TIME_ONLY: 'HH:mm:ss',
  ISO: "yyyy-MM-dd'T'HH:mm:ss",
  FULL: 'EEEE, MMMM d, yyyy HH:mm:ss',
} as const;

// Telemetry refresh intervals (ms)
export const TELEMETRY_INTERVALS = {
  REALTIME: 1000,
  FAST: 5000,
  NORMAL: 10000,
  SLOW: 30000,
} as const;

// Alarm severity colors
export const ALARM_SEVERITY_COLORS = {
  CRITICAL: '#f44336',
  MAJOR: '#ff9800',
  MINOR: '#ffeb3b',
  WARNING: '#2196f3',
  INDETERMINATE: '#9e9e9e',
} as const;

// Device status colors
export const DEVICE_STATUS_COLORS = {
  ACTIVE: '#4caf50',
  INACTIVE: '#9e9e9e',
  ERROR: '#f44336',
  PROVISIONING: '#ff9800',
} as const;

// Entity types
export const ENTITY_TYPES = {
  DEVICE: 'DEVICE',
  ASSET: 'ASSET',
  CUSTOMER: 'CUSTOMER',
  USER: 'USER',
  DASHBOARD: 'DASHBOARD',
  ALARM: 'ALARM',
  RULE_CHAIN: 'RULE_CHAIN',
  RULE_NODE: 'RULE_NODE',
} as const;

// User roles
export const USER_ROLES = {
  SYS_ADMIN: 'SYS_ADMIN',
  TENANT_ADMIN: 'TENANT_ADMIN',
  CUSTOMER_USER: 'CUSTOMER_USER',
} as const;

// Supported widget types
export const WIDGET_TYPES = [
  { value: 'timeseries', label: 'Time Series Chart', icon: 'ShowChart' },
  { value: 'gauge', label: 'Gauge', icon: 'Speed' },
  { value: 'bar', label: 'Bar Chart', icon: 'BarChart' },
  { value: 'pie', label: 'Pie Chart', icon: 'PieChart' },
  { value: 'table', label: 'Data Table', icon: 'TableChart' },
  { value: 'alarm', label: 'Alarms', icon: 'Warning' },
  { value: 'map', label: 'Map', icon: 'Map' },
  { value: 'card', label: 'Value Card', icon: 'CreditCard' },
] as const;

// Rule node types
export const RULE_NODE_TYPES = [
  { value: 'FILTER', label: 'Filter', color: '#2196f3' },
  { value: 'ENRICHMENT', label: 'Enrichment', color: '#4caf50' },
  { value: 'TRANSFORMATION', label: 'Transformation', color: '#ff9800' },
  { value: 'ACTION', label: 'Action', color: '#f44336' },
  { value: 'EXTERNAL', label: 'External', color: '#9c27b0' },
] as const;

// Transport types
export const TRANSPORT_TYPES = [
  { value: 'MQTT', label: 'MQTT' },
  { value: 'HTTP', label: 'HTTP' },
  { value: 'COAP', label: 'CoAP' },
  { value: 'LWM2M', label: 'LwM2M' },
  { value: 'SNMP', label: 'SNMP' },
] as const;

// Time range presets
export const TIME_RANGE_PRESETS = [
  { value: '15m', label: 'Last 15 minutes' },
  { value: '30m', label: 'Last 30 minutes' },
  { value: '1h', label: 'Last 1 hour' },
  { value: '3h', label: 'Last 3 hours' },
  { value: '6h', label: 'Last 6 hours' },
  { value: '12h', label: 'Last 12 hours' },
  { value: '1d', label: 'Last 24 hours' },
  { value: '7d', label: 'Last 7 days' },
  { value: '30d', label: 'Last 30 days' },
] as const;
