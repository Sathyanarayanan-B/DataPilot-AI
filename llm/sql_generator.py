
from database.schema_loader import load_database_schema
from llm.model import llm
from prompts.sql_prompt import SQL_GENERATION_PROMPT
from rag.hybrid_retriever import HybridRetriever


retriever = HybridRetriever()


def generate_sql(question, error_feedback=None):

    database_schema = load_database_schema()

    schema_text = ""

    for table, columns in database_schema["tables"].items():

        schema_text += f"\nTable: {table}\n"

        for column in columns:
            schema_text += (
                f"- {column['column']} "
                f"({column['data_type']})\n"
            )

    # Retrieve knowledge using the original question
    retrieved_results = retriever.retrieve(
        question,
        top_k=3
    )

    knowledge_context = ""

    for document, score in retrieved_results:

        knowledge_context += (
            "\n--- Retrieved Knowledge ---\n"
            + document.page_content
            + "\n"
        )

    # Add previous SQL error during retry
    generation_question = question

    if error_feedback:

        generation_question += f"""

IMPORTANT: Your previous SQL query failed.

Previous error:
{error_feedback}

Correct the SQL query based on this error.
Generate a new valid SQL Server SELECT query.
Do not repeat the same mistake.
"""

    prompt = SQL_GENERATION_PROMPT.format(
        schema=schema_text,
        question=generation_question,
        knowledge=knowledge_context
    )

    response = llm.invoke(prompt)

    content = response.content

    if isinstance(content, list):

        sql = "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    else:
        sql = str(content)

    return sql.strip()


if __name__ == "__main__":

    question = input("Ask your business question: ")

    sql = generate_sql(question)

    print("\n===== GENERATED SQL =====")
    print(sql)
