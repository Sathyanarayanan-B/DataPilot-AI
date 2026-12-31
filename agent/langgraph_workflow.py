
from typing import TypedDict, Optional, Any

from langgraph.graph import StateGraph, START, END

from llm.sql_generator import generate_sql
from agent.workflow import execute_sql
from agent.error_handler import clean_sql
from llm.answer_generator import generate_answer


MAX_RETRIES = 2


# ==================================
# 1. WORKFLOW STATE
# ==================================

class DataPilotState(TypedDict):

    question: str
    sql: Optional[str]
    results: Optional[dict[str, Any]]
    answer: Optional[str]
    error: Optional[str]
    retry_count: int


# ==================================
# 2. SQL GENERATION NODE
# ==================================

def generate_sql_node(state: DataPilotState):

    print("\n[LANGGRAPH] Generating SQL...")

    try:

        error_feedback = state.get("error")

        if error_feedback:
            print("\nRetrying SQL generation...")
            print("Previous error:", error_feedback)

        sql = generate_sql(
            question=state["question"],
            error_feedback=error_feedback
        )

        if sql.strip().upper() == "CANNOT_ANSWER":

            return {
                "sql": None,
                "error": "This question cannot be answered using the database."
            }

        print("\nGenerated SQL:")
        print(sql)

        return {
            "sql": sql,
            "error": None
        }

    except Exception as error:

        return {
            "error": f"SQL generation failed: {error}"
        }


# ==================================
# 3. SQL EXECUTION NODE
# ==================================

def execute_sql_node(state: DataPilotState):

    print("\n[LANGGRAPH] Validating and executing SQL...")

    try:

        results = execute_sql(state["sql"])

        print("SQL execution successful.")

        return {
            "results": results,
            "error": None
        }

    except Exception as error:

        retry_count = state.get("retry_count", 0) + 1

        print("\nSQL execution failed.")
        print("Error:", error)
        print(f"Retry count: {retry_count}/{MAX_RETRIES}")

        return {
            "results": None,
            "error": str(error),
            "retry_count": retry_count
        }


# ==================================
# 4. ANSWER GENERATION NODE
# ==================================

def generate_answer_node(state: DataPilotState):

    print("\n[LANGGRAPH] Generating business answer...")

    try:

        answer = generate_answer(
            question=state["question"],
            sql=state["sql"],
            results=state["results"]
        )

        return {
            "answer": answer,
            "error": None
        }

    except Exception as error:

        return {
            "error": f"Answer generation failed: {error}"
        }


# ==================================
# 5. CONDITIONAL ROUTING
# ==================================

def check_sql_status(state: DataPilotState):

    if state.get("error"):
        return "end"

    if not state.get("sql"):
        return "end"

    return "execute"


def check_execution_status(state: DataPilotState):

    if state.get("error"):

        if state.get("retry_count", 0) <= MAX_RETRIES:
            return "retry"

        return "end"

    return "answer"


# ==================================
# 6. BUILD LANGGRAPH
# ==================================

builder = StateGraph(DataPilotState)

builder.add_node("generate_sql", generate_sql_node)
builder.add_node("execute_sql", execute_sql_node)
builder.add_node("generate_answer", generate_answer_node)

builder.add_edge(START, "generate_sql")

builder.add_conditional_edges(
    "generate_sql",
    check_sql_status,
    {
        "execute": "execute_sql",
        "end": END
    }
)

builder.add_conditional_edges(
    "execute_sql",
    check_execution_status,
    {
        "retry": "generate_sql",
        "answer": "generate_answer",
        "end": END
    }
)

builder.add_edge("generate_answer", END)

datapilot_graph = builder.compile()


# ==================================
# 7. RUN APPLICATION
# ==================================

def run_langgraph(question):

    initial_state = {
        "question": question,
        "sql": None,
        "results": None,
        "answer": None,
        "error": None,
        "retry_count": 0
    }

    return datapilot_graph.invoke(initial_state)


if __name__ == "__main__":

    question = input("\nAsk your business question: ")

    response = run_langgraph(question)

    print("\n===== DATAPILOT AI - LANGGRAPH =====")

    if response.get("error"):

        print("\nError:", response["error"])

        print(
            "\nTotal SQL retries:",
            response.get("retry_count", 0)
        )

    else:

        print("\n===== GENERATED SQL =====")
        print(response["sql"])

        print("\n===== DATABASE RESULTS =====")

        results = response["results"]

        for row in results["rows"]:
            print(row)

        print("\nTotal rows:", results["row_count"])

        if results["truncated"]:
            print("Showing only first 100 rows.")

        print("\n===== BUSINESS ANSWER =====")
        print(response["answer"])

        print(
            "\nSQL retries:",
            response.get("retry_count", 0)
        )
