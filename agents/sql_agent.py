import json

from core.database import execute_select_query
from core.llm import get_llm
from core.sql_security import (
    clean_sql,
    validate_read_only_sql
)
from core.state import AnalyticsState
from models.schemas import SQLGenerationOutput


def sql_generation_agent(
    state: AnalyticsState
) -> dict:

    structured_llm = (
        get_llm()
        .with_structured_output(
            SQLGenerationOutput,
            method="json_schema"
        )
    )

    previous_sql = state.get(
        "sql_query",
        ""
    )

    previous_error = state.get(
        "sql_error",
        ""
    )

    prompt = f"""
You are an expert MySQL 8 SQL Generation Agent.

Your job is to generate ONE read-only SQL query.

==================================================
DATABASE MAPPING
==================================================

customer
    Customer information

salesorder
    Order header information

orderdetail
    Order line information

product
    Product information

category
    Product category information

employee
    Employee information

supplier
    Supplier information

shipper
    Shipping company information

territory
    Territory information

region
    Region information

employeeterritory
    Employee-territory mapping

==================================================
VALID JOINS
==================================================

salesorder.custId
    = customer.custId

salesorder.employeeId
    = employee.employeeId

orderdetail.orderId
    = salesorder.orderId

orderdetail.productId
    = product.productId

product.categoryId
    = category.categoryId

product.supplierId
    = supplier.supplierId

==================================================
IMPORTANT COLUMNS
==================================================

customer.companyName
customer.country

salesorder.orderId
salesorder.orderDate
salesorder.shipCountry
salesorder.custId
salesorder.employeeId

employee.employeeId
employee.firstname
employee.lastname

product.productId
product.productName
product.categoryId
product.supplierId

category.categoryId
category.categoryName

orderdetail.orderId
orderdetail.productId
orderdetail.unitPrice
orderdetail.quantity
orderdetail.discount

==================================================
IMPORTANT DATE COLUMN
==================================================

salesorder.orderDate

==================================================
BUSINESS KPIs
==================================================

Revenue:

SUM(
    od.unitPrice *
    od.quantity *
    (1 - od.discount)
)

Order Count:

COUNT(DISTINCT so.orderId)

Units Sold:

SUM(od.quantity)

Average Order Value:

SUM(
    od.unitPrice *
    od.quantity *
    (1 - od.discount)
)
/
COUNT(DISTINCT so.orderId)

==================================================
MYSQL FUNCTIONS
==================================================

Monthly Trend:

DATE_FORMAT(
    so.orderDate,
    '%Y-%m'
)

Year:

YEAR(so.orderDate)

Month:

MONTH(so.orderDate)

Month Name:

MONTHNAME(so.orderDate)

==================================================
SQL CORRECTION RULES
==================================================

If PREVIOUS ERROR exists:

- Carefully analyze the error.
- Correct table names.
- Correct column names.
- Correct join conditions.
- Generate a NEW corrected query.
- Never repeat the failed SQL.
- Use DATABASE SCHEMA as the source of truth.

==================================================
STRICT RULES
==================================================

USE ONLY THESE TABLES:

customer
salesorder
orderdetail
product
category
employee
supplier
shipper
territory
region
employeeterritory

NEVER USE:

Orders
OrderDetails
Products
Categories
Customers
Employees

Those tables DO NOT EXIST.

Always use exact schema names.

Always use explicit JOINs.

Never use SELECT *.

Generate only ONE SQL query.

Return valid MySQL SQL only.

Do not include markdown.

Do not include explanations in the SQL.

Only use columns available in DATABASE SCHEMA.

Use LIMIT 10 only for:

- Top products
- Top customers
- Top employees
- Ranking requests

Do NOT use LIMIT for:

- Trends
- Monthly analysis
- Yearly analysis
- Country summaries
- Category summaries

==================================================
EXAMPLE 1
==================================================

User:
Top customers by revenue

SQL:

SELECT
    c.companyName,
    SUM(
        od.unitPrice *
        od.quantity *
        (1 - od.discount)
    ) AS revenue
FROM customer c
JOIN salesorder so
    ON c.custId = so.custId
JOIN orderdetail od
    ON so.orderId = od.orderId
GROUP BY c.companyName
ORDER BY revenue DESC
LIMIT 10

==================================================
EXAMPLE 2
==================================================

User:
Monthly revenue trend

SQL:

SELECT
    DATE_FORMAT(
        so.orderDate,
        '%Y-%m'
    ) AS sales_month,

    SUM(
        od.unitPrice *
        od.quantity *
        (1 - od.discount)
    ) AS revenue

FROM salesorder so

JOIN orderdetail od
    ON so.orderId = od.orderId

GROUP BY sales_month
ORDER BY sales_month

==================================================
EXAMPLE 3
==================================================

User:
Revenue by category

SQL:

SELECT
    c.categoryName,

    SUM(
        od.unitPrice *
        od.quantity *
        (1 - od.discount)
    ) AS revenue

FROM category c

JOIN product p
    ON c.categoryId = p.categoryId

JOIN orderdetail od
    ON p.productId = od.productId

GROUP BY c.categoryName

ORDER BY revenue DESC

==================================================
USER QUESTION
==================================================

{state["question"]}

==================================================
STRUCTURED INTENT
==================================================

{json.dumps(state["intent"], indent=2)}

==================================================
ANALYSIS PLAN
==================================================

{json.dumps(state["plan"], indent=2)}

==================================================
DATABASE SCHEMA
==================================================

{state["schema_context"]}

==================================================
PREVIOUS SQL
==================================================

{previous_sql}

==================================================
PREVIOUS ERROR
==================================================

{previous_error}
"""

    output = structured_llm.invoke(
        prompt
    )

    sql_query = clean_sql(
        output.sql_query
    )

    return {
        "sql_query": sql_query,
        "sql_explanation": output.explanation,
        "sql_error": None,
        "status": "SQL generated"
    }


def sql_execution_agent(
    state: AnalyticsState
) -> dict:

    valid, error = validate_read_only_sql(
        state["sql_query"]
    )

    if not valid:

        return {
            "sql_error": error,
            "sql_retry_count": (
                state.get(
                    "sql_retry_count",
                    0
                ) + 1
            ),
            "status": "SQL validation failed"
        }

    try:

        columns, rows = execute_select_query(
            state["sql_query"]
        )

        if len(rows) == 0:

            return {
                "result_columns": columns,
                "result_rows": [],
                "sql_error": (
                    "The query returned no rows. "
                    "Recheck filters and joins."
                ),
                "sql_retry_count": (
                    state.get(
                        "sql_retry_count",
                        0
                    ) + 1
                ),
                "status": "Empty query result"
            }

        return {
            "result_columns": columns,
            "result_rows": rows,
            "sql_error": None,
            "status": "SQL executed successfully"
        }

    except Exception as exc:

        return {
            "sql_error": str(exc),
            "sql_retry_count": (
                state.get(
                    "sql_retry_count",
                    0
                ) + 1
            ),
            "status": "SQL execution failed"
        }
