from fastapi import FastAPI
from app.routers import insights
from app.routers import upload, papers, ask,auth,semantic_search
from app.database import engine
from app import models

app = FastAPI(title="LabVerse Backend MVP")

# Register routers
app.include_router(insights.router)
app.include_router(upload.router)
app.include_router(papers.router)
app.include_router(ask.router)
app.include_router(auth.router)
app.include_router(semantic_search.router)
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

@app.get("/api/health")
def health():
    return {"status": "ok"}
