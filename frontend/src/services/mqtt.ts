import mqtt, { MqttClient, IClientOptions } from 'mqtt';
import { EventEmitter } from 'events';

interface MQTTServiceConfig {
  brokerUrl: string;
  options?: IClientOptions;
}

type MessageHandler = (topic: string, message: any) => void;

class MQTTService extends EventEmitter {
  private client: MqttClient | null = null;
  private config: MQTTServiceConfig;
  private isConnected: boolean = false;
  private subscriptions: Map<string, Set<MessageHandler>> = new Map();

  constructor() {
    super();
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = process.env.REACT_APP_MQTT_URL || `${wsProtocol}//${window.location.hostname}:9001/mqtt`;

    this.config = {
      brokerUrl: host,
      options: {
        clientId: `iot_frontend_${Math.random().toString(16).substr(2, 8)}`,
        clean: true,
        reconnectPeriod: 5000,
        connectTimeout: 30000,
      },
    };
  }

  connect(accessToken?: string): void {
    if (this.client?.connected) {
      return;
    }

    const options: IClientOptions = {
      ...this.config.options,
    };

    if (accessToken) {
      options.username = accessToken;
      options.password = '';
    }

    try {
      this.client = mqtt.connect(this.config.brokerUrl, options);
      this.setupEventHandlers();
    } catch (error) {
      console.error('MQTT connection error:', error);
      this.emit('error', error);
    }
  }

  private setupEventHandlers(): void {
    if (!this.client) return;

    this.client.on('connect', () => {
      console.log('MQTT connected');
      this.isConnected = true;
      this.emit('connected');
      this.resubscribeAll();
    });

    this.client.on('message', (topic: string, message: Buffer) => {
      try {
        const payload = JSON.parse(message.toString());
        this.handleMessage(topic, payload);
      } catch (error) {
        // Handle non-JSON messages
        this.handleMessage(topic, message.toString());
      }
    });

    this.client.on('close', () => {
      console.log('MQTT disconnected');
      this.isConnected = false;
      this.emit('disconnected');
    });

    this.client.on('error', (error: Error) => {
      console.error('MQTT error:', error);
      this.emit('error', error);
    });

    this.client.on('reconnect', () => {
      console.log('MQTT reconnecting...');
      this.emit('reconnecting');
    });
  }

  private handleMessage(topic: string, payload: any): void {
    // Emit with topic as event name
    this.emit(topic, payload);

    // Call registered handlers
    this.subscriptions.forEach((handlers, pattern) => {
      if (this.topicMatches(pattern, topic)) {
        handlers.forEach((handler) => handler(topic, payload));
      }
    });
  }

  private topicMatches(pattern: string, topic: string): boolean {
    const patternParts = pattern.split('/');
    const topicParts = topic.split('/');

    for (let i = 0; i < patternParts.length; i++) {
      if (patternParts[i] === '#') {
        return true;
      }
      if (patternParts[i] === '+') {
        continue;
      }
      if (patternParts[i] !== topicParts[i]) {
        return false;
      }
    }

    return patternParts.length === topicParts.length;
  }

  private resubscribeAll(): void {
    this.subscriptions.forEach((_, topic) => {
      this.client?.subscribe(topic);
    });
  }

  subscribe(topic: string, handler: MessageHandler): void {
    if (!this.subscriptions.has(topic)) {
      this.subscriptions.set(topic, new Set());
      if (this.client?.connected) {
        this.client.subscribe(topic, (error) => {
          if (error) {
            console.error(`Error subscribing to ${topic}:`, error);
          }
        });
      }
    }
    this.subscriptions.get(topic)!.add(handler);
  }

  unsubscribe(topic: string, handler?: MessageHandler): void {
    if (handler) {
      const handlers = this.subscriptions.get(topic);
      if (handlers) {
        handlers.delete(handler);
        if (handlers.size === 0) {
          this.subscriptions.delete(topic);
          this.client?.unsubscribe(topic);
        }
      }
    } else {
      this.subscriptions.delete(topic);
      this.client?.unsubscribe(topic);
    }
  }

  publish(topic: string, message: any, options?: { qos?: 0 | 1 | 2; retain?: boolean }): void {
    if (!this.client?.connected) {
      console.warn('MQTT not connected, message not published');
      return;
    }

    const payload = typeof message === 'string' ? message : JSON.stringify(message);

    this.client.publish(topic, payload, {
      qos: options?.qos || 1,
      retain: options?.retain || false,
    });
  }

  // ThingsBoard-compatible topics
  publishTelemetry(deviceToken: string, telemetry: Record<string, any>): void {
    this.publish(`v1/devices/me/telemetry`, telemetry);
  }

  publishAttributes(deviceToken: string, attributes: Record<string, any>): void {
    this.publish(`v1/devices/me/attributes`, attributes);
  }

  subscribeToAttributeUpdates(handler: MessageHandler): void {
    this.subscribe('v1/devices/me/attributes', handler);
  }

  subscribeToRpcRequests(handler: MessageHandler): void {
    this.subscribe('v1/devices/me/rpc/request/+', handler);
  }

  respondToRpc(requestId: string, response: any): void {
    this.publish(`v1/devices/me/rpc/response/${requestId}`, response);
  }

  disconnect(): void {
    if (this.client) {
      this.client.end();
      this.client = null;
    }
    this.subscriptions.clear();
    this.isConnected = false;
  }

  getConnectionStatus(): boolean {
    return this.isConnected;
  }
}

// Singleton instance
export const mqttService = new MQTTService();
export default mqttService;
