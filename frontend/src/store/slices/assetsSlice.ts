import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { assetService } from '../../services/api';
import { Asset, AssetCreate, AssetUpdate, PageData } from '../../types';

interface AssetsState {
  assets: Asset[];
  currentAsset: Asset | null;
  totalPages: number;
  totalElements: number;
  loading: boolean;
  error: string | null;
}

const initialState: AssetsState = {
  assets: [],
  currentAsset: null,
  totalPages: 0,
  totalElements: 0,
  loading: false,
  error: null,
};

export const fetchAssets = createAsyncThunk(
  'assets/fetchAll',
  async (params: { page?: number; pageSize?: number; textSearch?: string }, { rejectWithValue }) => {
    try {
      const response = await assetService.getAll(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch assets');
    }
  }
);

export const fetchAsset = createAsyncThunk(
  'assets/fetchOne',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await assetService.getById(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch asset');
    }
  }
);

export const createAsset = createAsyncThunk(
  'assets/create',
  async (asset: AssetCreate, { rejectWithValue }) => {
    try {
      const response = await assetService.create(asset);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to create asset');
    }
  }
);

export const updateAsset = createAsyncThunk(
  'assets/update',
  async ({ id, asset }: { id: string; asset: AssetUpdate }, { rejectWithValue }) => {
    try {
      const response = await assetService.update(id, asset);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to update asset');
    }
  }
);

export const deleteAsset = createAsyncThunk(
  'assets/delete',
  async (id: string, { rejectWithValue }) => {
    try {
      await assetService.delete(id);
      return id;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to delete asset');
    }
  }
);

const assetsSlice = createSlice({
  name: 'assets',
  initialState,
  reducers: {
    clearCurrentAsset: (state) => {
      state.currentAsset = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchAssets.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAssets.fulfilled, (state, action: PayloadAction<PageData<Asset>>) => {
        state.loading = false;
        state.assets = action.payload.data;
        state.totalPages = action.payload.total_pages;
        state.totalElements = action.payload.total_elements;
      })
      .addCase(fetchAssets.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchAsset.fulfilled, (state, action: PayloadAction<Asset>) => {
        state.loading = false;
        state.currentAsset = action.payload;
      })
      .addCase(createAsset.fulfilled, (state, action: PayloadAction<Asset>) => {
        state.loading = false;
        state.assets.push(action.payload);
      })
      .addCase(updateAsset.fulfilled, (state, action: PayloadAction<Asset>) => {
        const index = state.assets.findIndex((a) => a.id === action.payload.id);
        if (index !== -1) {
          state.assets[index] = action.payload;
        }
        if (state.currentAsset?.id === action.payload.id) {
          state.currentAsset = action.payload;
        }
      })
      .addCase(deleteAsset.fulfilled, (state, action: PayloadAction<string>) => {
        state.assets = state.assets.filter((a) => a.id !== action.payload);
        if (state.currentAsset?.id === action.payload) {
          state.currentAsset = null;
        }
      });
  },
});

export const { clearCurrentAsset, clearError } = assetsSlice.actions;
export default assetsSlice.reducer;
