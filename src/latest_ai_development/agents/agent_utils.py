from __future__ import annotations

import logging
from typing import Any, Iterable

from langchain.agents import create_agent
from langchain_core.tools import BaseTool

from latest_ai_development.llm.llm_factory import get_fallback_llms, get_llm
from latest_ai_development.llm.model_attempt_logging import (
    LoggedModelFallbackMiddleware,
    ModelAttemptLoggingMiddleware,
    get_model_attempts,
)
from latest_ai_development.tools.tool_registry import get_tools

logger = logging.getLogger(__name__)


def _filter_tools(
    tools: Iterable[BaseTool],
    allowed_names: list[str] | None,
) -> list[BaseTool]:
    tool_list = list(tools)
    if not allowed_names:
        return tool_list

    allowed_set = {name.strip() for name in allowed_names if name and name.strip()}
    if not allowed_set:
        return tool_list

    filtered = [tool for tool in tool_list if (getattr(tool, "name", None) or "").strip() in allowed_set]
    if not filtered:
        tool_names = ", ".join(sorted(allowed_set))
        raise ValueError(f"No registered tools match allowed_names: {tool_names}")
    return filtered


def build_agent_from_config(stage_key: str, stage_cfg: dict[str, Any], system_prompt: str) -> Any:
    if not stage_cfg:
        raise ValueError(f"Missing stage configuration for '{stage_key}'")

    if not stage_cfg.get("use_tools", False):
        tools: list[BaseTool] = []
    else:
        tools = _filter_tools(get_tools(), stage_cfg.get("tools"))

    model_config = stage_cfg.get("model") or {}
    primary_attempt, fallback_attempts = get_model_attempts(stage_key, model_config)
    primary_llm = get_llm(model_config, section="primary")
    fallback_llms = get_fallback_llms(model_config)

    middleware = []
    if fallback_llms:
        middleware.append(
            LoggedModelFallbackMiddleware(
                primary_attempt,
                fallback_attempts,
                fallback_llms[0],
                *fallback_llms[1:],
            )
        )
    else:
        middleware.append(ModelAttemptLoggingMiddleware(primary_attempt))

    return create_agent(
        model=primary_llm,
        tools=tools,
        system_prompt=system_prompt,
        middleware=middleware,
        name=stage_key,
    )


def extract_final_message_text(result: dict[str, Any]) -> str:
    messages = result.get("messages") or []
    if not messages:
        return ""

    message = messages[-1]
    content_blocks = getattr(message, "content_blocks", None)
    if content_blocks:
        return _content_blocks_to_text(content_blocks)

    content = getattr(message, "content", message)
    return _content_to_text(content)


def _content_blocks_to_text(blocks: list[Any]) -> str:
    parts: list[str] = []
    for block in blocks:
        if isinstance(block, dict):
            text = block.get("text") or block.get("content")
            if text:
                parts.append(str(text))
        elif isinstance(block, str):
            parts.append(block)
    return "\n".join(parts).strip()


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return _content_blocks_to_text(content)

    if content is None:
        return ""

    return str(content)
