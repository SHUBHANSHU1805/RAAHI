import { useEffect, useState } from 'react';

export interface LiveEvent {
  event: string;
  data: Record<string, unknown>;
}

export function useTrackingSocket(enabled: boolean, onEvent: (ev: LiveEvent) => void) {
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (!enabled) return;

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const wsUrl = `${protocol}://${window.location.host}/ws/tracking`;
    let socket: WebSocket | null = null;
    let heartbeat: number | undefined;
    let reconnectTimer: number | undefined;
    let cancelled = false;

    const connect = () => {
      if (cancelled) return;
      socket = new WebSocket(wsUrl);

      socket.onopen = () => {
        setConnected(true);
        heartbeat = window.setInterval(() => {
          if (socket?.readyState === WebSocket.OPEN) {
            socket.send('ping');
          }
        }, 25000);
      };

      socket.onmessage = (msg) => {
        if (msg.data === 'pong') return;
        try {
          const parsed = JSON.parse(msg.data) as LiveEvent;
          onEvent(parsed);
        } catch {
          // ignore malformed event frames
        }
      };

      socket.onclose = () => {
        setConnected(false);
        if (heartbeat) window.clearInterval(heartbeat);
        if (!cancelled) {
          reconnectTimer = window.setTimeout(connect, 4000);
        }
      };
    };

    connect();

    return () => {
      cancelled = true;
      if (heartbeat) window.clearInterval(heartbeat);
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      socket?.close();
    };
  }, [enabled, onEvent]);

  return connected;
}
