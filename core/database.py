import os
from decimal import Decimal
from datetime import date, datetime
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, inspect, text
from sqlalchemy.engine import Engine

load_dotenv()


def get_engine() -> Engine:
    url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "northwind"),
        query={"charset": "utf8mb4"},
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": 10},
    )


ENGINE = get_engine()


def json_safe(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def test_connection() -> dict[str, Any]:
    with ENGINE.connect() as connection:
        row = connection.execute(text("""
            SELECT DATABASE() AS database_name,
                   CURRENT_USER() AS connected_user,
                   VERSION() AS mysql_version
        """)).mappings().one()
    return {key: json_safe(value) for key, value in dict(row).items()}


from sqlalchemy import inspect

def get_schema_context() -> str:

    inspector = inspect(ENGINE)

    schema_text = []

    for table_name in inspector.get_table_names():

        schema_text.append(
            f"\nTABLE: {table_name}"
        )

        columns = inspector.get_columns(
            table_name
        )

        for column in columns:

            schema_text.append(
                f"    {column['name']} "
                f"({column['type']})"
            )

        foreign_keys = inspector.get_foreign_keys(
            table_name
        )

        for fk in foreign_keys:

            local_columns = ", ".join(
                fk.get(
                    "constrained_columns",
                    []
                )
            )

            remote_table = fk.get(
                "referred_table",
                ""
            )

            remote_columns = ", ".join(
                fk.get(
                    "referred_columns",
                    []
                )
            )

            schema_text.append(
                f"    FK: {local_columns}"
                f" -> "
                f"{remote_table}.{remote_columns}"
            )

    return "\n".join(schema_text)

def execute_select_query(sql_query: str) -> tuple[list[str], list[dict[str, Any]]]:
    max_rows = int(os.getenv("MAX_RESULT_ROWS", "500"))
    with ENGINE.connect() as connection:
        result = connection.execute(text(sql_query))
        columns = list(result.keys())
        rows = []
        for row in result.fetchmany(max_rows):
            rows.append({k: json_safe(v) for k, v in dict(row._mapping).items()})
    return columns, rows
