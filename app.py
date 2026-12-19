"""Streamlit data analyst assistant using DuckDB and optional LLM SQL generation."""
import os
import re
import streamlit as st
import duckdb
import pandas as pd

st.set_page_config(page_title="AI Data Analyst Agent", page_icon="📊", layout="wide")
st.title("📊 AI-Powered Data Analyst Agent")
st.caption("Upload a CSV, explore its schema, ask a question, and run read-only SQL.")

uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
if uploaded is None:
    st.info("Upload a CSV to begin. A small sales, customer, or operations dataset works well.")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as exc:
    st.error(f"Could not read the CSV: {exc}")
    st.stop()

if df.empty:
    st.warning("The uploaded file has no rows.")
    st.stop()

con = duckdb.connect(database=":memory:")
con.register("uploaded_data", df)
st.subheader("Dataset overview")
c1, c2, c3 = st.columns(3)
c1.metric("Rows", f"{len(df):,}")
c2.metric("Columns", f"{len(df.columns):,}")
c3.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
with st.expander("Preview data and schema", expanded=True):
    st.dataframe(df.head(20), use_container_width=True)
    schema = pd.DataFrame({"column": df.columns, "data_type": df.dtypes.astype(str).values,
                           "missing_values": df.isna().sum().values})
    st.dataframe(schema, use_container_width=True)

st.subheader("Ask a data question")
question = st.text_input("Question", placeholder="Example: show the top 10 rows")
sql_default = "SELECT * FROM uploaded_data LIMIT 10;"
if question:
    q = question.lower()
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if any(term in q for term in ["how many rows", "row count", "number of rows"]):
        sql_default = "SELECT COUNT(*) AS row_count FROM uploaded_data;"
    elif "average" in q and numeric_cols:
        col = numeric_cols[0]
        safe_alias = re.sub(r"\\W+", "_", col)
        sql_default = f'SELECT AVG("{col}") AS average_{safe_alias} FROM uploaded_data;'
    elif any(term in q for term in ["top 10", "first 10", "show 10"]):
        sql_default = "SELECT * FROM uploaded_data LIMIT 10;"
    elif "total" in q and numeric_cols:
        col = numeric_cols[0]
        safe_alias = re.sub(r"\\W+", "_", col)
        sql_default = f'SELECT SUM("{col}") AS total_{safe_alias} FROM uploaded_data;'

    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI
            client = OpenAI()
            prompt = (
                "Write one DuckDB SQL query for the registered table uploaded_data. "
                "Use only columns in this schema. Return SQL only. Only SELECT or WITH is allowed. "
                f"Schema: {schema.to_dict(orient='records')}\nQuestion: {question}"
            )
            response = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[{"role":"system","content":"You write safe, read-only DuckDB SQL."},
                          {"role":"user","content":prompt}],
                temperature=0
            )
            generated = response.choices[0].message.content or ""
            generated = re.sub(r"^\s*```sql|\s*```\s*$", "", generated.strip(), flags=re.I)
            if generated:
                sql_default = generated
        except Exception as exc:
            st.warning(f"LLM generation unavailable; using a starter query instead. Details: {exc}")

sql = st.text_area("Review or edit SQL", value=sql_default, height=130)
if st.button("Run query", type="primary"):
    statement = sql.strip().rstrip(";")
    if not re.match(r"^(SELECT|WITH)\b", statement, flags=re.I):
        st.error("Only SELECT or WITH queries are allowed.")
    elif ";" in statement:
        st.error("Please run one SQL statement at a time.")
    else:
        try:
            result = con.execute(statement).df()
            st.success(f"Query returned {len(result):,} row(s).")
            st.dataframe(result, use_container_width=True)
            st.download_button("Download results as CSV", result.to_csv(index=False).encode("utf-8"),
                               file_name="query_results.csv", mime="text/csv")
        except Exception as exc:
            st.error(f"Query failed: {exc}")

con.close()
