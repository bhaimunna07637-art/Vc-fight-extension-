# ws_server.py
import os
import time
import logging

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from bridge import (
    get_play_rooms,
    get_room,
    remove_play_room,
    delete_room,
    _last_audio_time,
)
from clients import call
from pytgcalls.types import Device
from audio import process_audio

logger = logging.getLogger(__name__)

app = FastAPI()

# CORS — Chrome extension se connect hone ke liye zaroori
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("Chrome mic connected via WS")

    try:
        while True:
            data = await websocket.receive_bytes()
            await handle_pcm(data)
    except Exception as e:
        logger.info("WS disconnected: %s", e)


async def handle_pcm(pcm_bytes: bytes):
    """Chrome se aaya PCM → process_audio → send_frame"""
    if not pcm_bytes:
        return

    # _last_audio_time update karo (silence watchdog ke liye)
    now = time.time()
    for chat_id in list(get_play_rooms()):
        _last_audio_time[chat_id] = now

    processed = process_audio([pcm_bytes])

    for chat_id in list(get_play_rooms()):
        room = get_room(chat_id)
        if not room:
            continue

        if room.force_muted:
            continue

        if room.muted:
            try:
                await call.unmute(chat_id)
                room.muted = False
                room.silence_muted = False
            except Exception as e:
                logger.warning("unmute fail %s: %s", chat_id, e)
                continue

        try:
            await call.send_frame(chat_id, Device.MICROPHONE, processed)
        except Exception as e:
            if "not in a call" in str(e).lower():
                remove_play_room(chat_id)
                delete_room(chat_id)
            else:
                logger.warning("send_frame fail %s: %s", chat_id, e)


def run_ws_server():
    """Railway ka PORT use karega, local pe 8765"""
    port = int(os.environ.get("PORT", 8765))
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning")