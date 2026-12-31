
from llm.answer_generator import generate_answer

question = "Which product generated the highest revenue?"

sql = """
SELECT TOP 1
    p.product_name,
    SUM(s.sales_amount) AS total_revenue
FROM dbo.fact_sales s
JOIN dbo.dim_products p
    ON s.product_key = p.product_key
GROUP BY p.product_name
ORDER BY total_revenue DESC;
"""

results = {
    "columns": ["product_name", "total_revenue"],
    "rows": [
        {
            "product_name": "Example Product",
            "total_revenue": 50000
        }
    ],
    "row_count": 1,
    "truncated": False
}

answer = generate_answer(question, sql, results)

print("\n===== BUSINESS ANSWER =====")
print(answer)
