import { useState, useEffect, useCallback } from 'react';
import { telemetryService } from '../services/api';
import { Telemetry, AttributeEntry } from '../types';

interface UseTelemetryOptions {
  startTs?: number;
  endTs?: number;
  limit?: number;
  autoRefresh?: boolean;
  refreshInterval?: number;
}

// Fetch telemetry data
export const useTelemetry = (
  entityType: string,
  entityId: string,
  keys: string[],
  options: UseTelemetryOptions = {}
) => {
  const [data, setData] = useState<Telemetry>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const {
    startTs,
    endTs,
    limit = 100,
    autoRefresh = false,
    refreshInterval = 10000,
  } = options;

  const fetchData = useCallback(async () => {
    if (!entityId || keys.length === 0) return;

    try {
      setLoading(true);
      const telemetry = await telemetryService.getTimeseries(
        entityType,
        entityId,
        keys,
        startTs,
        endTs,
        limit
      );
      setData(telemetry);
      setError(null);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [entityType, entityId, keys.join(','), startTs, endTs, limit]);

  useEffect(() => {
    fetchData();

    if (autoRefresh) {
      const intervalId = setInterval(fetchData, refreshInterval);
      return () => clearInterval(intervalId);
    }
  }, [fetchData, autoRefresh, refreshInterval]);

  return { data, loading, error, refetch: fetchData };
};

// Fetch latest telemetry
export const useLatestTelemetry = (
  entityType: string,
  entityId: string,
  keys?: string[],
  autoRefresh: boolean = false,
  refreshInterval: number = 5000
) => {
  const [data, setData] = useState<Telemetry>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = useCallback(async () => {
    if (!entityId) return;

    try {
      setLoading(true);
      const telemetry = await telemetryService.getLatest(entityType, entityId, keys);
      setData(telemetry);
      setError(null);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [entityType, entityId, keys?.join(',')]);

  useEffect(() => {
    fetchData();

    if (autoRefresh) {
      const intervalId = setInterval(fetchData, refreshInterval);
      return () => clearInterval(intervalId);
    }
  }, [fetchData, autoRefresh, refreshInterval]);

  return { data, loading, error, refetch: fetchData };
};

// Fetch attributes
export const useAttributes = (
  entityType: string,
  entityId: string,
  keys?: string[],
  scope?: string
) => {
  const [data, setData] = useState<Record<string, any>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = useCallback(async () => {
    if (!entityId) return;

    try {
      setLoading(true);
      const attributes = await telemetryService.getAttributes(
        entityType,
        entityId,
        keys,
        scope
      );
      const attributeMap = attributes.reduce(
        (acc, attr) => ({
          ...acc,
          [attr.key]: attr.value,
        }),
        {}
      );
      setData(attributeMap);
      setError(null);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [entityType, entityId, keys?.join(','), scope]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const saveAttributes = useCallback(
    async (newAttributes: Record<string, any>, attrScope: string = 'SERVER_SCOPE') => {
      try {
        await telemetryService.saveAttributes(entityType, entityId, attrScope, newAttributes);
        setData((prev) => ({ ...prev, ...newAttributes }));
      } catch (err) {
        throw err;
      }
    },
    [entityType, entityId]
  );

  return { data, loading, error, refetch: fetchData, saveAttributes };
};

// Post telemetry
export const usePostTelemetry = (entityType: string, entityId: string) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const postTelemetry = useCallback(
    async (telemetry: Record<string, any>) => {
      try {
        setLoading(true);
        await telemetryService.postTelemetry(entityType, entityId, telemetry);
        setError(null);
      } catch (err) {
        setError(err as Error);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [entityType, entityId]
  );

  return { postTelemetry, loading, error };
};
