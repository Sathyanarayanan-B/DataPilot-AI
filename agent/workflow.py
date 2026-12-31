
from llm.sql_generator import generate_sql
from database.connection import get_connection
from agent.error_handler import clean_sql, validate_sql
from llm.answer_generator import generate_answer


MAX_ROWS = 100
QUERY_TIMEOUT = 30


def execute_sql(sql):

    # STEP 1: Validate SQL before execution
    valid, message = validate_sql(sql)

    if not valid:
        raise ValueError(f"SQL validation failed: {message}")

    sql = clean_sql(sql).rstrip(";")

    conn = None

    try:
        # STEP 2: Connect to SQL Server
        conn = get_connection()

        # STEP 3: Set query timeout
        conn.timeout = QUERY_TIMEOUT

        cursor = conn.cursor()

        # STEP 4: Execute query
        cursor.execute(sql)

        # STEP 5: Read column names
        if cursor.description is None:
            raise ValueError("Query did not return a result set.")

        columns = [column[0] for column in cursor.description]

        # STEP 6: Fetch at most 101 rows
        rows = cursor.fetchmany(MAX_ROWS + 1)

        # Detect whether more than 100 rows exist
        truncated = len(rows) > MAX_ROWS

        # Keep only first 100 rows
        rows = rows[:MAX_ROWS]

        # STEP 7: Convert results into dictionaries
        formatted_results = []

        for row in rows:
            formatted_results.append(
                dict(zip(columns, row))
            )

        return {
            "columns": columns,
            "rows": formatted_results,
            "row_count": len(formatted_results),
            "truncated": truncated
        }

    finally:
        if conn is not None:
            conn.close()


def run_workflow(question):

    print("\nGenerating SQL...")

    try:
        # Generate SQL using Gemini
        sql = generate_sql(question)

        if sql.strip().upper() == "CANNOT_ANSWER":
            return {
                "sql": None,
                "results": None,
                "error": "This question cannot be answered using the database."
            }

        print("\n===== GENERATED SQL =====")
        print(sql)

        # Validate and execute SQL
        print("\nValidating SQL...")

        results = execute_sql(sql)

        print("SQL execution successful.")

        print("\nGenerating business answer...")

        answer = generate_answer(
        question=question,
        sql=sql,
        results=results
        )

        print("SQL validation successful.")
        print("\nSQL execution successful.")

        return {
            "sql": clean_sql(sql),
            "results": results,
            "answer" : answer,
            "error": None
        }

    except Exception as error:

        return {
            "sql": locals().get("sql"),
            "results": None,
            "error": str(error)
        }



if __name__ == "__main__":

    question = input("\nAsk your business question: ")

    response = run_workflow(question)

    print("\n===== DATA PILOT AI =====")

    if response["error"]:
        print("\nError:", response["error"])

    else:
        print("\n===== DATABASE RESULTS =====")

        results = response["results"]

        for row in results["rows"]:
            print(row)

        print("\nTotal rows returned:", results["row_count"])

        if results["truncated"]:
            print("Showing only the first 100 rows.")

        print("\n===== BUSINESS ANSWER =====")
        print(response["answer"])