"""HTTP client for the private Cloudflare Worker storage API."""

from typing import Any

import httpx
from fastapi import HTTPException

from .config import get_settings


def _request(method: str, path: str, *, params: dict | None = None, json: dict | None = None) -> dict[str, Any]:
    settings = get_settings()
    if not settings.peach_dot_worker_url or not settings.peach_dot_api_token:
        raise HTTPException(
            status_code=503,
            detail="Cloudflare storage is not configured.",
        )

    base_url = str(settings.peach_dot_worker_url).rstrip("/")
    token = settings.peach_dot_api_token.get_secret_value()
    try:
        response = httpx.request(
            method,
            f"{base_url}{path}",
            params=params,
            json=json,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0,
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Unexpected storage response")
        return data
    except httpx.HTTPStatusError as exc:
        status = 503 if exc.response.status_code >= 500 else 502
        raise HTTPException(
            status_code=status,
            detail="Cloudflare storage request failed.",
        ) from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Cloudflare storage is unavailable.",
        ) from exc


def create_conversation(workspace: str, title: str = "Nouvelle conversation") -> dict[str, Any]:
    data = _request(
        "POST",
        "/api/v1/conversations",
        json={"workspace": workspace, "title": title},
    )
    conversation = data.get("conversation")
    if not isinstance(conversation, dict) or not conversation.get("id"):
        raise HTTPException(status_code=502, detail="Invalid storage response.")
    return conversation


def get_conversation(conversation_id: str, workspace: str) -> dict[str, Any]:
    data = _request(
        "GET",
        f"/api/v1/conversations/{conversation_id}",
        params={"workspace": workspace},
    )
    conversation = data.get("conversation")
    if not isinstance(conversation, dict):
        raise HTTPException(status_code=502, detail="Invalid storage response.")
    return conversation


def add_message(conversation_id: str, workspace: str, role: str, content: str) -> dict[str, Any]:
    data = _request(
        "POST",
        f"/api/v1/conversations/{conversation_id}/messages",
        params={"workspace": workspace},
        json={"role": role, "content": content},
    )
    message = data.get("message")
    if not isinstance(message, dict):
        raise HTTPException(status_code=502, detail="Invalid storage response.")
    return message
