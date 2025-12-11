import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict

class Visualizer:
    @staticmethod
    def create_chart(data: List[Dict], chart_type: str, title: str = "Results"):
        """Create appropriate chart based on chart_type"""
        if not data:
            return None
        
        df = pd.DataFrame(data)
        
        if chart_type == "bar":
            return Visualizer._create_bar_chart(df, title)
        elif chart_type == "pie":
            return Visualizer._create_pie_chart(df, title)
        elif chart_type == "line":
            return Visualizer._create_line_chart(df, title)
        else:
            return Visualizer._create_bar_chart(df, title)
    
    @staticmethod
    def _create_bar_chart(df: pd.DataFrame, title: str):
        """Create bar chart from dataframe"""
        x_col = df.columns[0]
        y_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        fig = px.bar(df, x=x_col, y=y_col, title=title)
        fig.update_layout(height=400, showlegend=False)
        return fig
    
    @staticmethod
    def _create_pie_chart(df: pd.DataFrame, title: str):
        """Create pie chart from dataframe"""
        names_col = df.columns[0]
        values_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        fig = px.pie(df, names=names_col, values=values_col, title=title)
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def _create_line_chart(df: pd.DataFrame, title: str):
        """Create line chart from dataframe"""
        x_col = df.columns[0]
        y_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
        fig.update_layout(height=400)
        return fig
