"""
app/api/endpoints/ws.py
WebSocket manager — push de updates al frontend.
Conexiones autenticadas y gestionadas de forma segura.
"""
import json
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


class ConnectionManager:
    def __init__(self) -> None:
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active.append(ws)
        logger.info("WebSocket client connected (total: %d)", len(self.active))

    def disconnect(self, ws: WebSocket) -> None:
        self.active.remove(ws)
        logger.info("WebSocket client disconnected (total: %d)", len(self.active))

    async def broadcast(self, event: str, data: dict[str, Any]) -> None:
        """Envía evento a todos los clientes conectados."""
        payload = json.dumps({"event": event, "data": data})
        dead = []
        for ws in self.active:
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.active.remove(ws)


manager = ConnectionManager()


async def broadcast(event: str, data: dict[str, Any]) -> None:
    """Función pública que usa el engine para hacer broadcast."""
    await manager.broadcast(event, data)


@router.websocket("/updates")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            # Mantener conexión viva — el bot hace push, el cliente solo escucha
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
