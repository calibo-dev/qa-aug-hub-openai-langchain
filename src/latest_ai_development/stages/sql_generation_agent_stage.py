from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.chains.sql_generation_agent_chain_builder import (
    build_sql_generation_agent_chain,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class SqlGenerationAgentStage(BaseStage):
    component_name = "sql_generation_chain"

    def __init__(self) -> None:
        self.chain = build_sql_generation_agent_chain()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        user_query = inputs.get("user_natural_language_query")
        metadata = inputs.get("ak_country_metadata")

        if not user_query:
            logger.error(
                "SQL generation stage validation failed | flow_run_id=%s | component=%s | missing=user_natural_language_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: user_natural_language_query")

        if not metadata:
            logger.error(
                "SQL generation stage validation failed | flow_run_id=%s | component=%s | missing=ak_country_metadata",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: ak_country_metadata")

        logger.debug(
            "SQL generation stage started | flow_run_id=%s | component=%s | query=%s",
            flow_run_id,
            self.component_name,
            user_query,
        )

        started_at = time.perf_counter()
        try:
            validated_sql = self.chain.invoke(
                {
                    "user_natural_language_query": user_query,
                    "ak_country_metadata": metadata,
                    "current_year": inputs.get("current_year", ""),
                    "knowledge_context": inputs.get("knowledge_context", ""),
                }
            )
        except Exception:
            logger.exception(
                "SQL generation stage execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        logger.debug(
            "SQL generation stage completed | flow_run_id=%s | component=%s | query_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(validated_sql) if isinstance(validated_sql, str) else len(str(validated_sql)),
            time.perf_counter() - started_at,
        )

        return {
            "user_natural_language_query": user_query,
            "validated_sql_query": validated_sql,
        }
