from fastapi import FastAPI
from app.routes.admin import router as admin_router
from app.routes.evaluation import router as evaluation_router
from app.routes.audio import router as audio_router
from app.routes.passage import router as passage_router

app = FastAPI(title="AI Agent Evaluation System", version="1.0")

app.include_router(admin_router,      prefix="/api/v1/admin/qb")
app.include_router(evaluation_router, prefix="/api/v1/evaluation")
app.include_router(audio_router,      prefix="/api/v1/audio")
app.include_router(passage_router,    prefix="/api/v1/passage")