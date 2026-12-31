
from agent.error_handler import validate_sql


test_queries = [
    """
    SELECT TOP 5
        p.product_name,
        SUM(s.sales_amount) AS revenue
    FROM dbo.fact_sales s
    JOIN dbo.dim_products p
        ON s.product_key = p.product_key
    GROUP BY p.product_name
    ORDER BY revenue DESC
    """,

    "DELETE FROM dbo.fact_sales",

    "SELECT * FROM dbo.unknown_table",

    "SELECT * FROM dbo.dim_customers; SELECT * FROM dbo.fact_sales"
]


for number, query in enumerate(test_queries, start=1):

    valid, message = validate_sql(query)

    print(f"\nTEST {number}")
    print("Valid:", valid)
    print("Message:", message)
