import os
import re
import sqlite3
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env
load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
DB_PATH = "ecommerce.db"
MODEL_NAME = "qwen/qwen3.8-27b"


# -----------------------------------------------------------------------------
# Function 1: Schema Introspection
# Dynamically inspects tables, columns, and data types from SQLite
# -----------------------------------------------------------------------------
def get_database_schema() -> str:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Discover all user-created tables in SQLite
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cursor.fetchall()

    schema_statements = []
    for (tbl_name,) in tables:
        cursor.execute(f"PRAGMA table_info({tbl_name});")
        columns = cursor.fetchall()
        # Format as: column_name (DATA_TYPE)
        cols_formatted = [f"{col[1]} ({col[2]})" for col in columns]
        schema_statements.append(f"Table: {tbl_name}\nColumns: {', '.join(cols_formatted)}")

    conn.close()
    return "\n\n".join(schema_statements)


# -----------------------------------------------------------------------------
# Function 2: Tool Execution with Read-Only Safety Guardrails
# -----------------------------------------------------------------------------
def execute_safe_query(query: str):
    normalized = query.strip().upper()

    # Block destructive or state-modifying operations
    forbidden_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "REPLACE"]
    for word in forbidden_keywords:
        if re.search(rf"\b{word}\b", normalized):
            raise ValueError(f"Security Guardrail Alert: Operation '{word}' is forbidden. Read-only queries only.")

    # Enforce SELECT or WITH (common table expressions)
    if not (normalized.startswith("SELECT") or normalized.startswith("WITH")):
        raise ValueError("Invalid query structure: Only SELECT/WITH statements are permitted.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(query)

    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    rows = cursor.fetchall()
    conn.close()

    return columns, rows


# -----------------------------------------------------------------------------
# Function 3 & 4: ReAct Orchestration Loop
# -----------------------------------------------------------------------------
def run_sql_agent(user_question: str) -> dict:
    # 1. Retrieve current schema
    schema = get_database_schema()

    # 2. LLM Pass 1: Deterministic Text-to-SQL Generation
    sql_system_prompt = f"""You are a specialized SQLite query generator.
Database Schema:
{schema}

Guidelines:
1. Generate a single, syntactically correct SQLite SELECT query that directly answers the user's question.
2. If joining tables, use appropriate foreign keys.
3. For text filtering (e.g. city names, status values), perform case-insensitive comparison using UPPER() (e.g. UPPER(status) = 'DELIVERED') or LIKE.
4. Enclose ONLY the SQL query within a ```sql ... ``` markdown code block.
5. Do NOT include markdown text, greetings, notes, or explanations outside the code fence.
"""

    sql_completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": sql_system_prompt},
            {"role": "user", "content": user_question}
        ],
        temperature=0.0  # Zero temperature for deterministic syntax
    )

    raw_sql_response = sql_completion.choices[0].message.content

    # Extract the clean SQL text from the code fence
    sql_match = re.search(r"```(?:sql)?\s*(.*?)\s*```", raw_sql_response, re.DOTALL)
    sql_query = sql_match.group(1).strip() if sql_match else raw_sql_response.strip()

    # 3. Tool Execution Phase
    try:
        columns, rows = execute_safe_query(sql_query)
        structured_data = {"columns": columns, "rows": rows}
    except Exception as err:
        return {
            "question": user_question,
            "generated_sql": sql_query,
            "error": str(err),
            "summary": f"Query execution halted: {str(err)}"
        }

    # 4. LLM Pass 2: Executive Natural Language Synthesis
    synthesis_prompt = f"""You are an executive business analytics assistant.
User Question: "{user_question}"
SQL Query Executed: {sql_query}
Database Result Set: {structured_data}

Provide an articulate, concise business summary answering the question based directly on the returned data.
Include specific numbers, names, and key metrics. Keep it within 1 to 3 sentences."""

    summary_completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": synthesis_prompt}],
        temperature=0.2
    )

    executive_summary = summary_completion.choices[0].message.content

    return {
        "question": user_question,
        "generated_sql": sql_query,
        "results": structured_data,
        "summary": executive_summary
    }


# -----------------------------------------------------------------------------
# Quick CLI Verification Test
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    test_prompt = "Which customers in Hyderabad have spent the most on delivered orders?"
    print(f"\n[Test Prompt]: {test_prompt}")
    print("=" * 60)

    output = run_sql_agent(test_prompt)

    print("\n[1. Generated SQL Query]:")
    print(output["generated_sql"])

    print("\n[2. Database Rows Retrieved]:")
    print("Columns:", output["results"]["columns"])
    print("Rows:   ", output["results"]["rows"])

    print("\n[3. Executive AI Summary]:")
    print(output["summary"])
    print("=" * 60)