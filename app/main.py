from fastapi import FastAPI
from app.routes.admin import router as admin_router
from app.routes.evaluation import router as evaluation_router

app = FastAPI(title="AI Agent Evaluation System", version="1.0")

app.include_router(admin_router, prefix="/api/v1/admin/qb")
app.include_router(evaluation_router, prefix="/api/v1/evaluation")