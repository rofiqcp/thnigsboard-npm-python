import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';
import { store } from '../store';
import { setToken } from '../store/slices/authSlice';
import {
  LoginRequest,
  AuthResponse,
  Token,
  User,
  Device,
  DeviceCreate,
  DeviceUpdate,
  DeviceCredentials,
  Asset,
  AssetCreate,
  AssetUpdate,
  Customer,
  CustomerCreate,
  CustomerUpdate,
  Alarm,
  AlarmSeverity,
  AlarmStatus,
  Dashboard,
  DashboardCreate,
  DashboardUpdate,
  RuleChain,
  RuleChainCreate,
  RuleChainUpdate,
  Telemetry,
  AttributeEntry,
  PageData,
  UserCreate,
  UserUpdate,
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api/v1';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const state = store.getState();
    const token = state.auth.token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const state = store.getState();
        const refreshToken = state.auth.refreshToken;

        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/auth/token`, {
            refresh_token: refreshToken,
          });

          const { access_token } = response.data;
          store.dispatch(setToken(access_token));

          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Redirect to login
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Auth service
export const authService = {
  login: async (credentials: LoginRequest): Promise<AuthResponse> => {
    const response = await api.post('/auth/login', credentials);
    return response.data;
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
  },

  refreshToken: async (refreshToken: string): Promise<Token> => {
    const response = await api.post('/auth/token', { refresh_token: refreshToken });
    return response.data;
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get('/auth/user');
    return response.data;
  },

  changePassword: async (currentPassword: string, newPassword: string): Promise<void> => {
    await api.post('/auth/changePassword', {
      current_password: currentPassword,
      new_password: newPassword,
    });
  },
};

// Device service
export const deviceService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
    deviceType?: string;
  }): Promise<PageData<Device>> => {
    const response = await api.get('/devices', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
        device_type: params?.deviceType,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<Device> => {
    const response = await api.get(`/devices/${id}`);
    return response.data;
  },

  create: async (device: DeviceCreate): Promise<Device> => {
    const response = await api.post('/devices', device);
    return response.data;
  },

  update: async (id: string, device: DeviceUpdate): Promise<Device> => {
    const response = await api.put(`/devices/${id}`, device);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/devices/${id}`);
  },

  getCredentials: async (id: string): Promise<DeviceCredentials> => {
    const response = await api.get(`/devices/${id}/credentials`);
    return response.data;
  },

  updateCredentials: async (
    id: string,
    credentials: Partial<DeviceCredentials>
  ): Promise<DeviceCredentials> => {
    const response = await api.post(`/devices/${id}/credentials`, credentials);
    return response.data;
  },

  assignToCustomer: async (deviceId: string, customerId: string): Promise<Device> => {
    const response = await api.post(`/devices/${deviceId}/customer/${customerId}`);
    return response.data;
  },

  unassignFromCustomer: async (deviceId: string): Promise<Device> => {
    const response = await api.delete(`/devices/${deviceId}/customer`);
    return response.data;
  },
};

// Asset service
export const assetService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
    assetType?: string;
  }): Promise<PageData<Asset>> => {
    const response = await api.get('/assets', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
        asset_type: params?.assetType,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<Asset> => {
    const response = await api.get(`/assets/${id}`);
    return response.data;
  },

  create: async (asset: AssetCreate): Promise<Asset> => {
    const response = await api.post('/assets', asset);
    return response.data;
  },

  update: async (id: string, asset: AssetUpdate): Promise<Asset> => {
    const response = await api.put(`/assets/${id}`, asset);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/assets/${id}`);
  },

  assignToCustomer: async (assetId: string, customerId: string): Promise<Asset> => {
    const response = await api.post(`/assets/${assetId}/customer/${customerId}`);
    return response.data;
  },

  unassignFromCustomer: async (assetId: string): Promise<Asset> => {
    const response = await api.delete(`/assets/${assetId}/customer`);
    return response.data;
  },
};

// Customer service
export const customerService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
  }): Promise<PageData<Customer>> => {
    const response = await api.get('/customers', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<Customer> => {
    const response = await api.get(`/customers/${id}`);
    return response.data;
  },

  create: async (customer: CustomerCreate): Promise<Customer> => {
    const response = await api.post('/customers', customer);
    return response.data;
  },

  update: async (id: string, customer: CustomerUpdate): Promise<Customer> => {
    const response = await api.put(`/customers/${id}`, customer);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/customers/${id}`);
  },
};

// Alarm service
export const alarmService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    statusList?: AlarmStatus[];
    severityList?: AlarmSeverity[];
  }): Promise<PageData<Alarm>> => {
    const response = await api.get('/alarms', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        status_list: params?.statusList,
        severity_list: params?.severityList,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<Alarm> => {
    const response = await api.get(`/alarms/${id}`);
    return response.data;
  },

  acknowledge: async (id: string): Promise<Alarm> => {
    const response = await api.post(`/alarms/${id}/ack`);
    return response.data;
  },

  clear: async (id: string): Promise<Alarm> => {
    const response = await api.post(`/alarms/${id}/clear`);
    return response.data;
  },

  getActiveCounts: async (): Promise<Record<AlarmSeverity, number>> => {
    const response = await api.get('/alarms/count/active');
    return response.data;
  },
};

// Dashboard service
export const dashboardService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
  }): Promise<PageData<Dashboard>> => {
    const response = await api.get('/dashboards', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<Dashboard> => {
    const response = await api.get(`/dashboards/${id}`);
    return response.data;
  },

  create: async (dashboard: DashboardCreate): Promise<Dashboard> => {
    const response = await api.post('/dashboards', dashboard);
    return response.data;
  },

  update: async (id: string, dashboard: DashboardUpdate): Promise<Dashboard> => {
    const response = await api.put(`/dashboards/${id}`, dashboard);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/dashboards/${id}`);
  },

  assignToCustomer: async (dashboardId: string, customerId: string): Promise<Dashboard> => {
    const response = await api.post(`/dashboards/${dashboardId}/customer/${customerId}`);
    return response.data;
  },

  unassignFromCustomer: async (dashboardId: string, customerId: string): Promise<Dashboard> => {
    const response = await api.delete(`/dashboards/${dashboardId}/customer/${customerId}`);
    return response.data;
  },
};

// Rule chain service
export const ruleChainService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
  }): Promise<PageData<RuleChain>> => {
    const response = await api.get('/ruleChains', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<RuleChain> => {
    const response = await api.get(`/ruleChains/${id}`);
    return response.data;
  },

  create: async (ruleChain: RuleChainCreate): Promise<RuleChain> => {
    const response = await api.post('/ruleChains', ruleChain);
    return response.data;
  },

  update: async (id: string, ruleChain: RuleChainUpdate): Promise<RuleChain> => {
    const response = await api.put(`/ruleChains/${id}`, ruleChain);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/ruleChains/${id}`);
  },

  setRoot: async (id: string): Promise<RuleChain> => {
    const response = await api.post(`/ruleChains/${id}/root`);
    return response.data;
  },
};

// Telemetry service
export const telemetryService = {
  getTimeseries: async (
    entityType: string,
    entityId: string,
    keys: string[],
    startTs?: number,
    endTs?: number,
    limit?: number
  ): Promise<Telemetry> => {
    const response = await api.get(`/plugins/telemetry/${entityType}/${entityId}/values/timeseries`, {
      params: {
        keys: keys.join(','),
        start_ts: startTs,
        end_ts: endTs,
        limit: limit || 100,
      },
    });
    return response.data;
  },

  getLatest: async (entityType: string, entityId: string, keys?: string[]): Promise<Telemetry> => {
    const response = await api.get(
      `/plugins/telemetry/${entityType}/${entityId}/values/attributes/latest`,
      {
        params: keys ? { keys: keys.join(',') } : undefined,
      }
    );
    return response.data;
  },

  getAttributes: async (
    entityType: string,
    entityId: string,
    keys?: string[],
    scope?: string
  ): Promise<AttributeEntry[]> => {
    const response = await api.get(`/plugins/telemetry/${entityType}/${entityId}/values/attributes`, {
      params: {
        keys: keys?.join(','),
        scope,
      },
    });
    return response.data;
  },

  saveAttributes: async (
    entityType: string,
    entityId: string,
    scope: string,
    attributes: Record<string, any>
  ): Promise<void> => {
    await api.post(`/plugins/telemetry/${entityType}/${entityId}/attributes/${scope}`, attributes);
  },

  postTelemetry: async (
    entityType: string,
    entityId: string,
    telemetry: Record<string, any>
  ): Promise<void> => {
    await api.post(`/plugins/telemetry/${entityType}/${entityId}/timeseries/any`, telemetry);
  },
};

// User service
export const userService = {
  getAll: async (params?: {
    page?: number;
    pageSize?: number;
    textSearch?: string;
  }): Promise<PageData<User>> => {
    const response = await api.get('/users', {
      params: {
        page: params?.page || 0,
        page_size: params?.pageSize || 20,
        text_search: params?.textSearch,
      },
    });
    return response.data;
  },

  getById: async (id: string): Promise<User> => {
    const response = await api.get(`/users/${id}`);
    return response.data;
  },

  create: async (user: UserCreate): Promise<User> => {
    const response = await api.post('/users', user);
    return response.data;
  },

  update: async (id: string, user: UserUpdate): Promise<User> => {
    const response = await api.put(`/users/${id}`, user);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/users/${id}`);
  },
};

export default api;
