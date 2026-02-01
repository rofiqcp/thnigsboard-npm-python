import { configureStore, combineReducers } from '@reduxjs/toolkit';
import {
  persistStore,
  persistReducer,
  FLUSH,
  REHYDRATE,
  PAUSE,
  PERSIST,
  PURGE,
  REGISTER,
} from 'redux-persist';
import storage from 'redux-persist/lib/storage';

import authReducer from './slices/authSlice';
import devicesReducer from './slices/devicesSlice';
import assetsReducer from './slices/assetsSlice';
import customersReducer from './slices/customersSlice';
import alarmsReducer from './slices/alarmsSlice';
import dashboardsReducer from './slices/dashboardsSlice';
import ruleChainsReducer from './slices/ruleChainsSlice';
import usersReducer from './slices/usersSlice';
import uiReducer from './slices/uiSlice';

const rootReducer = combineReducers({
  auth: authReducer,
  devices: devicesReducer,
  assets: assetsReducer,
  customers: customersReducer,
  alarms: alarmsReducer,
  dashboards: dashboardsReducer,
  ruleChains: ruleChainsReducer,
  users: usersReducer,
  ui: uiReducer,
});

const persistConfig = {
  key: 'root',
  version: 1,
  storage,
  whitelist: ['auth'], // Only persist auth state
};

const persistedReducer = persistReducer(persistConfig, rootReducer);

export const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [FLUSH, REHYDRATE, PAUSE, PERSIST, PURGE, REGISTER],
      },
    }),
});

export const persistor = persistStore(store);

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
