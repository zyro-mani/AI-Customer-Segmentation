"""
Main FastAPI Application Entrypoint.
Orchestrates REST API routing, CORS middleware, OpenAPI documentation,
and database connections for AI-Based Customer Segmentation and Personalized Digital Marketing.
"""
import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.routes.customers import router as customers_router
from backend.routes.segmentation import router as segmentation_router
from backend.routes.recommendations import router as recommendations_router
from backend.routes.analytics import router as analytics_router
from backend.routes.campaigns import router as campaigns_router
from backend.schemas import HealthResponse

app = FastAPI(
    title="AI Customer Segmentation & Marketing Strategy API",
    description=(
        "Production-grade REST API service powered by Machine Learning (K-Means Clustering) "
        "and the SOSTAC Digital Marketing Framework. Provides customer management, "
        "behavioral segmentation analytics, personalized campaign generation, and store KPI tracking."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ----------------------------------------------------
# CORS Middleware Configuration
# ----------------------------------------------------
# Allows local development frontend servers (e.g. Live Server on port 3000 or 5500, direct browser file:// or localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------
# Health Check Endpoint
# ----------------------------------------------------
@app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="System health check",
    description="Returns the operational status of the FastAPI backend and AI system."
)
def health_check():
    return {
        "status": "ok",
        "message": "AI Customer Segmentation API is running"
    }


# ----------------------------------------------------
# Register Feature Routers under /api
# ----------------------------------------------------
app.include_router(customers_router, prefix="/api")
app.include_router(segmentation_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
