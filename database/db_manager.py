from sqlalchemy import create_engine, text, inspect
from typing import List, Dict, Any
from config.settings import settings

class DatabaseManager:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DATABASE_PATH
        # SQLite connection
        self.engine = create_engine(f"sqlite:///{self.db_path}")

    def _ensure_single_statement(self, query: str) -> str:
        """
        SQLite (via SQLAlchemy) only allows executing one statement at a time.
        If the LLM returns multiple SELECTs separated by ';', keep only the first.
        """
        if not query:
            raise Exception("Empty SQL query.")

        # Split on ';' and take first non-empty part
        parts = [p.strip() for p in query.split(";") if p.strip()]
        if not parts:
            raise Exception("Empty SQL query after cleaning.")
        return parts[0]

    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute SQL query and return results as list of dicts.
        Enforces a single statement for SQLite.
        """
        single_query = self._ensure_single_statement(query)

        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(single_query))
                columns = result.keys()
                return [dict(zip(columns, row)) for row in result.fetchall()]
        except Exception as e:
            # Surface a clean message up to the app
            raise Exception(f"Query execution failed: {str(e)}")

    def get_table_names(self) -> List[str]:
        """Get all table names in the database."""
        inspector = inspect(self.engine)
        return inspector.get_table_names()

    def get_table_schema(self, table_name: str) -> str:
        """Get schema information for a specific table."""
        inspector = inspect(self.engine)
        columns = inspector.get_columns(table_name)
        schema = f"Table: {table_name}\nColumns:\n"
        for col in columns:
            schema += f"  - {col['name']} ({col['type']})\n"
        return schema

    def get_full_schema(self) -> str:
        """Get complete database schema as a human-readable string."""
        tables = self.get_table_names()
        full_schema = "Database Schema:\n\n"
        for table in tables:
            full_schema += self.get_table_schema(table) + "\n"
        return full_schema
