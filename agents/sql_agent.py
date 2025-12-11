from langgraph.graph import StateGraph, END, START
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from typing import Literal
from agents.state import AgentState
from database.db_manager import DatabaseManager
from utils.prompts import (
    SQL_GENERATION_PROMPT, 
    CHART_TYPE_PROMPT, 
    INSIGHT_GENERATION_PROMPT,
    SUITABLE_CHARTS_PROMPT,
    INTENT_DETECTION_PROMPT,
    TABLE_ANALYSIS_PROMPT
)
from config.settings import settings

class SQLAgent:
    def __init__(self):
        self.db = DatabaseManager()
        self.llm = ChatGroq(
            model=settings.MODEL_NAME,
            temperature=settings.TEMPERATURE,
            groq_api_key=settings.GROQ_API_KEY
        )
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self.analyze_query)
        workflow.add_node("detect_intent", self.detect_intent)
        workflow.add_node("suggest_charts", self.suggest_charts)
        workflow.add_node("generate_sql", self.generate_sql)
        workflow.add_node("analyze_tables", self.analyze_tables)
        workflow.add_node("execute_sql", self.execute_sql)
        workflow.add_node("generate_insights", self.generate_insights)
        
        # Add edges
        workflow.add_edge(START, "analyze_query")
        workflow.add_edge("analyze_query", "detect_intent")
        workflow.add_edge("detect_intent", "suggest_charts")
        workflow.add_edge("suggest_charts", "generate_sql")
        workflow.add_conditional_edges(
            "generate_sql",
            self.should_retry,
            {
                "analyze": "analyze_tables",
                "retry": "generate_sql",
                "end": END
            }
        )
        workflow.add_edge("analyze_tables", "execute_sql")
        workflow.add_edge("execute_sql", "generate_insights")
        workflow.add_edge("generate_insights", END)
        
        return workflow.compile()
    
    def analyze_query(self, state: AgentState) -> AgentState:
        """Analyze user query to determine primary chart type"""
        schema = self.db.get_full_schema()
        
        messages = [
            SystemMessage(content=CHART_TYPE_PROMPT.format(schema=schema)),
            HumanMessage(content=state["query"])
        ]
        
        response = self.llm.invoke(messages)
        chart_type = response.content.strip().lower()
        
        # Default to bar chart if unclear
        if chart_type not in ["bar", "pie", "line"]:
            chart_type = "bar"
        
        state["chart_type"] = chart_type
        state["messages"].append(AIMessage(content=f"Primary chart type: {chart_type}"))
        return state
    
    def detect_intent(self, state: AgentState) -> AgentState:
        """Detect if query is about forecast or historical data"""
        messages = [
            SystemMessage(content=INTENT_DETECTION_PROMPT.format(query=state["query"])),
            HumanMessage(content=state["query"])
        ]
        
        response = self.llm.invoke(messages)
        intent = response.content.strip().lower()
        
        # Default to historical if unclear
        if intent not in ["forecast", "historical"]:
            intent = "historical"
        
        state["intent"] = intent
        state["messages"].append(AIMessage(content=f"Intent detected: {intent}"))
        return state
    
    def suggest_charts(self, state: AgentState) -> AgentState:
        """Suggest all suitable chart types for the query"""
        messages = [
            SystemMessage(content=SUITABLE_CHARTS_PROMPT.format(query=state["query"])),
            HumanMessage(content=state["query"])
        ]
        
        response = self.llm.invoke(messages)
        charts_str = response.content.strip().lower()
        
        # Parse comma-separated list
        suitable_charts = [c.strip() for c in charts_str.split(",") if c.strip() in ["bar", "pie", "line"]]
        
        # Default to primary chart type if parsing fails
        if not suitable_charts:
            suitable_charts = [state["chart_type"]]
        
        state["suitable_charts"] = suitable_charts
        state["messages"].append(AIMessage(content=f"Suitable charts: {suitable_charts}"))
        return state
    
    def generate_sql(self, state: AgentState) -> AgentState:
        """Generate SQL query from natural language"""
        schema = self.db.get_full_schema()
        
        messages = [
            SystemMessage(content=SQL_GENERATION_PROMPT.format(schema=schema)),
            HumanMessage(content=state["query"])
        ]
        
        if state.get("error"):
            messages.append(AIMessage(content=f"Previous error: {state['error']}. Please fix the query."))
        
        response = self.llm.invoke(messages)
        sql_query = response.content.strip().replace("``````", "").strip()
        
        state["sql_query"] = sql_query
        state["messages"].append(AIMessage(content=f"Generated SQL: {sql_query}"))
        return state
    
    def analyze_tables(self, state: AgentState) -> AgentState:
        """Analyze which tables are used and why"""
        schema = self.db.get_full_schema()
        
        messages = [
            SystemMessage(content=TABLE_ANALYSIS_PROMPT.format(
                sql_query=state["sql_query"],
                schema=schema
            )),
            HumanMessage(content=state["sql_query"])
        ]
        
        response = self.llm.invoke(messages)
        table_summary = response.content.strip()
        
        state["table_summary"] = {"summary": table_summary}
        state["messages"].append(AIMessage(content=f"Table analysis: {table_summary}"))
        return state
    
    def execute_sql(self, state: AgentState) -> AgentState:
        """Execute the generated SQL query"""
        try:
            results = self.db.execute_query(state["sql_query"])
            state["query_result"] = results
            state["error"] = None
            state["messages"].append(AIMessage(content=f"Query executed successfully. {len(results)} rows returned."))
        except Exception as e:
            state["error"] = str(e)
            state["retry_count"] = state.get("retry_count", 0) + 1
            state["messages"].append(AIMessage(content=f"Error: {str(e)}"))
        
        return state
    
    def generate_insights(self, state: AgentState) -> AgentState:
        """Generate textual insights from query results"""
        messages = [
            SystemMessage(content=INSIGHT_GENERATION_PROMPT),
            HumanMessage(content=f"Query: {state['query']}\n\nResults: {state['query_result']}")
        ]
        
        response = self.llm.invoke(messages)
        state["messages"].append(AIMessage(content=response.content))
        return state
    
    def should_retry(self, state: AgentState) -> Literal["analyze", "retry", "end"]:
        """Decide whether to retry SQL generation or proceed"""
        if state.get("error") and state.get("retry_count", 0) < settings.MAX_RETRIES:
            return "retry"
        elif state.get("error"):
            return "end"
        return "analyze"
    
    def run(self, query: str) -> AgentState:
        """Run the agent with a user query"""
        initial_state = {
            "messages": [],
            "query": query,
            "sql_query": "",
            "query_result": [],
            "chart_type": "bar",
            "error": None,
            "retry_count": 0,
            "table_summary": {},
            "suitable_charts": [],
            "intent": "historical"
        }
        
        return self.graph.invoke(initial_state)
