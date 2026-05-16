// src/hooks/useWebSocket.ts
// Hook para recibir updates en tiempo real del bot via WebSocket
// El token va en cookie HttpOnly — no en URL ni localStorage (Módulo D)

import { useEffect, useRef, useCallback } from "react";
import type { WsEvent } from "../types";

type Handler = (event: WsEvent) => void;

export function useWebSocket(onMessage: Handler) {
  const wsRef = useRef<WebSocket | null>(null);
  const handlerRef = useRef<Handler>(onMessage);
  handlerRef.current = onMessage;

  const connect = useCallback(() => {
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const url = `${protocol}://${window.location.host}/ws/updates`;
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => console.info("[WS] connected");

    ws.onmessage = (e) => {
      try {
        const parsed = JSON.parse(e.data as string) as WsEvent;
        handlerRef.current(parsed);
      } catch {
        // silenciar errores de parse
      }
    };

    ws.onclose = () => {
      console.info("[WS] disconnected — reconnecting in 3s");
      setTimeout(connect, 3000);
    };

    ws.onerror = () => ws.close();
  }, []);

  useEffect(() => {
    connect();
    return () => {
      wsRef.current?.close();
    };
  }, [connect]);
}
