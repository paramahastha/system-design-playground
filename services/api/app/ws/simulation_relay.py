"""WebSocket endpoint that bridges Redis pub/sub → browser clients."""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.redis import redis_client

router = APIRouter()


@router.websocket("/ws/simulations/{run_id}")
async def simulation_ws(websocket: WebSocket, run_id: str):
    await websocket.accept()

    pubsub = redis_client.pubsub()
    channel = f"sim:{run_id}:tick"
    await pubsub.subscribe(channel)

    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message and message["type"] == "message":
                await websocket.send_text(message["data"])
            else:
                await asyncio.sleep(0.05)
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.close()
