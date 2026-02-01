import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { deviceService } from '../../services/api';
import { Device, DeviceCreate, DeviceUpdate, PageData } from '../../types';

interface DevicesState {
  devices: Device[];
  currentDevice: Device | null;
  totalPages: number;
  totalElements: number;
  loading: boolean;
  error: string | null;
}

const initialState: DevicesState = {
  devices: [],
  currentDevice: null,
  totalPages: 0,
  totalElements: 0,
  loading: false,
  error: null,
};

export const fetchDevices = createAsyncThunk(
  'devices/fetchAll',
  async (params: { page?: number; pageSize?: number; textSearch?: string }, { rejectWithValue }) => {
    try {
      const response = await deviceService.getAll(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch devices');
    }
  }
);

export const fetchDevice = createAsyncThunk(
  'devices/fetchOne',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await deviceService.getById(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch device');
    }
  }
);

export const createDevice = createAsyncThunk(
  'devices/create',
  async (device: DeviceCreate, { rejectWithValue }) => {
    try {
      const response = await deviceService.create(device);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to create device');
    }
  }
);

export const updateDevice = createAsyncThunk(
  'devices/update',
  async ({ id, device }: { id: string; device: DeviceUpdate }, { rejectWithValue }) => {
    try {
      const response = await deviceService.update(id, device);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to update device');
    }
  }
);

export const deleteDevice = createAsyncThunk(
  'devices/delete',
  async (id: string, { rejectWithValue }) => {
    try {
      await deviceService.delete(id);
      return id;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to delete device');
    }
  }
);

const devicesSlice = createSlice({
  name: 'devices',
  initialState,
  reducers: {
    clearCurrentDevice: (state) => {
      state.currentDevice = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch all
      .addCase(fetchDevices.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDevices.fulfilled, (state, action: PayloadAction<PageData<Device>>) => {
        state.loading = false;
        state.devices = action.payload.data;
        state.totalPages = action.payload.total_pages;
        state.totalElements = action.payload.total_elements;
      })
      .addCase(fetchDevices.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Fetch one
      .addCase(fetchDevice.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDevice.fulfilled, (state, action: PayloadAction<Device>) => {
        state.loading = false;
        state.currentDevice = action.payload;
      })
      .addCase(fetchDevice.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Create
      .addCase(createDevice.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createDevice.fulfilled, (state, action: PayloadAction<Device>) => {
        state.loading = false;
        state.devices.push(action.payload);
      })
      .addCase(createDevice.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      // Update
      .addCase(updateDevice.fulfilled, (state, action: PayloadAction<Device>) => {
        state.loading = false;
        const index = state.devices.findIndex((d) => d.id === action.payload.id);
        if (index !== -1) {
          state.devices[index] = action.payload;
        }
        if (state.currentDevice?.id === action.payload.id) {
          state.currentDevice = action.payload;
        }
      })
      // Delete
      .addCase(deleteDevice.fulfilled, (state, action: PayloadAction<string>) => {
        state.devices = state.devices.filter((d) => d.id !== action.payload);
        if (state.currentDevice?.id === action.payload) {
          state.currentDevice = null;
        }
      });
  },
});

export const { clearCurrentDevice, clearError } = devicesSlice.actions;
export default devicesSlice.reducer;
