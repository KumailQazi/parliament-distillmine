"""Shared OpenAI-compatible JSON completion helper with NVIDIA NIM auto-detection."""

from __future__ import annotations

import json
from typing import Any, Dict
from openai import OpenAI

from parliament.config import Settings


def build_chat_kwargs(settings: Settings, prompt: str, temperature: float = 0.0) -> Dict[str, Any]:
    """Build chat.completions.create kwargs; disables thinking for NVIDIA NIM endpoints."""
    kwargs: Dict[str, Any] = {
        "model": settings.llm_model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "temperature": temperature,
        "max_tokens": 1024,
    }
    if "integrate.api.nvidia.com" in settings.llm_base_url.lower():
        kwargs["extra_body"] = {"chat_template_kwargs": {"enable_thinking": False}}
    return kwargs


def chat_json(client: OpenAI, settings: Settings, prompt: str, temperature: float = 0.0) -> Dict[str, Any]:
    """Execute a JSON-mode completion with NVIDIA NIM thinking-disable protection."""
    kwargs = build_chat_kwargs(settings, prompt, temperature=temperature)
    resp = client.chat.completions.create(**kwargs)
    content = resp.choices[0].message.content or "{}"
    return json.loads(content)
