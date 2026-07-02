from __future__ import annotations

import json
import logging
import os
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger, log_event
from app.utils.errors import DependencyError

logger = get_logger(__name__)


class GeminiLLMService:
    def __init__(self) -> None:
        self.api_key = settings.google_ai_api_key or os.getenv("GOOGLE_AI_API_KEY")
        self._last_issue: dict[str, Any] | None = None

    def _configuration_issue(self) -> dict[str, Any] | None:
        if not settings.use_llm:
            return {
                "code": "llm_disabled",
                "summary": "Gemini is turned off in the API configuration, so I used the local fallback engine.",
                "reasoning_point": "External Gemini access is disabled (`USE_LLM=false`).",
                "detail": "External Gemini access is disabled. Set USE_LLM=true to enable it.",
                "next_steps": [
                    "Set `USE_LLM=true` in `apps/api/.env`.",
                    "Restart the API after changing the env file.",
                ],
            }
        if not self.api_key:
            return {
                "code": "missing_api_key",
                "summary": "Gemini is not configured on the API server, so I used the local fallback engine.",
                "reasoning_point": "The API server could not find `GOOGLE_AI_API_KEY`.",
                "detail": "GOOGLE_AI_API_KEY is not configured.",
                "next_steps": [
                    "Set `GOOGLE_AI_API_KEY` in `apps/api/.env`.",
                    "Restart the API after changing the env file.",
                ],
            }
        return None

    def _record_runtime_issue(self, *, model_name: str, error: Exception) -> dict[str, Any]:
        message = str(error)
        normalized = message.lower()

        if (
            "resource_exhausted" in normalized
            or "quota exceeded" in normalized
            or "rate limit" in normalized
            or "too many requests" in normalized
        ):
            issue = {
                "code": "quota_exhausted",
                "summary": "Gemini is configured, but the current API quota or rate limit is exhausted, so I used the local fallback engine.",
                "reasoning_point": f"Gemini returned a quota or rate-limit error for `{model_name}`.",
                "detail": message,
                "next_steps": [
                    "Wait for the Gemini quota window to reset or use a project with available quota.",
                    "Reduce repeated test messages because each chat turn can trigger more than one Gemini request.",
                ],
            }
        elif (
            "api_key_invalid" in normalized
            or "api key not valid" in normalized
            or "api key expired" in normalized
            or "please pass a valid api key" in normalized
            or ("invalid_argument" in normalized and "api key" in normalized)
            or "permission denied" in normalized
            or "authentication" in normalized
        ):
            issue = {
                "code": "api_key_invalid",
                "summary": "Gemini rejected the configured API key, so I used the local fallback engine.",
                "reasoning_point": "Gemini returned an invalid API key or authentication error for the configured key.",
                "detail": message,
                "next_steps": [
                    "Replace `GOOGLE_AI_API_KEY` in `apps/api/.env` with a valid Google AI Studio key.",
                    "Restart the API so the new key is loaded.",
                ],
            }
        else:
            issue = {
                "code": "provider_error",
                "summary": "Gemini returned an error for this request, so I used the local fallback engine.",
                "reasoning_point": f"The Gemini request failed while using `{model_name}`.",
                "detail": message,
                "next_steps": [
                    "Retry the request after a short pause.",
                    "Check the API logs for the provider error details if it keeps happening.",
                ],
            }

        self._last_issue = issue
        return issue

    @property
    def enabled(self) -> bool:
        return self._configuration_issue() is None

    def current_issue(self) -> dict[str, Any] | None:
        return self._configuration_issue() or self._last_issue

    def _build_client(self):
        from google import genai

        issue = self._configuration_issue()
        if issue:
            raise DependencyError(issue["detail"])

        return genai.Client(api_key=self.api_key)

    def _attempts(self) -> int:
        return max(1, int(settings.llm_max_retries) + 1)

    def _parse_json_content(self, content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:].lstrip()
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start == -1 or end == -1 or end <= start:
                raise
            parsed = json.loads(cleaned[start : end + 1])
        if isinstance(parsed, dict):
            return parsed
        raise DependencyError("Gemini structured generation returned a non-object JSON payload.")

    def _structured_fallback_prompt(self, *, user_prompt: str, schema: dict[str, Any]) -> str:
        schema_json = json.dumps(schema, separators=(",", ":"))
        return (
            f"{user_prompt}\n\n"
            "Return only a valid JSON object that matches this JSON schema exactly. "
            "Do not use markdown fences, prose, or explanations.\n"
            f"Schema: {schema_json}"
        )

    def invoke_text(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        model_name: str | None = None,
    ) -> str:
        from google.genai import types

        resolved_model = model_name or settings.google_ai_model_general
        client = self._build_client()
        last_error: Exception | None = None

        for attempt in range(1, self._attempts() + 1):
            try:
                response = client.models.generate_content(
                    model=resolved_model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                    ),
                )
            except Exception as exc:
                last_error = exc
                log_event(
                    logger,
                    logging.ERROR,
                    "gemini_text_failed",
                    error=str(exc),
                    model=resolved_model,
                    attempt=attempt,
                )
                continue
            self._last_issue = None
            return str(getattr(response, "text", "") or "").strip()

        assert last_error is not None
        self._record_runtime_issue(model_name=resolved_model, error=last_error)
        raise DependencyError("Gemini text generation failed.") from last_error

    def invoke_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: dict[str, Any],
        temperature: float = 0.0,
        model_name: str | None = None,
    ) -> dict[str, Any]:
        from google.genai import types

        resolved_model = model_name or settings.google_ai_model_structured
        client = self._build_client()
        first_error: Exception | None = None

        for attempt in range(1, self._attempts() + 1):
            try:
                response = client.models.generate_content(
                    model=resolved_model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                        response_mime_type="application/json",
                        response_json_schema=schema,
                    ),
                )
                parsed = self._parse_json_content(str(getattr(response, "text", "") or "").strip())
            except Exception as exc:
                first_error = exc
                log_event(
                    logger,
                    logging.ERROR,
                    "gemini_structured_failed",
                    error=str(exc),
                    model=resolved_model,
                    attempt=attempt,
                )
                continue
            self._last_issue = None
            return parsed

        fallback_models = [resolved_model]
        if settings.google_ai_model_general not in fallback_models:
            fallback_models.append(settings.google_ai_model_general)

        fallback_system_prompt = (
            f"{system_prompt}\n"
            "You must return JSON only. "
            "Do not wrap the JSON in markdown fences."
        )
        fallback_user_prompt = self._structured_fallback_prompt(user_prompt=user_prompt, schema=schema)

        for fallback_model in fallback_models:
            for attempt in range(1, self._attempts() + 1):
                try:
                    response = client.models.generate_content(
                        model=fallback_model,
                        contents=fallback_user_prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=fallback_system_prompt,
                            temperature=temperature,
                            response_mime_type="application/json",
                        ),
                    )
                    parsed = self._parse_json_content(str(getattr(response, "text", "") or "").strip())
                except Exception as exc:
                    log_event(
                        logger,
                        logging.ERROR,
                        "gemini_structured_fallback_failed",
                        error=str(exc),
                        model=fallback_model,
                        attempt=attempt,
                    )
                    continue
                self._last_issue = None
                log_event(
                    logger,
                    logging.WARNING,
                    "gemini_structured_fallback_succeeded",
                    primary_model=resolved_model,
                    fallback_model=fallback_model,
                    attempt=attempt,
                )
                return parsed

        final_error = first_error or Exception("Gemini structured generation failed.")
        self._record_runtime_issue(model_name=resolved_model, error=final_error)
        raise DependencyError("Gemini structured generation failed.") from final_error


llm_service = GeminiLLMService()
