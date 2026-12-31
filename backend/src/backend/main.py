from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/echo")
async def ws_echo(websocket: WebSocket) -> None:
    """Temporary smoke-test socket; proves WS upgrade & disconnect handling."""
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_text()
            await websocket.send_text(f"echo: {message}")
    except WebSocketDisconnect:
        # normal client close - tab closed or network dropped
        return