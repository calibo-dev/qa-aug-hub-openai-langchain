from __future__ import annotations

from typing import List, Type

from langchain_core.tools import BaseTool

from latest_ai_development.tools.custom_tool import search_tool
from latest_ai_development.tools.qacountryagentictool import QaCountryAgenticTool

_STAGE_TOOL_FACTORIES: dict[str, list[Type[BaseTool]]] = {
    "metadata_retrieval_agent": [QaCountryAgenticTool],
    "query_execution_agent": [QaCountryAgenticTool],
}

_DEFAULT_TOOLS: list[BaseTool] = [
    search_tool,
    QaCountryAgenticTool(),
]


def get_tools(stage_name: str | None = None) -> List[BaseTool]:
    """
    Return the list of tools available to the workflow or to a specific stage.
    """

    if stage_name:
        factories = _STAGE_TOOL_FACTORIES.get(stage_name, [])
        return [factory() for factory in factories]

    return list(_DEFAULT_TOOLS)
