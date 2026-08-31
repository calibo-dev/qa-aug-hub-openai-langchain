# Workflow and Agent Documentation

## Overview

The application runs `ak_country_reference_workflow`, a four-stage LangChain workflow exposed through a FastAPI `/ask` endpoint. Each stage either calls a tool-backed agent or an LCEL chain. Inputs propagate through a shared context dictionary so downstream stages can consume prior outputs. Outputs are not persisted to disk; the workflow returns the final `user_friendly_response` in the API response.

## Stage Details

| Stage | Type | Inputs | Outputs | Description |
| --- | --- | --- | --- | --- |
| metadata_retrieval_agent | Agent (QaCountryAgenticTool) | `user_natural_language_query` | `ak_country_metadata` | Discovers Snowflake metadata (databases, schemas, tables, columns) relevant to the user query. |
| sql_generation_agent | LCEL Chain (Bedrock models) | `user_natural_language_query`, `ak_country_metadata` | `validated_sql_query` | Crafts a safe, intent-aligned SQL statement using Bedrock models with structured prompt guidance. |
| query_execution_agent | Agent (QaCountryAgenticTool) | `validated_sql_query` | `query_results` | Executes the SQL statement against Snowflake and returns the rows. |
| response_generation_agent | LCEL Chain (Bedrock models) | `query_results`, `user_natural_language_query` | `user_friendly_response` | Summarizes results in a user-friendly manner, referencing the original question. |

## Agent and Chain Implementation Notes

- Agent builders (`metadata_retrieval_agent_agent_builder.py`, `query_execution_agent_agent_builder.py`) filter available tools via the shared agent utilities and bind QaCountryAgenticTool to ensure only assigned tools run.
- Chain builders (`sql_generation_agent_chain_builder.py`, `response_generation_agent_chain_builder.py`) construct ChatPromptTemplate → LLM → parser LCEL pipelines, passing stage-specific prompts, format instructions, and prior stage outputs.
- Prompt builders (`src/latest_ai_development/prompts/prompt_builder.py`) centralize system prompt assembly, security rules, and structured helper templates for each stage.
- Stage classes in `src/latest_ai_development/stages/` inherit from `BaseStage`, validate canonical inputs, invoke their builder, and return deterministic output dictionaries.

## Tool Integration

The only runtime tool coupled to this workflow is `QaCountryAgenticTool`, generated via the `rdbms-snowflake` skill. It handles both metadata discovery and SQL execution inside the metadata and query execution stages. The tool wiring appears in `src/latest_ai_development/tools/tool_registry.py` and its module implements the operations exposed to the agents.

## Execution Flow

1. FastAPI receives `/ask` with `user_natural_language_query`.
2. `LatestAiDevelopmentWorkflow` orchestrates the four stages in `config/workflow.yaml` order, tracing each invocation when LangSmith is enabled.
3. Each stage injects inputs into the shared context dictionary and retrieves required values by canonical keys.
4. Final output from the response generation stage (`user_friendly_response`) is returned via `/ask`.

## Observability and Tracing

- Tracing is configured in `config/stages.yaml` under the reserved `tracing` key. LangSmith traces include workflow-level metadata and stage-level inputs/outputs.
- Environment variables: `TRACING_BACKEND`, `LANGSMITH_API_KEY_SECRET`, `LANGCHAIN_API_KEY_SECRET`, and `LANGSMITH_PROJECT`.
- Every API request logs a `flow_run_id` for correlation with trace records.

## API Contract

`POST /ask`
- Request body: `{ "user_natural_language_query": "..." }`
- Response body: `{ "user_friendly_response": "..." }`

There are no persisted output files; the API response is the canonical workflow result.
