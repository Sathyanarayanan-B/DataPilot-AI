
from database.connection import get_connection


def load_database_schema():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Extract columns
    column_query = """
    SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME,
           DATA_TYPE, IS_NULLABLE
    FROM INFORMATION_SCHEMA.COLUMNS
    ORDER BY TABLE_SCHEMA, TABLE_NAME, ORDINAL_POSITION;
    """

    cursor.execute(column_query)
    rows = cursor.fetchall()

    schema = {}

    for row in rows:
        table = f"{row.TABLE_SCHEMA}.{row.TABLE_NAME}"

        if table not in schema:
            schema[table] = []

        schema[table].append({
            "column": row.COLUMN_NAME,
            "data_type": row.DATA_TYPE,
            "nullable": row.IS_NULLABLE,
            "primary_key": False
        })

    # 2. Extract primary keys
    pk_query = """
    SELECT
        KU.TABLE_SCHEMA,
        KU.TABLE_NAME,
        KU.COLUMN_NAME
    FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS TC
    JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE KU
        ON TC.CONSTRAINT_NAME = KU.CONSTRAINT_NAME
       AND TC.TABLE_SCHEMA = KU.TABLE_SCHEMA
       AND TC.TABLE_NAME = KU.TABLE_NAME
    WHERE TC.CONSTRAINT_TYPE = 'PRIMARY KEY';
    """

    cursor.execute(pk_query)

    for row in cursor.fetchall():
        table = f"{row.TABLE_SCHEMA}.{row.TABLE_NAME}"

        if table in schema:
            for column in schema[table]:
                if column["column"] == row.COLUMN_NAME:
                    column["primary_key"] = True

    # 3. Extract foreign keys
    fk_query = """
    SELECT
        OBJECT_SCHEMA_NAME(fk.parent_object_id) AS FK_SCHEMA,
        OBJECT_NAME(fk.parent_object_id) AS FK_TABLE,
        parent_col.name AS FK_COLUMN,
        OBJECT_SCHEMA_NAME(fk.referenced_object_id) AS REF_SCHEMA,
        OBJECT_NAME(fk.referenced_object_id) AS REF_TABLE,
        referenced_col.name AS REF_COLUMN
    FROM sys.foreign_keys fk
    JOIN sys.foreign_key_columns fkc
        ON fk.object_id = fkc.constraint_object_id
    JOIN sys.columns parent_col
        ON fkc.parent_object_id = parent_col.object_id
       AND fkc.parent_column_id = parent_col.column_id
    JOIN sys.columns referenced_col
        ON fkc.referenced_object_id = referenced_col.object_id
       AND fkc.referenced_column_id = referenced_col.column_id;
    """

    cursor.execute(fk_query)
    foreign_keys = []

    for row in cursor.fetchall():
        foreign_keys.append({
            "from": f"{row.FK_SCHEMA}.{row.FK_TABLE}.{row.FK_COLUMN}",
            "to": f"{row.REF_SCHEMA}.{row.REF_TABLE}.{row.REF_COLUMN}"
        })

    conn.close()

    return {
        "tables": schema,
        "foreign_keys": foreign_keys
    }


if __name__ == "__main__":
    database_schema = load_database_schema()

    print("===== TABLES AND PRIMARY KEYS =====")

    for table, columns in database_schema["tables"].items():
        print(f"\nTable: {table}")

        for column in columns:
            key = " [PRIMARY KEY]" if column["primary_key"] else ""
            print(
                f"  {column['column']} "
                f"({column['data_type']}){key}"
            )

    print("\n===== FOREIGN KEY RELATIONSHIPS =====")

    if database_schema["foreign_keys"]:
        for relationship in database_schema["foreign_keys"]:
            print(
                relationship["from"],
                "->",
                relationship["to"]
            )
    else:
        print("No declared foreign keys found.")

    print("\nTotal tables:", len(database_schema["tables"]))
