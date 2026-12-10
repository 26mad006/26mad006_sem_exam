
from pathlib import Path
import sqlite3
import pandas as pd

folder = Path(__file__).parent

book_data = pd.read_csv(folder / "books.csv")
sales_data = pd.read_csv(folder / "sales.csv")

db = sqlite3.connect(":memory:")

book_data.to_sql("books", db, index=False, if_exists="replace")
sales_data.to_sql("sales", db, index=False, if_exists="replace")


# C1 (a): Books having revenue above average revenue

sql1 = """
WITH revenue_table AS (
    SELECT
        b.book_id,
        b.title,
        b.genre,
        SUM(s.qty) AS units,
        SUM(s.qty * b.price) AS revenue
    FROM books AS b
    INNER JOIN sales AS s
        ON b.book_id = s.book_id
    GROUP BY b.book_id, b.title, b.genre
),
overall AS (
    SELECT
        AVG(revenue) AS average_revenue,
        SUM(revenue) AS grand_revenue
    FROM revenue_table
)
SELECT
    r.title,
    r.genre,
    r.units,
    r.revenue,
    ROUND((r.revenue * 100.0) / o.grand_revenue, 2) AS share_pct
FROM revenue_table AS r
JOIN overall AS o
WHERE r.revenue > o.average_revenue
ORDER BY r.revenue DESC;
"""

result1 = pd.read_sql_query(sql1, db)

print("C1(a) - Books with above average revenue")
print(result1.to_string(index=False))


# C1 (b): Average and total revenue

sql2 = """
WITH revenue_table AS (
    SELECT
        b.book_id,
        SUM(s.qty * b.price) AS revenue
    FROM books b
    INNER JOIN sales s
        ON b.book_id = s.book_id
    GROUP BY b.book_id
)
SELECT
    ROUND(AVG(revenue), 2) AS avg_revenue,
    SUM(revenue) AS total_revenue
FROM revenue_table;
"""

result2 = pd.read_sql_query(sql2, db)

print("\nC1(b) - Revenue statistics")
print(result2.to_string(index=False))


# C1 (c): Count sales with NULL payment

sql3 = """
SELECT
    SUM(CASE
        WHEN payment IS NULL THEN 1
        ELSE 0
    END) AS missing_payment_sales
FROM sales;
"""

result3 = pd.read_sql_query(sql3, db)

print("\nC1(c) - Missing payment count")
print(result3.to_string(index=False))

db.close()
