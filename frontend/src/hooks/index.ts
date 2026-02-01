import { useCallback } from 'react';
import { useDispatch, useSelector, TypedUseSelectorHook } from 'react-redux';
import type { RootState, AppDispatch } from '../store';

// Typed hooks
export const useAppDispatch = () => useDispatch<AppDispatch>();
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;

// Auth hook
export const useAuth = () => {
  const auth = useAppSelector((state) => state.auth);
  const dispatch = useAppDispatch();

  return {
    ...auth,
    isAuthenticated: !!auth.token && !!auth.user,
  };
};

// Notification hook
export const useNotification = () => {
  const dispatch = useAppDispatch();

  const showSuccess = useCallback(
    (message: string) => {
      dispatch({
        type: 'ui/showSnackbar',
        payload: { message, severity: 'success' },
      });
    },
    [dispatch]
  );

  const showError = useCallback(
    (message: string) => {
      dispatch({
        type: 'ui/showSnackbar',
        payload: { message, severity: 'error' },
      });
    },
    [dispatch]
  );

  const showWarning = useCallback(
    (message: string) => {
      dispatch({
        type: 'ui/showSnackbar',
        payload: { message, severity: 'warning' },
      });
    },
    [dispatch]
  );

  const showInfo = useCallback(
    (message: string) => {
      dispatch({
        type: 'ui/showSnackbar',
        payload: { message, severity: 'info' },
      });
    },
    [dispatch]
  );

  const hideNotification = useCallback(() => {
    dispatch({ type: 'ui/hideSnackbar' });
  }, [dispatch]);

  return {
    showSuccess,
    showError,
    showWarning,
    showInfo,
    hideNotification,
  };
};

// Loading hook
export const useLoading = () => {
  const loading = useAppSelector((state) => state.ui.globalLoading);
  const dispatch = useAppDispatch();

  const setLoading = useCallback(
    (isLoading: boolean) => {
      dispatch({ type: 'ui/setGlobalLoading', payload: isLoading });
    },
    [dispatch]
  );

  return { loading, setLoading };
};
