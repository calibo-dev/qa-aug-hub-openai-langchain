from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.agents.query_execution_agent_agent_builder import (
    build_query_execution_agent,
    extract_final_message_text,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.prompts.prompt_builder import build_query_execution_human_prompt
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class QueryExecutionAgentStage(BaseStage):
    component_name = "query_execution_agent"

    def __init__(self) -> None:
        self.agent = build_query_execution_agent()
        self.stage_cfg = get_stages_config()[self.component_name]

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        validated_sql_query = str(inputs.get("validated_sql_query") or "").strip()

        if not validated_sql_query:
            logger.error(
                "Query Execution stage validation failed | flow_run_id=%s | component=%s | missing=validated_sql_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: validated_sql_query")

        logger.debug(
            "Query Execution stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        try:
            user_prompt = build_query_execution_human_prompt(self.stage_cfg, validated_sql_query)
            result = self.agent.invoke(
                {"messages": [{"role": "user", "content": user_prompt}]}
            )
            query_results = extract_final_message_text(result)
        except Exception:
            logger.exception(
                "Query Execution stage failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        if not query_results:
            logger.warning(
                "Query Execution returned empty results | flow_run_id=%s | component=%s",
                flow_run_id,
                self.component_name,
            )

        logger.debug(
            "Query Execution completed | flow_run_id=%s | component=%s | results_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(query_results),
            time.perf_counter() - started_at,
        )

        return {
            "query_results": query_results,
        }
