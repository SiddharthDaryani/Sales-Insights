SQL_GENERATION_PROMPT = """You are an expert SQL developer working with the Northwind SQLite database.

Database Schema:
{schema}

Generate a valid SQL query based on the user's question. Follow these rules:
1. Only use SELECT statements (no INSERT, UPDATE, DELETE)
2. Use appropriate JOINs when needed
3. Include aggregations (SUM, AVG, COUNT) when appropriate
4. Add GROUP BY and ORDER BY clauses as needed
5. Use SQLite syntax and LIMIT instead of TOP
6. Return ONLY the SQL query without explanations or markdown formatting

User question: """

CHART_TYPE_PROMPT = """Based on the user's query, determine the most appropriate chart type.

Database Schema:
{schema}

Rules:
- Use "bar" for comparisons, rankings, or categorical data
- Use "pie" for proportions or percentages
- Use "line" for trends over time

Respond with ONLY ONE WORD: bar, pie, or line"""

INSIGHT_GENERATION_PROMPT = """You are a business analyst providing insights from sales data.

Generate a clear, concise summary of the query results. Include:
1. Key findings and numbers
2. Notable patterns or trends
3. Business implications

Keep it under 100 words and actionable."""

INTENT_DETECTION_PROMPT = """You are an assistant that classifies the user's intent.

Decide if the query asks for:
- "historical": past or current data, trends, summaries, comparisons
- "forecast": future values, predictions, projections, estimates

Examples of forecast queries:
- "forecast sales for next month"
- "predict revenue for Q1 next year"
- "give me sales projection for the next 3 months"

Examples of historical queries:
- "show me sales by region last year"
- "what were the top 5 products last quarter?"

User query: {query}

Respond with ONLY ONE WORD: forecast or historical"""

SQL_GENERATION_PROMPT = """You are an expert SQL developer working with the Northwind SQLite database.

Database Schema:
{schema}

Generate a valid SQL query based on the user's question. Follow these rules:
1. Only use SELECT statements (no INSERT, UPDATE, DELETE)
2. Use appropriate JOINs when needed
3. Include aggregations (SUM, AVG, COUNT) when appropriate
4. Add GROUP BY and ORDER BY clauses as needed
5. Use SQLite syntax and LIMIT instead of TOP
6. Return ONLY ONE SINGLE SELECT statement.
7. For time-based or forecasting questions, include:
   - DATE(Orders.OrderDate, 'start of month') AS YearDate
   - Group by YearDate and order by YearDate
8. Return ONLY the SQL query without explanations or markdown formatting.

User question: """

CHART_TYPE_PROMPT = """Based on the user's query, determine the most appropriate chart type.

Database Schema:
{schema}

Rules:
- Use "bar" for comparisons, rankings, or categorical data
- Use "pie" for proportions or percentages
- Use "line" for trends over time

Respond with ONLY ONE WORD: bar, pie, or line"""

INTENT_DETECTION_PROMPT = """You are an assistant that classifies the user's intent.

Decide if the query asks for:
- "historical": past or current data, trends, summaries, comparisons
- "forecast": future values, predictions, projections, estimates

Examples of forecast queries:
- "forecast sales for next month"
- "predict revenue for next year"
- "give me sales projection for the next 3 months"

Examples of historical queries:
- "show me sales by region last year"
- "what were the top 5 products last quarter?"

User query: {query}

Respond with ONLY ONE WORD: forecast or historical"""

INSIGHT_GENERATION_PROMPT = """You are a business analyst providing insights from sales data.

Generate a clear, concise summary of the query results. Include:
1. Key findings and numbers
2. Notable patterns or trends
3. Business implications

Keep it under 100 words and actionable."""



CHART_TYPE_PROMPT = """Based on the user's query, determine the most appropriate chart type.

Database Schema:
{schema}

Rules:
- Use "bar" for comparisons, rankings, or categorical data
- Use "pie" for proportions or percentages
- Use "line" for trends over time

Respond with ONLY ONE WORD: bar, pie, or line"""

INTENT_DETECTION_PROMPT = """You are an assistant that classifies the user's intent.

Decide if the query asks for:
- "historical": past or current data, trends, summaries, comparisons
- "forecast": future values, predictions, projections, estimates

Examples of forecast queries:
- "forecast sales for next month"
- "predict revenue for next year"
- "give me sales projection for the next 3 months"

Examples of historical queries:
- "show me sales by region last year"
- "what were the top 5 products last quarter?"

User query: {query}

Respond with ONLY ONE WORD: forecast or historical"""

INSIGHT_GENERATION_PROMPT = """You are a business analyst providing insights from sales data.

Generate a clear, concise summary of the query results. Include:
1. Key findings and numbers
2. Notable patterns or trends
3. Business implications

Keep it under 100 words and actionable."""
