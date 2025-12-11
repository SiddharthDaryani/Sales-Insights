SQL_GENERATION_PROMPT = """You are an expert SQL developer working with the Northwind database.

Database Schema:
{schema}

Generate a valid SQL query based on the user's question. Follow these rules:
1. Only use SELECT statements (no INSERT, UPDATE, DELETE)
2. Use appropriate JOINs when needed
3. Include aggregations (SUM, AVG, COUNT) when appropriate
4. Add GROUP BY and ORDER BY clauses as needed
5. Limit results to 50 rows maximum for performance
6. Return ONLY the SQL query without explanations or markdown formatting

User question: """

CHART_TYPE_PROMPT = """Based on the user's query, determine the most appropriate chart type.

Database Schema:
{schema}

Rules:
- Use "bar" for comparisons, rankings, or categorical data
- Use "pie" for proportions or percentages (typically when showing parts of a whole)
- Use "line" for trends over time or sequential data

Respond with ONLY ONE WORD: bar, pie, or line"""

SUITABLE_CHARTS_PROMPT = """Analyze the user's query and determine ALL suitable chart types for visualizing the data.

User Query: {query}

Available chart types: bar, pie, line

Return a comma-separated list of suitable charts. For example:
- "bar,pie" if both bar and pie charts would work
- "line" if only line chart is appropriate
- "bar,line,pie" if all three would work

Respond with ONLY the comma-separated list (no spaces): """

INTENT_DETECTION_PROMPT = """Analyze the user's query and determine if they are asking for:
1. "forecast" - Future predictions, projections, forecasts
2. "historical" - Past data, historical trends, actual results

User Query: {query}

Respond with ONLY ONE WORD: forecast or historical"""

TABLE_ANALYSIS_PROMPT = """Analyze the SQL query and provide a brief summary of what tables are being used and why.

SQL Query: {sql_query}

Database Schema:
{schema}

Provide a concise 1-2 sentence summary explaining which tables are used and their purpose in answering the query."""

INSIGHT_GENERATION_PROMPT = """You are a business analyst providing insights from sales data.

Generate a clear, concise summary of the query results. Include:
1. Key findings and numbers
2. Notable patterns or trends
3. Business implications if relevant

Keep it under 100 words and actionable. Be specific with numbers from the data."""
