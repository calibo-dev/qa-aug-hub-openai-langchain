from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.agents.metadata_retrieval_agent_agent_builder import (
    build_metadata_retrieval_agent,
    build_metadata_retrieval_user_prompt_text,
    extract_final_message_text,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class MetadataRetrievalAgentStage(BaseStage):
    component_name = "metadata_retrieval_agent"

    def __init__(self) -> None:
        self.agent = build_metadata_retrieval_agent()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"

        logger.debug(
            "Metadata stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        try:
            user_prompt = build_metadata_retrieval_user_prompt_text(inputs)
            result = self.agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_prompt,
                        }
                    ]
                }
            )
            metadata = extract_final_message_text(result)
        except Exception:
            logger.exception(
                "Metadata stage execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        if not metadata:
            logger.warning(
                "Metadata stage returned empty metadata | flow_run_id=%s | component=%s",
                flow_run_id,
                self.component_name,
            )

        logger.debug(
            "Metadata stage completed | flow_run_id=%s | component=%s | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            time.perf_counter() - started_at,
        )

        return {"ak_country_metadata": metadata or ""}
