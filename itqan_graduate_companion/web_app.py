from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.database import init_db
from backend.routes import router

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="إتقان | رفيق الخريجين",
    description="منصة مساعدة طلبة مشاريع التخرج"
)

# تهيئة قاعدة البيانات عند بدء خدمة الويب
init_db()

app.include_router(router, prefix="/api")
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "application": "Itqan"}
