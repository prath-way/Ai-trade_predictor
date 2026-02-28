"""StockPredictor AI — FastAPI Main Application."""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import init_db
from config import settings
from routers import data_router, prediction_router, signal_router, backtest_router
from services.websocket_manager import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown events."""
    # Startup: create tables
    await init_db()
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started")
    yield
    # Shutdown
    print("🛑 Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(data_router.router)
app.include_router(prediction_router.router)
app.include_router(signal_router.router)
app.include_router(backtest_router.router)


# ─── Health Check ──────────────────────────────────────

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# ─── WebSocket ─────────────────────────────────────────

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Echo back or handle commands
            symbol = data.get("symbol", "AAPL")
            action = data.get("action", "ping")

            if action == "ping":
                await ws_manager.send_personal(websocket, {"type": "pong"})
            elif action == "subscribe":
                await ws_manager.send_personal(websocket, {
                    "type": "subscribed",
                    "symbol": symbol,
                })
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


# ─── Init routers package ─────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
