import { useState, useEffect, useCallback, useRef } from 'react';
import { wsService } from '../services/websocket';
import { Telemetry, AttributeEntry } from '../types';

// WebSocket connection hook
export const useWebSocket = () => {
  const [isConnected, setIsConnected] = useState(wsService.getConnectionStatus());

  useEffect(() => {
    const handleConnect = () => setIsConnected(true);
    const handleDisconnect = () => setIsConnected(false);

    wsService.on('connected', handleConnect);
    wsService.on('disconnected', handleDisconnect);

    // Connect if not already connected
    if (!wsService.getConnectionStatus()) {
      wsService.connect();
    }

    return () => {
      wsService.off('connected', handleConnect);
      wsService.off('disconnected', handleDisconnect);
    };
  }, []);

  return { isConnected };
};

// Telemetry subscription hook
export const useTelemetrySubscription = (
  entityType: string,
  entityId: string,
  keys: string[]
) => {
  const [data, setData] = useState<Telemetry>({});
  const subscriptionIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (!entityId || keys.length === 0) return;

    const handler = (telemetryData: Telemetry) => {
      setData((prevData) => {
        const newData = { ...prevData };
        Object.keys(telemetryData).forEach((key) => {
          if (!newData[key]) {
            newData[key] = [];
          }
          newData[key] = [...telemetryData[key], ...newData[key]].slice(0, 100);
        });
        return newData;
      });
    };

    subscriptionIdRef.current = wsService.subscribeTelemetry(
      entityType,
      entityId,
      keys,
      handler
    );

    return () => {
      if (subscriptionIdRef.current) {
        wsService.unsubscribe(subscriptionIdRef.current);
      }
    };
  }, [entityType, entityId, keys.join(',')]);

  return data;
};

// Attributes subscription hook
export const useAttributesSubscription = (
  entityType: string,
  entityId: string,
  keys: string[]
) => {
  const [attributes, setAttributes] = useState<Record<string, any>>({});
  const subscriptionIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (!entityId || keys.length === 0) return;

    const handler = (data: AttributeEntry[]) => {
      setAttributes((prevAttributes) => {
        const newAttributes = { ...prevAttributes };
        data.forEach((attr) => {
          newAttributes[attr.key] = attr.value;
        });
        return newAttributes;
      });
    };

    subscriptionIdRef.current = wsService.subscribeAttributes(
      entityType,
      entityId,
      keys,
      handler
    );

    return () => {
      if (subscriptionIdRef.current) {
        wsService.unsubscribe(subscriptionIdRef.current);
      }
    };
  }, [entityType, entityId, keys.join(',')]);

  return attributes;
};

// Alarm subscription hook
export const useAlarmSubscription = () => {
  const [alarms, setAlarms] = useState<any[]>([]);
  const subscriptionIdRef = useRef<string | null>(null);

  useEffect(() => {
    const handler = (alarmData: any) => {
      setAlarms((prevAlarms) => {
        const existingIndex = prevAlarms.findIndex((a) => a.id === alarmData.id);
        if (existingIndex >= 0) {
          const newAlarms = [...prevAlarms];
          newAlarms[existingIndex] = alarmData;
          return newAlarms;
        }
        return [alarmData, ...prevAlarms].slice(0, 50);
      });
    };

    subscriptionIdRef.current = wsService.subscribeAlarms(handler);

    return () => {
      if (subscriptionIdRef.current) {
        wsService.unsubscribe(subscriptionIdRef.current);
      }
    };
  }, []);

  return alarms;
};

// Interval polling hook (fallback when WS not available)
export const usePolling = <T>(
  fetchFn: () => Promise<T>,
  interval: number = 5000,
  enabled: boolean = true
) => {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetch = useCallback(async () => {
    try {
      setLoading(true);
      const result = await fetchFn();
      setData(result);
      setError(null);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [fetchFn]);

  useEffect(() => {
    if (!enabled) return;

    fetch();

    const intervalId = setInterval(fetch, interval);

    return () => clearInterval(intervalId);
  }, [fetch, interval, enabled]);

  return { data, loading, error, refetch: fetch };
};
