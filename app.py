
import streamlit as st
import pandas as pd

from agent.langgraph_workflow import run_langgraph
from database.connection import get_connection
from database.schema_loader import load_database_schema


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="🤖",
    layout="wide"
)


# ==================================
# LOAD DATABASE SCHEMA
# ==================================

@st.cache_data(ttl=300)
def get_schema():
    return load_database_schema()


# ==================================
# SIDEBAR - DATASET EXPLORER
# ==================================

st.sidebar.title("🗄️ Dataset Explorer")

st.sidebar.caption("SQL Server Database")

st.sidebar.info("DataWarehouseAnalytics")

try:

    schema = get_schema()
    tables = schema["tables"]

    st.sidebar.success("Database schema loaded")

    table_names = list(tables.keys())

    selected_table = st.sidebar.selectbox(
        "Select a table",
        table_names
    )

    if selected_table:

        st.sidebar.markdown("---")

        st.sidebar.subheader("Table Structure")

        columns = tables[selected_table]

        column_data = [
            {
                "Column": column["column"],
                "Data Type": column["data_type"]
            }
            for column in columns
        ]

        st.sidebar.dataframe(
            pd.DataFrame(column_data),
            hide_index=True,
            use_container_width=True
        )

        st.sidebar.markdown("---")

        st.sidebar.subheader("Data Preview")

        if st.sidebar.button(
            "Load First 10 Records",
            use_container_width=True
        ):

            try:

                # Quote identifiers obtained from database metadata
                parts = selected_table.split(".")

                if len(parts) != 2:
                    raise ValueError("Unexpected table name format.")

                schema_name, table_name = parts

                sql = (
                    f"SELECT TOP 10 * "
                    f"FROM [{schema_name}].[{table_name}]"
                )

                connection = get_connection()

                try:
                    preview_df = pd.read_sql_query(
                        sql,
                        connection
                    )
                finally:
                    connection.close()

                st.session_state["dataset_preview"] = (
                    selected_table,
                    preview_df
                )

            except Exception as error:
                st.sidebar.error(f"Preview error: {error}")

        preview = st.session_state.get("dataset_preview")

        if preview and preview[0] == selected_table:

            st.sidebar.dataframe(
                preview[1],
                hide_index=True,
                use_container_width=True
            )

except Exception as error:

    st.sidebar.error(f"Database error: {error}")


# ==================================
# MAIN APPLICATION
# ==================================

st.title("🤖 DataPilot AI")

st.caption(
    "AI-powered Business Intelligence | "
    "Ask questions about your SQL Server database"
)

st.divider()


# ==================================
# CHAT HISTORY
# ==================================

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sql"):

            with st.expander("View Generated SQL"):
                st.code(message["sql"], language="sql")

        if message.get("rows") is not None:

            with st.expander("View Database Results"):

                df = pd.DataFrame(message["rows"])

                st.dataframe(
                    df,
                    use_container_width=True
                )

                st.write(
                    "Total rows:",
                    message.get("row_count", 0)
                )


# ==================================
# CHAT INPUT
# ==================================

question = st.chat_input(
    "Ask a business question..."
)


# ==================================
# PROCESS QUESTION
# ==================================

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "DataPilot AI is analyzing your question..."
        ):

            try:

                response = run_langgraph(question)

                if response.get("error"):

                    answer = (
                        f"Error: {response['error']}"
                    )

                    st.error(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:

                    answer = response["answer"]

                    st.markdown(answer)

                    with st.expander("View Generated SQL"):

                        st.code(
                            response["sql"],
                            language="sql"
                        )

                    results = response["results"]

                    with st.expander("View Database Results"):

                        df = pd.DataFrame(results["rows"])

                        st.dataframe(
                            df,
                            use_container_width=True
                        )

                        st.write(
                            "Total rows:",
                            results["row_count"]
                        )

                        if results.get("truncated"):
                            st.info(
                                "Showing the first 100 rows."
                            )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sql": response["sql"],
                        "rows": results["rows"],
                        "row_count": results["row_count"]
                    })

            except Exception as error:

                st.error(f"Application error: {error}")
