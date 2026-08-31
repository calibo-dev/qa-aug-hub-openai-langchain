# NOTE

- This document is provided as a **starter template only**.
- Customers must review, update, and validate this content to ensure it meets their **functional, security, compliance, and operational requirements** before deployment.

# LangChain Python Template for ak_country Querying

This repository implements a **FastAPI-based LangChain workflow** that answers ak_country data questions by composing metadata discovery, SQL generation, query execution, and friendly response synthesis. The workflow is wired to the **QaCountryAgenticTool** and a Snowflake connection provided via the generated runtime tool. The `/ask` endpoint accepts a single `user_natural_language_query` and returns a `user_friendly_response`—no output files are persisted in this template.

![Python](https://img.shields.io/badge/Python-black?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-black?logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-black)
![Snowflake](https://img.shields.io/badge/Snowflake-blue)

## 1. Project Structure and Flow

```
├── src/
│   └── latest_ai_development/
│       ├── config/
│       │   ├── workflow.yaml          # Workflow stage order, tracing, and execution settings
│       │   ├── stages.yaml            # Stage prompts, instructions, tool flags, and models
│       │   ├── validators.py          # Configuration validation including tracing metadata
│       │   └── settings.py            # Environment-based settings and runtime helpers
│       ├── agents/                    # Agent builders for tool stages
│       ├── chains/                    # LCEL chain builders for non-tool stages
│       ├── prompts/                   # Prompt builders and helpers for each stage
│       ├── stages/                    # Stage classes and central registry
│       ├── tools/                     # Generated tool wrappers (Snowflake, QaCountryAgenticTool)
│       ├── workflow.py                # Workflow controller and tracing integration
│       └── main.py                    # FastAPI app, endpoints, and entrypoint helpers
├── AGENTS.md                          # Workflow and stage documentation (mirrors README)
├── README.md                          # Overview, workflow contract, tools, and API usage
├── pyproject.toml                     # Python metadata and dependency declaration
├── .env.example                       # Environment variable examples for the generated tools
└── knowledge/                         # Sample knowledge assets referenced by prompts if configured
```

## 2. Workflow Overview: `ak_country_reference_workflow`

The workflow runs sequential stages that collaborate via a shared context dictionary. The final `/ask` response returns the `user_friendly_response` produced by the last stage. Outputs are **not saved to disk**—`execution.save_output` is `false` in `config/workflow.yaml`.

| Stage Name | Purpose | Inputs | Outputs | Instruments |
| --- | --- | --- | --- | --- |
| metadata_retrieval_agent | Discover metadata (databases, schemas, tables, columns) visible to the configured Snowflake role for ak_country references. | `user_natural_language_query` | `ak_country_metadata` | `QaCountryAgenticTool` metadata discovery modes |
| sql_generation_agent | Craft a validated SQL query that fulfills the user intent and adheres to governance guards. | `user_natural_language_query`, `ak_country_metadata` | `validated_sql_query` | Bedrock LLM (qwen.qwen3-coder-next primary, gpt-5.5-pro fallback) |
| query_execution_agent | Execute the validated SQL against Snowflake and return the raw rows. | `validated_sql_query` | `query_results` | `QaCountryAgenticTool` SQL execution |
| response_generation_agent | Produce a conversational summary referencing the executed results and original intent. | `query_results`, `user_natural_language_query` | `user_friendly_response` | Bedrock LLM (same models as the SQL generation stage) |

### Prompt and Model Highlights

- Every stage has curated system prompts, safety instructions, and structured output expectations defined in `config/stages.yaml`.
- The SQL generation and response stages share Bedrock models with explicit temperature overrides for consistency.
- Prompt helpers live under `src/latest_ai_development/prompts/prompt_builder.py`, which also centralizes system prompt composition and security rules.

## 3. API Usage

Submit a query via FastAPI:

```http
POST /ask
Content-Type: application/json

{
  "user_natural_language_query": "List Alaska’s five largest trading partners for seafood exports."
}
```

The API returns:

```json
{
  "user_friendly_response": "Based on the latest data..."
}
```

Each request emits a `flow_run_id` in the application logs to correlate with LangSmith traces when tracing is enabled.

## 4. Tooling

### QaCountryAgenticTool (generated via `rdbms-snowflake` skill)

<!-- BEGIN GENERATED TOOL: rdbms-snowflake:QACOUNTRYAGENTICTOOL -->
## Snowflake RDBMS Tool Configuration: `QaCountryAgenticTool`

This generated tool uses tool-specific Snowflake configuration with the prefix `QACOUNTRYAGENTICTOOL`.

The generated tool applies non-secret values from `supported_tools[].configuration` directly
as generated defaults. Runtime environment variables with the prefix `QACOUNTRYAGENTICTOOL` override
those non-secret defaults when provided. The PAT secret reference is always supplied only by
`QACOUNTRYAGENTICTOOL_PAT_SECRET`.

Generated default keys present: `account, database, host, schema, user, warehouse`.

Generated SQL execution is unrestricted by this tool. SQL is sent to Snowflake as provided,
and Snowflake permissions determine what succeeds.

```env
QACOUNTRYAGENTICTOOL_ACCOUNT=
QACOUNTRYAGENTICTOOL_USER=
QACOUNTRYAGENTICTOOL_PAT_SECRET=
QACOUNTRYAGENTICTOOL_WAREHOUSE=
QACOUNTRYAGENTICTOOL_DATABASE=
QACOUNTRYAGENTICTOOL_SCHEMA=
QACOUNTRYAGENTICTOOL_HOST=
```

`QACOUNTRYAGENTICTOOL_PAT_SECRET` is required at runtime and must contain the SecretsManager secret
name for this tool's Snowflake PAT. This value is intentionally not read from
`supported_tools[].configuration`. Do not store PAT secret names, PAT values, passwords,
tokens, private keys, or connection strings in source code or payloads.

The generated tool can discover authorized Snowflake metadata at runtime when called without
a query. Use metadata scopes such as `databases`, `schemas`, `tables`, and `columns` to
inspect allowed objects, then call the same tool with the required SQL query.

Static table schema is not required in the supported tool payload. The generated tool relies
on Snowflake metadata visible to the configured user.
<!-- END GENERATED TOOL: rdbms-snowflake:QACOUNTRYAGENTICTOOL -->

## 5. Setup & Dependencies

```bash
uv sync
PYTHONPATH=src uv run python -m latest_ai_development.main
```

Dependencies include:

- FastAPI + Uvicorn for the HTTP surface.
- LangChain (>=0.3.x) for workflows, prompts, agents, and chains.
- `snowflake-connector-python>=3.10.0` and `pandas>=2.0.0` for Snowflake integration and result handling.
- Bedrock model support for qwen.qwen3-coder-next and gpt-5.5-pro.

Required environment variables:

- `BEDROCK_AI_API_KEY_SECRET` (for SQL generation and response stages).
- Any additional provider secrets referenced in `config/stages.yaml` (OpenAI, Anthropic, etc.).
- `QACOUNTRYAGENTICTOOL_PAT_SECRET` and other `QACOUNTRYAGENTICTOOL_*` variables.
- `TRACING_BACKEND`, `LANGSMITH_API_KEY_SECRET`, `LANGCHAIN_API_KEY_SECRET`, and `LANGSMITH_PROJECT` for tracing.
- Standard FastAPI settings like `API_HOST`, `PORT`, and `LOG_LEVEL` from `src/latest_ai_development/config/settings.py`.

## 6. Tracing Behavior

- Enable LangSmith tracing by setting `TRACING_BACKEND=LANGSMITH`. The workflow and every stage emit traces under `tracing.workflow` and `tracing.stages` entries configured in `config/stages.yaml` and validated by `config/validators.py`.
- LangSmith API keys resolve through `LANGSMITH_API_KEY_SECRET` or `LANGCHAIN_API_KEY_SECRET`; no raw keys are stored in code.
- Use `LANGSMITH_PROJECT` to group workflow executions. Leave `TRACING_BACKEND` unset or set to `NONE` to disable tracing.

## 7. Validation & Guidance

- Run `python -m py_compile` on changed Python files and parse both YAML configs before releasing changes.
- Use `skills/template-validator-langchain/scripts/validate_langchain_template.py` for template-specific validation.
- Documentation reflects the current `ak_country_reference_workflow` stage contract and final `user_friendly_response` output.
