import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { alarmService } from '../../services/api';
import { Alarm, AlarmSeverity, AlarmStatus, PageData } from '../../types';

interface AlarmsState {
  alarms: Alarm[];
  totalPages: number;
  totalElements: number;
  activeCounts: Record<AlarmSeverity, number>;
  loading: boolean;
  error: string | null;
}

const initialState: AlarmsState = {
  alarms: [],
  totalPages: 0,
  totalElements: 0,
  activeCounts: {
    CRITICAL: 0,
    MAJOR: 0,
    MINOR: 0,
    WARNING: 0,
    INDETERMINATE: 0,
  },
  loading: false,
  error: null,
};

export const fetchAlarms = createAsyncThunk(
  'alarms/fetchAll',
  async (params: {
    page?: number;
    pageSize?: number;
    statusList?: AlarmStatus[];
    severityList?: AlarmSeverity[];
  }, { rejectWithValue }) => {
    try {
      const response = await alarmService.getAll(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch alarms');
    }
  }
);

export const fetchActiveAlarmCounts = createAsyncThunk(
  'alarms/fetchActiveCounts',
  async (_, { rejectWithValue }) => {
    try {
      const response = await alarmService.getActiveCounts();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch alarm counts');
    }
  }
);

export const acknowledgeAlarm = createAsyncThunk(
  'alarms/acknowledge',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await alarmService.acknowledge(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to acknowledge alarm');
    }
  }
);

export const clearAlarm = createAsyncThunk(
  'alarms/clear',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await alarmService.clear(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to clear alarm');
    }
  }
);

const alarmsSlice = createSlice({
  name: 'alarms',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchAlarms.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAlarms.fulfilled, (state, action: PayloadAction<PageData<Alarm>>) => {
        state.loading = false;
        state.alarms = action.payload.data;
        state.totalPages = action.payload.total_pages;
        state.totalElements = action.payload.total_elements;
      })
      .addCase(fetchAlarms.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchActiveAlarmCounts.fulfilled, (state, action) => {
        state.activeCounts = action.payload;
      })
      .addCase(acknowledgeAlarm.fulfilled, (state, action: PayloadAction<Alarm>) => {
        const index = state.alarms.findIndex((a) => a.id === action.payload.id);
        if (index !== -1) {
          state.alarms[index] = action.payload;
        }
      })
      .addCase(clearAlarm.fulfilled, (state, action: PayloadAction<Alarm>) => {
        const index = state.alarms.findIndex((a) => a.id === action.payload.id);
        if (index !== -1) {
          state.alarms[index] = action.payload;
        }
      });
  },
});

export const { clearError } = alarmsSlice.actions;
export default alarmsSlice.reducer;
