# AI-Powered Data Analyst Agent

A local, interactive data-analysis assistant built with Streamlit and DuckDB. Upload a CSV, inspect its schema, ask questions in plain language, and run read-only SQL against the uploaded data. The app includes a deterministic question-to-SQL starter layer and an optional OpenAI-compatible LLM integration.

## Features
- Upload CSV files and preview rows.
- Inspect column names and inferred data types.
- Ask common analytical questions (row count, averages, totals, grouped summaries).
- Execute read-only SQL queries in DuckDB.
- Optional natural-language-to-SQL generation through an LLM API.
- Export query results to CSV.

## Stack
Python, Streamlit, DuckDB, pandas. Optional LLM support uses the OpenAI Python SDK and an API key supplied through an environment variable.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
On Windows, activate with `.venv\\Scripts\\activate`.

## Optional LLM configuration
Set `OPENAI_API_KEY` in your environment to enable generated SQL:
```bash
export OPENAI_API_KEY="your_key_here"
```
Never commit API keys. Without a key, the app still supports SQL editing and a few guided query templates.

## Safety
Queries are restricted to read-only SELECT/WITH statements and run against a temporary in-memory DuckDB connection. Treat LLM-generated SQL as a draft: review it before execution, especially when datasets contain sensitive information.

## Example questions
- How many rows are in this dataset?
- Show the average value of each numeric column.
- What are the top 10 categories by total sales?
- Show total revenue by region.

## Limitations
The built-in natural-language templates handle common patterns only. Complex questions may require manually editing SQL or enabling an LLM. The app is a portfolio prototype, not a production data-governance platform.
