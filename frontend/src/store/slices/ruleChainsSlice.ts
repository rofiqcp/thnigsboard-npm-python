import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { ruleChainService } from '../../services/api';
import { RuleChain, RuleChainCreate, RuleChainUpdate, PageData } from '../../types';

interface RuleChainsState {
  ruleChains: RuleChain[];
  currentRuleChain: RuleChain | null;
  totalPages: number;
  totalElements: number;
  loading: boolean;
  error: string | null;
}

const initialState: RuleChainsState = {
  ruleChains: [],
  currentRuleChain: null,
  totalPages: 0,
  totalElements: 0,
  loading: false,
  error: null,
};

export const fetchRuleChains = createAsyncThunk(
  'ruleChains/fetchAll',
  async (params: { page?: number; pageSize?: number; textSearch?: string }, { rejectWithValue }) => {
    try {
      const response = await ruleChainService.getAll(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch rule chains');
    }
  }
);

export const fetchRuleChain = createAsyncThunk(
  'ruleChains/fetchOne',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await ruleChainService.getById(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch rule chain');
    }
  }
);

export const createRuleChain = createAsyncThunk(
  'ruleChains/create',
  async (ruleChain: RuleChainCreate, { rejectWithValue }) => {
    try {
      const response = await ruleChainService.create(ruleChain);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to create rule chain');
    }
  }
);

export const updateRuleChain = createAsyncThunk(
  'ruleChains/update',
  async ({ id, ruleChain }: { id: string; ruleChain: RuleChainUpdate }, { rejectWithValue }) => {
    try {
      const response = await ruleChainService.update(id, ruleChain);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to update rule chain');
    }
  }
);

export const deleteRuleChain = createAsyncThunk(
  'ruleChains/delete',
  async (id: string, { rejectWithValue }) => {
    try {
      await ruleChainService.delete(id);
      return id;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to delete rule chain');
    }
  }
);

export const setRootRuleChain = createAsyncThunk(
  'ruleChains/setRoot',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await ruleChainService.setRoot(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to set root rule chain');
    }
  }
);

const ruleChainsSlice = createSlice({
  name: 'ruleChains',
  initialState,
  reducers: {
    clearCurrentRuleChain: (state) => {
      state.currentRuleChain = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchRuleChains.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchRuleChains.fulfilled, (state, action: PayloadAction<PageData<RuleChain>>) => {
        state.loading = false;
        state.ruleChains = action.payload.data;
        state.totalPages = action.payload.total_pages;
        state.totalElements = action.payload.total_elements;
      })
      .addCase(fetchRuleChains.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchRuleChain.fulfilled, (state, action: PayloadAction<RuleChain>) => {
        state.currentRuleChain = action.payload;
      })
      .addCase(createRuleChain.fulfilled, (state, action: PayloadAction<RuleChain>) => {
        state.ruleChains.push(action.payload);
      })
      .addCase(updateRuleChain.fulfilled, (state, action: PayloadAction<RuleChain>) => {
        const index = state.ruleChains.findIndex((r) => r.id === action.payload.id);
        if (index !== -1) {
          state.ruleChains[index] = action.payload;
        }
        if (state.currentRuleChain?.id === action.payload.id) {
          state.currentRuleChain = action.payload;
        }
      })
      .addCase(deleteRuleChain.fulfilled, (state, action: PayloadAction<string>) => {
        state.ruleChains = state.ruleChains.filter((r) => r.id !== action.payload);
        if (state.currentRuleChain?.id === action.payload) {
          state.currentRuleChain = null;
        }
      })
      .addCase(setRootRuleChain.fulfilled, (state, action: PayloadAction<RuleChain>) => {
        // Update root status for all chains
        state.ruleChains = state.ruleChains.map((r) => ({
          ...r,
          is_root: r.id === action.payload.id,
        }));
      });
  },
});

export const { clearCurrentRuleChain, clearError } = ruleChainsSlice.actions;
export default ruleChainsSlice.reducer;
