import streamlit as st
import pandas as pd
from agents.sql_agent import SQLAgent
from utils.visualizer import Visualizer
from config.settings import settings

# Page configuration
st.set_page_config(
    page_title="Conversational Sales Insights",
    page_icon="📊",
    layout="wide"
)

# Initialize agent
@st.cache_resource
def get_agent():
    return SQLAgent()

def display_metadata(result):
    """Display metadata in a structured format"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📊 Primary Chart", result.get("chart_type", "N/A").upper())
    
    with col2:
        intent = result.get("intent", "N/A")
        intent_emoji = "🔮" if intent == "forecast" else "📜"
        st.metric(f"{intent_emoji} Intent", intent.upper())
    
    with col3:
        suitable = result.get("suitable_charts", [])
        st.metric("✅ Suitable Charts", ", ".join([c.upper() for c in suitable]))
    
    # Table summary
    if result.get("table_summary", {}).get("summary"):
        st.info(f"**📋 Table Summary:** {result['table_summary']['summary']}")

def main():
    st.title("📊 Conversational Sales Insights - Northwind DB")
    st.markdown("Ask questions about sales data in natural language!")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.info(f"**Model:** {settings.MODEL_NAME}")
        
        st.header("💡 Example Queries")
        st.markdown("""
        **Sales Analysis:**
        - Show me total sales by product category
        - Which customers have the highest order values?
        - What are the top 5 best-selling products?
        
        **Trends & Time Series:**
        - Display sales trends over time as a line chart
        - Show monthly revenue for this year
        
        **Regional Analysis:**
        - Show me a pie chart of sales by region
        - Which region has the most customers?
        
        **Forecasting:**
        - Predict next month's sales
        - Give me sales projections for Q1
        
        **Product Insights:**
        - List products with low stock levels
        - Show me the most expensive products
        """)
        
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    # Initialize session state for chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display metadata
            if "metadata" in message and message["role"] == "assistant":
                display_metadata(message["metadata"])
            
            # Display SQL table
            if "data" in message and message["role"] == "assistant":
                with st.expander("📊 View SQL Results Table"):
                    df = pd.DataFrame(message["data"])
                    st.dataframe(df, use_container_width=True)
            
            # Display chart
            if "chart" in message:
                st.plotly_chart(message["chart"], use_container_width=True)
            
            # Display SQL query
            if "sql" in message and message["role"] == "assistant":
                with st.expander("🔍 View SQL Query"):
                    st.code(message["sql"], language="sql")
    
    # Chat input
    if prompt := st.chat_input("Ask about sales data... (e.g., 'Show me top 10 products by sales')"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("🤖 Analyzing query with Groq..."):
                try:
                    agent = get_agent()
                    result = agent.run(prompt)
                    
                    # Display error if any
                    if result.get("error"):
                        error_msg = f"❌ **Error:** {result['error']}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg
                        })
                    else:
                        # Get final insight message
                        insight = result["messages"][-1].content
                        st.markdown(insight)
                        
                        # Display metadata
                        metadata = {
                            "chart_type": result.get("chart_type"),
                            "intent": result.get("intent"),
                            "suitable_charts": result.get("suitable_charts", []),
                            "table_summary": result.get("table_summary", {})
                        }
                        display_metadata(metadata)
                        
                        # Display SQL results table
                        if result.get("query_result"):
                            with st.expander("📊 View SQL Results Table"):
                                df = pd.DataFrame(result["query_result"])
                                st.dataframe(df, use_container_width=True)
                        
                        # Create and display chart
                        chart = None
                        if result.get("query_result"):
                            viz = Visualizer()
                            chart = viz.create_chart(
                                result["query_result"],
                                result["chart_type"],
                                title=prompt
                            )
                            if chart:
                                st.plotly_chart(chart, use_container_width=True)
                        
                        # Show SQL query in expander
                        if result.get("sql_query"):
                            with st.expander("🔍 View SQL Query"):
                                st.code(result["sql_query"], language="sql")
                        
                        # Save message with all data
                        message_data = {
                            "role": "assistant",
                            "content": insight,
                            "sql": result.get("sql_query", ""),
                            "data": result.get("query_result", []),
                            "metadata": metadata
                        }
                        if chart:
                            message_data["chart"] = chart
                        
                        st.session_state.messages.append(message_data)
                
                except Exception as e:
                    error_msg = f"❌ **Unexpected Error:** {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })

if __name__ == "__main__":
    main()
