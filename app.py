import streamlit as st
import pandas as pd
from agents.sql_agent import SQLAgent
from utils.visualizer import Visualizer
from config.settings import settings

st.set_page_config(
    page_title="Conversational Sales Insights",
    page_icon="📊",
    layout="wide",
)

@st.cache_resource
def get_agent():
    return SQLAgent()

def main():
    st.title("📊 Conversational Sales Insights - Northwind DB")
    st.markdown("Ask questions about sales data in natural language!")
    
    with st.sidebar:
        st.header("Example Queries")
        st.markdown("""
        - Show me total sales by product category
        - Which customers have the highest order values?
        - Display sales trends over time as a line chart
        - Show me a pie chart of sales by region
        - What are the top 5 best-selling products?
        """)
        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "chart" in msg:
                st.plotly_chart(msg["chart"], use_container_width=True)
            if "data" in msg and msg["role"] == "assistant":
                with st.expander("SQL Results Table"):
                    df = pd.DataFrame(msg["data"])
                    st.dataframe(df, use_container_width=True)
            if "sql" in msg and msg["role"] == "assistant":
                with st.expander("View SQL Query"):
                    st.code(msg["sql"], language="sql")
    
    if prompt := st.chat_input("Ask about sales data..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Analyzing query..."):
                agent = get_agent()
                result = agent.run(prompt)
                
                if result.get("error"):
                    err = f"Error: {result['error']}"
                    st.error(err)
                    st.session_state.messages.append({"role": "assistant", "content": err})
                else:
                    insight = result["messages"][-1].content
                    st.markdown(insight)
                    
                    chart = None
                    if result.get("query_result"):
                        viz = Visualizer()
                        chart = viz.create_chart(result["query_result"], result["chart_type"], title=prompt)
                        if chart:
                            st.plotly_chart(chart, use_container_width=True)
                        with st.expander("SQL Results Table"):
                            df = pd.DataFrame(result["query_result"])
                            st.dataframe(df, use_container_width=True)
                    
                    if result.get("sql_query"):
                        with st.expander("View SQL Query"):
                            st.code(result["sql_query"], language="sql")
                    
                    msg_data = {
                        "role": "assistant",
                        "content": insight,
                        "sql": result.get("sql_query", ""),
                        "data": result.get("query_result", []),
                    }
                    if chart:
                        msg_data["chart"] = chart
                    st.session_state.messages.append(msg_data)

if __name__ == "__main__":
    main()
