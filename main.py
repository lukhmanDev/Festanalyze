from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.config import settings
from backend.database import engine, Base
from backend.routers.auth import router as auth_router
from backend.routers.teams import router as teams_router
from backend.routers.officials import router as officials_router
from backend.routers.students import router as students_router
from backend.routers.settings import router as settings_router
from backend.routers.analytics import router as analytics_router

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files statically
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include Routers
app.include_router(auth_router)
app.include_router(teams_router)
app.include_router(officials_router)
app.include_router(students_router)
app.include_router(settings_router)
app.include_router(analytics_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to FestAnalyze API"}
