from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.agents.query_execution_agent_agent_builder import (
    build_query_execution_agent,
    build_query_execution_user_prompt_text,
    extract_final_message_text,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class QueryExecutionAgentStage(BaseStage):
    component_name = "query_execution_agent"

    def __init__(self) -> None:
        self.agent = build_query_execution_agent()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        validated_sql = inputs.get("validated_sql_query")

        if not validated_sql:
            logger.error(
                "Query execution stage validation failed | flow_run_id=%s | component=%s | missing=validated_sql_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: validated_sql_query")

        logger.debug(
            "Query execution stage started | flow_run_id=%s | component=%s | query=%s",
            flow_run_id,
            self.component_name,
            validated_sql,
        )

        started_at = time.perf_counter()
        try:
            user_prompt = build_query_execution_user_prompt_text(inputs)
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
            query_results = extract_final_message_text(result)
        except Exception:
            logger.exception(
                "Query execution stage failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        logger.debug(
            "Query execution stage completed | flow_run_id=%s | component=%s | rows_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(query_results or ""),
            time.perf_counter() - started_at,
        )

        return {
            "validated_sql_query": validated_sql,
            "query_results": query_results or "",
        }
