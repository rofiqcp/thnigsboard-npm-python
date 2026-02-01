import { EventEmitter } from 'events';
import { store } from '../store';

interface WebSocketMessage {
  type: string;
  data: any;
}

type MessageHandler = (data: any) => void;

class WebSocketService extends EventEmitter {
  private ws: WebSocket | null = null;
  private url: string;
  private reconnectInterval: number = 5000;
  private reconnectAttempts: number = 0;
  private maxReconnectAttempts: number = 10;
  private heartbeatInterval: NodeJS.Timeout | null = null;
  private handlers: Map<string, Set<MessageHandler>> = new Map();
  private isConnected: boolean = false;
  private subscriptions: Map<string, any> = new Map();

  constructor() {
    super();
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = process.env.REACT_APP_WS_URL || `${wsProtocol}//${window.location.host}`;
    this.url = `${host}/api/v1/ws`;
  }

  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return;
    }

    const state = store.getState();
    const token = state.auth.token;

    if (!token) {
      console.warn('No auth token available for WebSocket connection');
      return;
    }

    try {
      this.ws = new WebSocket(`${this.url}?token=${token}`);
      this.setupEventHandlers();
    } catch (error) {
      console.error('WebSocket connection error:', error);
      this.scheduleReconnect();
    }
  }

  private setupEventHandlers(): void {
    if (!this.ws) return;

    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.isConnected = true;
      this.reconnectAttempts = 0;
      this.emit('connected');
      this.startHeartbeat();
      this.resubscribeAll();
    };

    this.ws.onmessage = (event: MessageEvent) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data);
        this.handleMessage(message);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    this.ws.onclose = (event: CloseEvent) => {
      console.log('WebSocket disconnected', event.code, event.reason);
      this.isConnected = false;
      this.emit('disconnected');
      this.stopHeartbeat();

      if (!event.wasClean) {
        this.scheduleReconnect();
      }
    };

    this.ws.onerror = (error: Event) => {
      console.error('WebSocket error:', error);
      this.emit('error', error);
    };
  }

  private handleMessage(message: WebSocketMessage): void {
    const { type, data } = message;

    // Emit specific event
    this.emit(type, data);

    // Call registered handlers
    const handlers = this.handlers.get(type);
    if (handlers) {
      handlers.forEach((handler) => handler(data));
    }
  }

  private scheduleReconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max reconnection attempts reached');
      this.emit('maxReconnectAttemptsReached');
      return;
    }

    this.reconnectAttempts++;
    const delay = this.reconnectInterval * Math.min(this.reconnectAttempts, 5);

    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);
    setTimeout(() => this.connect(), delay);
  }

  private startHeartbeat(): void {
    this.heartbeatInterval = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.send({ type: 'PING', data: {} });
      }
    }, 30000);
  }

  private stopHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
  }

  private resubscribeAll(): void {
    this.subscriptions.forEach((params, key) => {
      this.sendSubscription(params);
    });
  }

  send(message: WebSocketMessage): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket not connected, message not sent');
    }
  }

  private sendSubscription(params: any): void {
    this.send({
      type: 'SUBSCRIBE',
      data: params,
    });
  }

  // Subscribe to telemetry updates
  subscribeTelemetry(
    entityType: string,
    entityId: string,
    keys: string[],
    handler: MessageHandler
  ): string {
    const subscriptionId = `telemetry_${entityType}_${entityId}_${keys.join('_')}`;

    const params = {
      subscription_id: subscriptionId,
      entity_type: entityType,
      entity_id: entityId,
      keys,
      type: 'TELEMETRY',
    };

    this.subscriptions.set(subscriptionId, params);
    this.registerHandler(subscriptionId, handler);

    if (this.isConnected) {
      this.sendSubscription(params);
    }

    return subscriptionId;
  }

  // Subscribe to attribute updates
  subscribeAttributes(
    entityType: string,
    entityId: string,
    keys: string[],
    handler: MessageHandler
  ): string {
    const subscriptionId = `attributes_${entityType}_${entityId}_${keys.join('_')}`;

    const params = {
      subscription_id: subscriptionId,
      entity_type: entityType,
      entity_id: entityId,
      keys,
      type: 'ATTRIBUTES',
    };

    this.subscriptions.set(subscriptionId, params);
    this.registerHandler(subscriptionId, handler);

    if (this.isConnected) {
      this.sendSubscription(params);
    }

    return subscriptionId;
  }

  // Subscribe to alarm updates
  subscribeAlarms(handler: MessageHandler): string {
    const subscriptionId = 'alarms';

    const params = {
      subscription_id: subscriptionId,
      type: 'ALARMS',
    };

    this.subscriptions.set(subscriptionId, params);
    this.registerHandler(subscriptionId, handler);

    if (this.isConnected) {
      this.sendSubscription(params);
    }

    return subscriptionId;
  }

  // Unsubscribe from a subscription
  unsubscribe(subscriptionId: string): void {
    this.subscriptions.delete(subscriptionId);
    this.handlers.delete(subscriptionId);

    if (this.isConnected) {
      this.send({
        type: 'UNSUBSCRIBE',
        data: { subscription_id: subscriptionId },
      });
    }
  }

  registerHandler(type: string, handler: MessageHandler): void {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, new Set());
    }
    this.handlers.get(type)!.add(handler);
  }

  removeHandler(type: string, handler: MessageHandler): void {
    const handlers = this.handlers.get(type);
    if (handlers) {
      handlers.delete(handler);
    }
  }

  disconnect(): void {
    this.stopHeartbeat();
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.subscriptions.clear();
    this.handlers.clear();
    this.isConnected = false;
  }

  getConnectionStatus(): boolean {
    return this.isConnected;
  }
}

// Singleton instance
export const wsService = new WebSocketService();
export default wsService;
