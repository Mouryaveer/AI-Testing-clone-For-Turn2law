from pydantic import BaseModel, Field
from fastapi import APIRouter

from app.services.ai.pipelines import run_navigator_stub
from app.utils.responses import success_response

router = APIRouter()


class NavigatorAnalyzeRequest(BaseModel):
    issue_text: str = Field(min_length=1)
    location_text: str | None = None


@router.post("/analyze")
async def analyze_navigator(payload: NavigatorAnalyzeRequest) -> dict:
    result = run_navigator_stub(payload.issue_text, payload.location_text)
    return success_response(result.result)


@router.get("/runs")
async def list_runs() -> dict:
    return success_response({"items": []})


@router.get("/runs/{run_id}")
async def get_run(run_id: str) -> dict:
    return success_response({"id": run_id})


@router.get("/examples")
async def get_examples() -> dict:
    return success_response({"items": ["Tenant dispute", "Consumer complaint", "Employment dispute"]})
