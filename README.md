\# Autonomous Text-to-SQL Analytics Agent



An enterprise-ready AI Agent built with Python, Flask, and Groq (Qwen-27B) that translates natural language business questions into safe, executable SQLite queries, executes them against relational databases, and returns synthesized executive insights.



\## Architecture \& ReAct Loop

1\. \*\*Dynamic Schema Introspection:\*\* Inspects SQLite system catalogs (`sqlite\_master`, `PRAGMA table\_info`) at runtime to construct context-aware prompts without hardcoded schemas.

2\. \*\*Text-to-SQL Synthesis:\*\* Converts natural language questions into syntactically valid SQLite queries using few-shot prompt constraints and case-insensitive matching (`UPPER()`).

3\. \*\*Execution Guardrails:\*\* Analyzes queries before execution to block destructive operations (`DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`), strictly enforcing read-only `SELECT` / `WITH` access.

4\. \*\*Natural Language Synthesis:\*\* Feeds raw relational tabular data back to the LLM to produce concise, executive-level metric summaries.

5\. \*\*Full-Stack Interface:\*\* Built on a Flask backend exposing a REST API (`/api/agent/query`) and an interactive frontend dashboard.



\## Tech Stack

\- \*\*Backend:\*\* Python 3.11, Flask, REST APIs

\- \*\*Database:\*\* SQLite

\- \*\*LLM Engine:\*\* Groq API (`qwen/qwen3.8-27b`)

\- \*\*Frontend:\*\* HTML5, Bootstrap 5, JavaScript (Fetch API)



\## Setup \& Local Run

1\. Clone the repository:

&#x20;  ```bash

&#x20;  git clone \[https://github.com/Bharathrayi/autonomous-sql-ai-agent.git](https://github.com/Bharathrayi/autonomous-sql-ai-agent.git)

&#x20;  cd autonomous-sql-ai-agent

