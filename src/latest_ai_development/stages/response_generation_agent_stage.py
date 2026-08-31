from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.chains.response_generation_agent_chain_builder import (
    build_response_generation_chain,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class ResponseGenerationAgentStage(BaseStage):
    component_name = "response_generation_agent"

    def __init__(self) -> None:
        self.chain = build_response_generation_chain()
        self.stage_cfg = get_stages_config()[self.component_name]

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        user_query = str(inputs.get("user_natural_language_query") or "").strip()
        query_results = str(inputs.get("query_results") or "").strip()

        if not user_query:
            logger.error(
                "Response Generation stage validation failed | flow_run_id=%s | component=%s | missing=user_natural_language_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: user_natural_language_query")

        if query_results == "":
            logger.warning(
                "Response Generation stage received empty query_results | flow_run_id=%s | component=%s",
                flow_run_id,
                self.component_name,
            )

        logger.debug(
            "Response Generation stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        payload = {
            "user_natural_language_query": user_query,
            "query_results": query_results,
            "current_year": inputs.get("current_year", ""),
            "knowledge_context": inputs.get("knowledge_context", ""),
        }

        started_at = time.perf_counter()
        try:
            user_friendly_response = self.chain.invoke(payload)
        except Exception:
            logger.exception(
                "Response Generation stage failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        user_friendly_response = str(user_friendly_response).strip()

        logger.debug(
            "Response Generation completed | flow_run_id=%s | component=%s | response_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(user_friendly_response) if user_friendly_response else 0,
            time.perf_counter() - started_at,
        )

        return {
            "user_friendly_response": user_friendly_response,
        }
