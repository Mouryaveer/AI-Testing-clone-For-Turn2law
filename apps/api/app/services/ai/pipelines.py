from dataclasses import dataclass


@dataclass(slots=True)
class NavigatorPipelineResult:
    classification: str
    confidence: float
    result: dict


def run_navigator_stub(issue_text: str, location_text: str | None = None) -> NavigatorPipelineResult:
    return NavigatorPipelineResult(
        classification="general_legal_guidance",
        confidence=0.42,
        result={
            "issue_summary": issue_text[:160],
            "location": location_text,
            "authorities": [],
            "sections": [],
            "checklist": [],
        },
    )
