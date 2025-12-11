from typing import TypedDict, Annotated, List, Dict
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """State object for the SQL agent workflow"""
    messages: Annotated[List, add_messages]
    query: str
    sql_query: str
    query_result: List[dict]
    chart_type: str
    error: str
    retry_count: int
    table_summary: Dict[str, str]  # NEW: Summary of tables used
    suitable_charts: List[str]      # NEW: List of suitable chart types
    intent: str                     # NEW: forecast or historical
