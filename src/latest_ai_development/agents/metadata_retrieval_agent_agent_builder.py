from __future__ import annotations

from typing import Any

from latest_ai_development.agents.agent_utils import (
    _content_blocks_to_text,
    _content_to_text,
    build_agent_from_config,
    extract_final_message_text,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.prompts.prompt_builder import (
    build_agent_system_prompt,
    build_metadata_retrieval_user_prompt,
)

STAGE_KEY = "metadata_retrieval_agent"


def build_metadata_retrieval_agent() -> Any:
    stages_config = get_stages_config()
    stage_cfg = stages_config.get(STAGE_KEY)

    if not stage_cfg:
        raise ValueError(f"Missing stage configuration: {STAGE_KEY}")

    system_prompt = build_agent_system_prompt(stage_cfg)
    return build_agent_from_config(STAGE_KEY, stage_cfg, system_prompt)


def build_metadata_retrieval_user_prompt_text(inputs: dict[str, Any]) -> str:
    stages_config = get_stages_config()
    stage_cfg = stages_config.get(STAGE_KEY)

    if not stage_cfg:
        raise ValueError(f"Missing stage configuration: {STAGE_KEY}")

    return build_metadata_retrieval_user_prompt(stage_cfg, inputs)
