from typing import TypedDict, Annotated, List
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
    intent: str            # "historical" or "forecast"
