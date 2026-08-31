from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.chains.response_generation_agent_chain_builder import (
    build_response_generation_agent_chain,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class ResponseGenerationAgentStage(BaseStage):
    component_name = "response_generation_chain"

    def __init__(self) -> None:
        self.chain = build_response_generation_agent_chain()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        query_results = inputs.get("query_results")
        user_query = inputs.get("user_natural_language_query")

        if not user_query:
            logger.error(
                "Response generation stage validation failed | flow_run_id=%s | component=%s | missing=user_natural_language_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: user_natural_language_query")

        if query_results is None:
            logger.error(
                "Response generation stage validation failed | flow_run_id=%s | component=%s | missing=query_results",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: query_results")

        logger.debug(
            "Response generation stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        try:
            response = self.chain.invoke(
                {
                    "user_natural_language_query": user_query,
                    "query_results": query_results,
                    "current_year": inputs.get("current_year", ""),
                    "knowledge_context": inputs.get("knowledge_context", ""),
                }
            )
        except Exception:
            logger.exception(
                "Response generation stage execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        logger.debug(
            "Response generation stage completed | flow_run_id=%s | component=%s | response_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(response) if isinstance(response, str) else len(str(response)),
            time.perf_counter() - started_at,
        )

        return {
            "user_natural_language_query": user_query,
            "query_results": query_results,
            "user_friendly_response": response,
        }
