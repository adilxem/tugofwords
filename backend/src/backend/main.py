# (a) What it does: creates the FastAPI app and defines a GET /health endpoint that returns {"status": "ok"}
# (b) Why: gives us a cheap way to check if the server is alive and responding (without running game logic).
# (c) What it connects to: uvicorn loads this app object and accepts incoming requests; later our CD pipeline hits /health as a smoke test right after deploying
# 
from fastapi import FastAPI

app = FastAPI()

# health is for checking if our server is live; when we do uv run, this is the code that starts first
# CI will check it on every stage of future deployment
@app.get("/health")
async def health():
    return {"status": "ok"}