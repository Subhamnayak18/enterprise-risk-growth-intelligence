"""
Phase 5: Load generated CSV files into Azure SQL Database
Project: Enterprise Risk & Growth Intelligence Platform

Before running:
1. Create Azure SQL Database.
2. Run sql/01_create_tables.sql in Azure SQL.
3. Create a local .env file in the project root using .env.example.
4. Run: python src/load_to_azure_sql.py

Important:
- Do not commit your real .env file to GitHub.
- Keep credentials private.
"""

from pathlib import Path
from urllib.parse import quote_plus
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

LOAD_ORDER = [
    ("locations", "locations.csv"),
    ("products", "products.csv"),
    ("customers", "customers.csv"),
    ("partners", "partners.csv"),
    ("transactions", "transactions.csv"),
    ("payments", "payments.csv"),
    ("returns", "returns.csv"),
]

DATE_COLUMNS = {
    "customers": ["signup_date"],
    "partners": ["onboarding_date"],
    "transactions": ["transaction_date"],
    "returns": ["return_date"],
}


def build_engine():
    load_dotenv(PROJECT_ROOT / ".env")

    server = os.getenv("AZURE_SQL_SERVER")
    database = os.getenv("AZURE_SQL_DATABASE")
    username = os.getenv("AZURE_SQL_USERNAME")
    password = os.getenv("AZURE_SQL_PASSWORD")
    driver = os.getenv("AZURE_SQL_DRIVER", "ODBC Driver 18 for SQL Server")

    missing = [
        name
        for name, value in {
            "AZURE_SQL_SERVER": server,
            "AZURE_SQL_DATABASE": database,
            "AZURE_SQL_USERNAME": username,
            "AZURE_SQL_PASSWORD": password,
        }.items()
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required .env values: {', '.join(missing)}")

    odbc_connection = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )

    connection_url = f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc_connection)}"
    return create_engine(connection_url, fast_executemany=True)


def clean_dataframe(table_name: str, df: pd.DataFrame) -> pd.DataFrame:
    # Convert empty strings to NULL-friendly values.
    df = df.replace({"": None})

    for column in DATE_COLUMNS.get(table_name, []):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors="coerce").dt.date

    # CSV generator writes returns as return_id first, but SQL table starts with transaction_id.
    if table_name == "returns":
        df = df[
            [
                "transaction_id",
                "return_id",
                "is_returned",
                "return_reason",
                "return_date",
                "refund_amount",
                "reverse_logistics_cost",
            ]
        ]

    return df


def truncate_tables(engine):
    # Child tables first, then parent tables.
    tables = ["returns", "payments", "transactions", "customers", "partners", "products", "locations"]
    with engine.begin() as conn:
        for table in tables:
            conn.execute(text(f"DELETE FROM dbo.{table};"))


def main():
    engine = build_engine()

    print("Connected to Azure SQL.")
    print("Clearing existing rows...")
    truncate_tables(engine)

    for table_name, file_name in LOAD_ORDER:
        path = RAW_DIR / file_name
        if not path.exists():
            raise FileNotFoundError(f"Missing file: {path}")

        print(f"Loading {file_name} into dbo.{table_name}...")
        df = pd.read_csv(path)
        df = clean_dataframe(table_name, df)
        df.to_sql(
            table_name,
            con=engine,
            schema="dbo",
            if_exists="append",
            index=False,
            chunksize=5000,
        )
        print(f"Loaded {len(df):,} rows into dbo.{table_name}.")

    print("\nPhase 5 data loading completed successfully.")

    with engine.connect() as conn:
        result = conn.execute(
            text(
                """
                SELECT 'transactions' AS table_name, COUNT(*) AS row_count FROM dbo.transactions
                UNION ALL SELECT 'payments', COUNT(*) FROM dbo.payments
                UNION ALL SELECT 'returns', COUNT(*) FROM dbo.returns;
                """
            )
        )
        for row in result:
            print(row)


if __name__ == "__main__":
    main()
