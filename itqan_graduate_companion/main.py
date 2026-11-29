import threading
import time
import uvicorn
import webview
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.database import init_db
from backend.routes import router

app = FastAPI(title="إتقان | رفيق الخريجين")
app.include_router(router, prefix="/api")
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def serve_index():
    return FileResponse("frontend/index.html")

def start_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")

if __name__ == "__main__":
    init_db()
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    time.sleep(1)
    webview.create_window(
        title="إتقان | رفيق الخريجين",
        url="http://127.0.0.1:8000",
        width=1180,
        height=780,
        min_size=(960, 640)
    )
    webview.start()
