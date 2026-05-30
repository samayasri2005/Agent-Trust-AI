from fastapi import APIRouter, Depends, Response

from app.core.config import Settings, get_settings
from app.schemas.analysis import AnalysisResponse
from app.schemas.architecture import Architecture
from app.services.analysis import TrustAnalysisService
from app.services.reports import build_pdf_report

router = APIRouter(prefix="/api", tags=["analysis"])


def get_analysis_service(settings: Settings = Depends(get_settings)) -> TrustAnalysisService:
    return TrustAnalysisService(settings)


@router.get("/health")
async def health(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@router.post("/architectures/validate")
async def validate_architecture(architecture: Architecture) -> dict[str, str]:
    return {"status": "valid", "name": architecture.name}


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_architecture(
    architecture: Architecture,
    service: TrustAnalysisService = Depends(get_analysis_service),
) -> AnalysisResponse:
    return await service.analyze(architecture)


@router.post("/reports/pdf")
async def export_pdf_report(
    analysis: AnalysisResponse,
) -> Response:
    pdf = build_pdf_report(analysis)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="agenttrust-security-report.pdf"'},
    )

