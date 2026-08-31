from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.chains.sql_generation_agent_chain_builder import build_sql_generation_chain
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class SqlGenerationAgentStage(BaseStage):
    component_name = "sql_generation_agent"

    def __init__(self) -> None:
        self.chain = build_sql_generation_chain()
        self.stage_cfg = get_stages_config()[self.component_name]

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        user_query = str(inputs.get("user_natural_language_query") or "").strip()
        metadata = str(inputs.get("ak_country_metadata") or "").strip()

        if not user_query:
            logger.error(
                "SQL Generation stage validation failed | flow_run_id=%s | component=%s | missing=user_natural_language_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: user_natural_language_query")

        if not metadata:
            logger.error(
                "SQL Generation stage validation failed | flow_run_id=%s | component=%s | missing=ak_country_metadata",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: ak_country_metadata")

        logger.debug(
            "SQL Generation stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        payload = {
            "user_natural_language_query": user_query,
            "ak_country_metadata": metadata,
            "current_year": inputs.get("current_year", ""),
            "knowledge_context": inputs.get("knowledge_context", ""),
        }

        started_at = time.perf_counter()
        try:
            validated_sql_query = self.chain.invoke(payload)
        except Exception:
            logger.exception(
                "SQL Generation stage failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        validated_sql_query = str(validated_sql_query).strip()

        if not validated_sql_query:
            logger.warning(
                "SQL Generation produced empty query | flow_run_id=%s | component=%s",
                flow_run_id,
                self.component_name,
            )

        logger.debug(
            "SQL Generation completed | flow_run_id=%s | component=%s | query_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(validated_sql_query),
            time.perf_counter() - started_at,
        )

        return {
            "validated_sql_query": validated_sql_query,
        }
