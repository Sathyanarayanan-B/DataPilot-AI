
import sqlglot
from sqlglot import exp

from database.schema_loader import load_database_schema


def clean_sql(sql):
    sql = sql.strip()

    if sql.startswith("```"):
        lines = sql.splitlines()
        sql = "\n".join(lines[1:])

        if sql.rstrip().endswith("```"):
            sql = sql.rstrip()[:-3]

    return sql.strip()


def validate_sql(sql, schema=None):
    sql = clean_sql(sql)

    if not sql:
        return False, "Empty SQL query."

    try:
        # Parse SQL Server syntax
        statements = sqlglot.parse(sql, read="tsql")

        # Only one statement allowed
        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        tree = statements[0]

        # Only SELECT queries and SELECT-based CTEs
        if not isinstance(tree, (exp.Select, exp.Union)):
            return False, "Only SELECT queries are allowed."

        # Reject SELECT INTO
        if tree.find(exp.Into):
            return False, "SELECT INTO is not allowed."

        # Block dangerous functions
        blocked_functions = {
            "OPENROWSET",
            "OPENDATASOURCE",
            "OPENQUERY",
            "XP_CMDSHELL",
            "SP_EXECUTESQL"
        }

        for function in tree.find_all(exp.Anonymous):
            if function.name.upper() in blocked_functions:
                return False, "Unsafe SQL function detected."

        # Load current database schema dynamically
        if schema is None:
            schema = load_database_schema()

        allowed_tables = {
            table.lower()
            for table in schema["tables"].keys()
        }

        # Collect CTE names so they aren't mistaken for physical tables
        cte_names = {
            cte.alias_or_name.lower()
            for cte in tree.find_all(exp.CTE)
        }

        # Validate every physical table reference
        for table in tree.find_all(exp.Table):

            table_name = table.name.lower()

            # Allow references to defined CTEs
            if table_name in cte_names:
                continue

            schema_name = table.db.lower() if table.db else "dbo"

            full_table_name = f"{schema_name}.{table_name}"

            if full_table_name not in allowed_tables:
                return False, (
                    f"Table not found in connected database: "
                    f"{full_table_name}"
                )

        return True, "SQL validation successful."

    except Exception as error:
        return False, f"Invalid SQL syntax: {error}"
