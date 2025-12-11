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
    INTENT_DETECTION_PROMPT,
)
from utils.forecast import advanced_forecast
from config.settings import settings
import pandas as pd


class SQLAgent:
    def __init__(self):
        self.db = DatabaseManager()
        self.llm = ChatGroq(
            model=settings.MODEL_NAME,
            temperature=settings.TEMPERATURE,
            groq_api_key=settings.GROQ_API_KEY,
        )
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("detect_intent", self.detect_intent)
        workflow.add_node("analyze_query", self.analyze_query)
        workflow.add_node("generate_sql", self.generate_sql)
        workflow.add_node("execute_sql", self.execute_sql)
        workflow.add_node("maybe_forecast", self.maybe_forecast)
        workflow.add_node("generate_insights", self.generate_insights)

        workflow.add_edge(START, "detect_intent")
        workflow.add_edge("detect_intent", "analyze_query")
        workflow.add_edge("analyze_query", "generate_sql")
        workflow.add_conditional_edges(
            "generate_sql",
            self.should_retry,
            {"execute": "execute_sql", "retry": "generate_sql", "end": END},
        )
        workflow.add_edge("execute_sql", "maybe_forecast")
        workflow.add_edge("maybe_forecast", "generate_insights")
        workflow.add_edge("generate_insights", END)

        return workflow.compile()

    # ---------- intent & chart type ----------

    def detect_intent(self, state: AgentState) -> AgentState:
        """Classify query as historical or forecast."""
        messages = [
            SystemMessage(content=INTENT_DETECTION_PROMPT.format(query=state["query"])),
            HumanMessage(content=state["query"]),
        ]
        resp = self.llm.invoke(messages)
        label = resp.content.strip().lower()
        if label not in ["historical", "forecast"]:
            label = "historical"
        state["intent"] = label
        state["messages"].append(AIMessage(content=f"Intent: {label}"))
        return state

    def analyze_query(self, state: AgentState) -> AgentState:
        """Infer a suitable chart type (bar/pie/line)."""
        schema = self.db.get_full_schema()
        messages = [
            SystemMessage(content=CHART_TYPE_PROMPT.format(schema=schema)),
            HumanMessage(content=state["query"]),
        ]
        resp = self.llm.invoke(messages)
        chart_type = resp.content.strip().lower()
        if chart_type not in ["bar", "pie", "line"]:
            chart_type = "bar"
        state["chart_type"] = chart_type
        state["messages"].append(AIMessage(content=f"Detected chart type: {chart_type}"))
        return state

    # ---------- SQL generation & execution ----------

    def generate_sql(self, state: AgentState) -> AgentState:
        """Generate a single SQLite SELECT statement."""
        schema = self.db.get_full_schema()
        messages = [
            SystemMessage(content=SQL_GENERATION_PROMPT.format(schema=schema)),
            HumanMessage(content=state["query"]),
        ]
        if state.get("error"):
            messages.append(
                AIMessage(content=f"Previous error: {state['error']}. Please fix the query.")
            )
        resp = self.llm.invoke(messages)
        sql_query = resp.content.strip().replace("``````", "").strip()
        state["sql_query"] = sql_query
        state["messages"].append(AIMessage(content=f"Generated SQL: {sql_query}"))
        return state

    def execute_sql(self, state: AgentState) -> AgentState:
        """Run SQL against Northwind DB and store rows."""
        try:
            results = self.db.execute_query(state["sql_query"])
            state["query_result"] = results
            state["error"] = None
            state["messages"].append(
                AIMessage(content=f"Query executed successfully. {len(results)} rows returned.")
            )
        except Exception as e:
            state["error"] = str(e)
            state["retry_count"] = state.get("retry_count", 0) + 1
            state["messages"].append(AIMessage(content=f"Error: {str(e)}"))
        return state

    # ---------- ML-based forecasting step ----------

    def maybe_forecast(self, state: AgentState) -> AgentState:
        """
        If intent is forecast, run Exponential Smoothing time-series model
        and replace query_result with historical + forecast data.
        """
        if state.get("intent") != "forecast":
            return state

        rows = state.get("query_result") or []
        if not rows:
            return state

        df = pd.DataFrame(rows)

        # Prefer an explicit YearDate column if the SQL created it
        date_col = None
        if "YearDate" in df.columns:
            try:
                df["YearDate"] = pd.to_datetime(df["YearDate"])
                date_col = "YearDate"
            except Exception:
                date_col = None

        # Otherwise, look for any datetime column
        if date_col is None:
            for c in df.columns:
                if pd.api.types.is_datetime64_any_dtype(df[c]):
                    date_col = c
                    break

        # As a last resort, try parsing the first column as date
        if date_col is None and len(df.columns) > 0:
            c = df.columns[0]
            try:
                parsed = pd.to_datetime(df[c])
                if parsed.notna().mean() > 0.5:
                    df[c] = parsed
                    date_col = c
            except Exception:
                pass

        numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        if date_col is None or not numeric_cols:
            state["messages"].append(
                AIMessage(
                    content="Not enough time-series structure to run a forecast model; showing historical data only."
                )
            )
            return state

        value_col = numeric_cols[0]

        # Use advanced ML-based forecast
        forecast_df = advanced_forecast(
            df.to_dict(orient="records"),
            date_col=date_col,
            value_col=value_col,
            periods=12,   # forecast next 12 months
            freq="M",     # monthly
        )

        if forecast_df.empty:
            state["messages"].append(
                AIMessage(
                    content="Not enough historical points to build a robust forecast; showing historical data only."
                )
            )
            return state

        state["query_result"] = forecast_df.to_dict(orient="records")
        state["chart_type"] = "line"   # time-series → line chart
        state["messages"].append(
            AIMessage(content="Forecast generated using Exponential Smoothing time-series model on monthly sales data.")
        )
        return state

    # ---------- insights & retry ----------

    def generate_insights(self, state: AgentState) -> AgentState:
        """Summarise either historical or forecasted results."""
        messages = [
            SystemMessage(content=INSIGHT_GENERATION_PROMPT),
            HumanMessage(
                content=f"Intent: {state.get('intent', 'historical')}\n\nQuery: {state['query']}\n\nResults: {state['query_result']}"
            ),
        ]
        resp = self.llm.invoke(messages)
        state["messages"].append(AIMessage(content=resp.content))
        return state

    def should_retry(self, state: AgentState) -> Literal["execute", "retry", "end"]:
        if state.get("error") and state.get("retry_count", 0) < settings.MAX_RETRIES:
            return "retry"
        elif state.get("error"):
            return "end"
        return "execute"

    def run(self, query: str) -> AgentState:
        """Entry point called from app.py."""
        init = {
            "messages": [],
            "query": query,
            "sql_query": "",
            "query_result": [],
            "chart_type": "bar",
            "error": None,
            "retry_count": 0,
            "intent": "historical",
        }
        return self.graph.invoke(init)
