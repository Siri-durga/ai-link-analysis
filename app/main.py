from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.schemas import LinkAnalysisRequest, LinkAnalysisResponse, ErrorResponse, ErrorDetail
from app.services.analysis_service import analysis_service
from app.services.website_extractor import ExtractionError
from app.services.llm_service import LLMError

# Configure structured logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("link_analysis.api")

app = FastAPI(
    title="AI-Powered Website Link Analysis API",
    description=(
        "Production-ready backend API that fetches websites with SSRF protection, "
        "extracts high-fidelity semantic content, and uses Gemini/LLM to generate deep "
        "competitive intelligence, SEO audits, audience matrices, and service breakdowns."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# Global Exception Handlers (Standardized JSON Shape)
# ==============================================================================

@app.exception_handler(ExtractionError)
async def extraction_error_handler(request: Request, exc: ExtractionError):
    logger.warning("Extraction error occurred: [%s] %s", exc.code, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )


@app.exception_handler(LLMError)
async def llm_error_handler(request: Request, exc: LLMError):
    logger.error("LLM error occurred: [%s] %s", exc.code, str(exc))
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": str(exc),
            }
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_error = errors[0] if errors else {}
    msg = first_error.get("msg", "Invalid request body.")
    loc = " -> ".join([str(l) for l in first_error.get("loc", [])])
    clean_details = [
        {
            "loc": [str(l) for l in e.get("loc", [])],
            "msg": e.get("msg", ""),
            "type": e.get("type", "")
        }
        for e in errors
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": f"Input validation failed at '{loc}': {msg}",
                "details": clean_details
            }
        }
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server exception: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred while processing the request."
            }
        }
    )


# ==============================================================================
# Endpoints
# ==============================================================================

@app.get("/", tags=["General"])
async def root():
    return {
        "service": "AI-Powered Website Link Analysis API",
        "status": "online",
        "docs": "/docs",
        "endpoints": {
            "link_analysis": "POST /link-analysis",
            "health": "GET /health"
        }
    }


@app.get("/health", tags=["General"])
async def health_check():
    """Health check endpoint for container orchestrators and cloud load balancers."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "primary_model": settings.PRIMARY_MODEL,
        "fallback_model": settings.FALLBACK_MODEL,
        "has_gemini_key": bool(settings.GEMINI_API_KEY)
    }


@app.post(
    "/link-analysis",
    response_model=LinkAnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "SSRF or Bad Request"},
        403: {"model": ErrorResponse, "description": "Target website blocked bot/client"},
        404: {"model": ErrorResponse, "description": "Target website not found"},
        413: {"model": ErrorResponse, "description": "Content size exceeded limit"},
        422: {"model": ErrorResponse, "description": "Validation or Non-HTML content"},
        502: {"model": ErrorResponse, "description": "Upstream website or LLM connection failure"},
        504: {"model": ErrorResponse, "description": "Upstream timeout"},
    },
    tags=["Analysis"]
)
async def analyze_link(payload: LinkAnalysisRequest):
    """
    Main endpoint:
    1. Validates input URL & checks SSRF against loopback, private, and metadata IPs.
    2. Fetches website HTML with manual redirect validation.
    3. Extracts semantic content, headings, JSON-LD, nav links, and body text.
    4. Analyzes with Gemini / LLM with structured output schema.
    5. Validates with Pydantic and returns full 5-section competitive intelligence report.
    """
    return await analysis_service.analyze_url(payload.url)
