import plotly.express as px
import pandas as pd
from typing import List, Dict, Optional

class Visualizer:
    @staticmethod
    def create_chart(
        data: List[Dict],
        chart_type: str,
        title: str = "Results"
    ) -> Optional["px.pie"]:
        """Create appropriate chart based on chart_type."""
        if not data:
            return None

        df = pd.DataFrame(data)
        if df.empty or len(df.columns) == 0:
            return None

        chart_type = (chart_type or "bar").lower()

        if chart_type == "pie":
            fig = Visualizer._safe_pie(df, title)
            # If pie still cannot be built, fall back to bar
            if fig is None:
                return Visualizer._safe_bar(df, title)
            return fig
        elif chart_type == "line":
            return Visualizer._safe_line(df, title)
        else:  # default bar
            return Visualizer._safe_bar(df, title)

    @staticmethod
    def _safe_bar(df: pd.DataFrame, title: str):
        cols = list(df.columns)
        x_col = cols[0]
        y_col = cols[1] if len(cols) > 1 and pd.api.types.is_numeric_dtype(df[cols[1]]) else cols[0]
        fig = px.bar(df, x=x_col, y=y_col, title=title)
        fig.update_layout(height=400)
        return fig

    @staticmethod
    def _safe_line(df: pd.DataFrame, title: str):
        cols = list(df.columns)
        x_col = cols[0]
        y_col = cols[1] if len(cols) > 1 and pd.api.types.is_numeric_dtype(df[cols[1]]) else cols[0]
        fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
        fig.update_layout(height=400)
        return fig

    @staticmethod
    def _safe_pie(df: pd.DataFrame, title: str):
        cols = list(df.columns)

        # Need at least 2 columns for names + values [web:59][web:63]
        if len(cols) < 2:
            return None

        # Prefer first non‑numeric as label, first numeric as value
        name_col = None
        value_col = None

        for c in cols:
            if not pd.api.types.is_numeric_dtype(df[c]) and name_col is None:
                name_col = c
            if pd.api.types.is_numeric_dtype(df[c]) and value_col is None:
                value_col = c

        # Fallbacks if heuristic fails
        if name_col is None:
            name_col = cols[0]
        if value_col is None:
            # choose a different column than name_col if possible
            value_col = cols[1] if cols[1] != name_col else (cols[0] if len(cols) > 1 else cols[0])

        # Drop rows with non‑positive or NaN values to avoid weird pies
        df_valid = df[[name_col, value_col]].dropna()
        if df_valid.empty:
            return None

        try:
            fig = px.pie(
                df_valid,
                names=name_col,
                values=value_col,
                title=title,
            )
            fig.update_layout(height=400)
            return fig
        except Exception as e:
            # Log to console for debugging but don't break Streamlit
            print(f"Pie chart error: {e}")
            return None
