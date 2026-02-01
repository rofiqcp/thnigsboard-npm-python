import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { dashboardService } from '../../services/api';
import { Dashboard, DashboardCreate, DashboardUpdate, PageData } from '../../types';

interface DashboardsState {
  dashboards: Dashboard[];
  currentDashboard: Dashboard | null;
  totalPages: number;
  totalElements: number;
  loading: boolean;
  error: string | null;
}

const initialState: DashboardsState = {
  dashboards: [],
  currentDashboard: null,
  totalPages: 0,
  totalElements: 0,
  loading: false,
  error: null,
};

export const fetchDashboards = createAsyncThunk(
  'dashboards/fetchAll',
  async (params: { page?: number; pageSize?: number; textSearch?: string }, { rejectWithValue }) => {
    try {
      const response = await dashboardService.getAll(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch dashboards');
    }
  }
);

export const fetchDashboard = createAsyncThunk(
  'dashboards/fetchOne',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await dashboardService.getById(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch dashboard');
    }
  }
);

export const createDashboard = createAsyncThunk(
  'dashboards/create',
  async (dashboard: DashboardCreate, { rejectWithValue }) => {
    try {
      const response = await dashboardService.create(dashboard);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to create dashboard');
    }
  }
);

export const updateDashboard = createAsyncThunk(
  'dashboards/update',
  async ({ id, dashboard }: { id: string; dashboard: DashboardUpdate }, { rejectWithValue }) => {
    try {
      const response = await dashboardService.update(id, dashboard);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to update dashboard');
    }
  }
);

export const deleteDashboard = createAsyncThunk(
  'dashboards/delete',
  async (id: string, { rejectWithValue }) => {
    try {
      await dashboardService.delete(id);
      return id;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to delete dashboard');
    }
  }
);

const dashboardsSlice = createSlice({
  name: 'dashboards',
  initialState,
  reducers: {
    clearCurrentDashboard: (state) => {
      state.currentDashboard = null;
    },
    clearError: (state) => {
      state.error = null;
    },
    updateCurrentDashboard: (state, action: PayloadAction<Partial<Dashboard>>) => {
      if (state.currentDashboard) {
        state.currentDashboard = { ...state.currentDashboard, ...action.payload };
      }
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchDashboards.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDashboards.fulfilled, (state, action: PayloadAction<PageData<Dashboard>>) => {
        state.loading = false;
        state.dashboards = action.payload.data;
        state.totalPages = action.payload.total_pages;
        state.totalElements = action.payload.total_elements;
      })
      .addCase(fetchDashboards.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchDashboard.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchDashboard.fulfilled, (state, action: PayloadAction<Dashboard>) => {
        state.loading = false;
        state.currentDashboard = action.payload;
      })
      .addCase(fetchDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(createDashboard.fulfilled, (state, action: PayloadAction<Dashboard>) => {
        state.dashboards.push(action.payload);
      })
      .addCase(updateDashboard.fulfilled, (state, action: PayloadAction<Dashboard>) => {
        const index = state.dashboards.findIndex((d) => d.id === action.payload.id);
        if (index !== -1) {
          state.dashboards[index] = action.payload;
        }
        if (state.currentDashboard?.id === action.payload.id) {
          state.currentDashboard = action.payload;
        }
      })
      .addCase(deleteDashboard.fulfilled, (state, action: PayloadAction<string>) => {
        state.dashboards = state.dashboards.filter((d) => d.id !== action.payload);
        if (state.currentDashboard?.id === action.payload) {
          state.currentDashboard = null;
        }
      });
  },
});

export const { clearCurrentDashboard, clearError, updateCurrentDashboard } = dashboardsSlice.actions;
export default dashboardsSlice.reducer;
