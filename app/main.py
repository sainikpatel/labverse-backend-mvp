from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app import models
from sqlalchemy import text

from app.routers import upload, papers, ask, auth, semantic_search, projects, insights, literature_review, research_gaps, research_proposal, research_questions, research_path, export_report


app = FastAPI(title="LabVerse Backend MVP")


# ✅ CORS CONFIG (IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # React dev server
        "*", # Allow Vercel frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],        # Allow all (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],        # Allow Authorization, Content-Type, etc.
)


# Register routers
app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(papers.router)
app.include_router(semantic_search.router)
app.include_router(ask.router)
app.include_router(projects.router)
app.include_router(insights.router)
app.include_router(literature_review.router)
app.include_router(research_gaps.router)
app.include_router(research_proposal.router)
app.include_router(research_questions.router)
app.include_router(research_path.router)
app.include_router(export_report.router)


# Create tables on startup
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        await conn.run_sync(models.Base.metadata.create_all)


# Health check
@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "message": "LabVerse backend running"
    }
