"""
Phase 6: Run SQL analytics locally using SQLite
Project: Enterprise Risk & Growth Intelligence Platform

Why this exists:
Azure SQL setup is paused until the subscription is ready. This script lets you
practice Phase 6 SQL analytics locally using the generated CSV files.

Run from project root:
    python src/run_phase6_sql_locally.py

Outputs:
    data/processed/local_analytics.db
    data/processed/sql_outputs/*.csv
    reports/phase6_sql_local_run_summary.md
"""

from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROCESSED_DIR / "sql_outputs"
REPORT_PATH = PROJECT_ROOT / "reports" / "phase6_sql_local_run_summary.md"
DB_PATH = PROCESSED_DIR / "local_analytics.db"

TABLE_FILES = {
    "locations": "locations.csv",
    "products": "products.csv",
    "customers": "customers.csv",
    "partners": "partners.csv",
    "transactions": "transactions.csv",
    "payments": "payments.csv",
    "returns": "returns.csv",
}

QUERIES = {
    "executive_kpis": """
        SELECT
            COUNT(DISTINCT t.transaction_id) AS total_transactions,
            ROUND(SUM(t.transaction_value), 2) AS total_transaction_value,
            ROUND(AVG(t.transaction_value), 2) AS average_order_value,
            ROUND(AVG(t.is_failed), 4) AS failure_rate,
            ROUND(AVG(p.is_cod), 4) AS cod_share,
            ROUND(SUM(CASE WHEN r.is_returned = 1 THEN 1 ELSE 0 END) * 1.0 /
                  NULLIF(SUM(CASE WHEN t.is_failed = 0 THEN 1 ELSE 0 END), 0), 4) AS return_rate_among_delivered,
            ROUND(SUM(CASE WHEN t.is_failed = 1 THEN t.transaction_value ELSE 0 END), 2) AS failed_transaction_value,
            ROUND(SUM(CASE WHEN r.is_returned = 1 THEN r.refund_amount ELSE 0 END), 2) AS refund_loss
        FROM transactions t
        JOIN payments p ON t.transaction_id = p.transaction_id
        JOIN returns r ON t.transaction_id = r.transaction_id;
    """,
    "payment_risk_summary": """
        SELECT
            p.payment_method,
            COUNT(*) AS transactions,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM transactions), 2) AS transaction_share_pct,
            ROUND(SUM(t.transaction_value), 2) AS revenue,
            ROUND(AVG(t.transaction_value), 2) AS avg_order_value,
            ROUND(AVG(t.is_failed), 4) AS failure_rate,
            ROUND(AVG(r.is_returned), 4) AS return_rate,
            ROUND(SUM(CASE WHEN t.is_failed = 1 THEN t.transaction_value ELSE 0 END), 2) AS failed_value
        FROM transactions t
        JOIN payments p ON t.transaction_id = p.transaction_id
        JOIN returns r ON t.transaction_id = r.transaction_id
        GROUP BY p.payment_method
        ORDER BY failure_rate DESC, transactions DESC;
    """,
    "regional_demand_summary": """
        SELECT
            l.region,
            l.city,
            l.market_tier,
            COUNT(*) AS transactions,
            ROUND(SUM(t.transaction_value), 2) AS revenue,
            ROUND(AVG(t.transaction_value), 2) AS avg_order_value,
            ROUND(AVG(t.is_failed), 4) AS failure_rate,
            ROUND(AVG(r.is_returned), 4) AS return_rate,
            ROUND(AVG(l.demand_index), 3) AS avg_demand_index,
            ROUND(AVG(l.expansion_potential_score), 3) AS avg_expansion_potential_score
        FROM transactions t
        JOIN locations l ON t.location_id = l.location_id
        JOIN returns r ON t.transaction_id = r.transaction_id
        GROUP BY l.region, l.city, l.market_tier
        ORDER BY revenue DESC;
    """,
    "category_performance": """
        SELECT
            pr.category,
            COUNT(*) AS transactions,
            ROUND(SUM(t.transaction_value), 2) AS revenue,
            ROUND(AVG(t.transaction_value), 2) AS avg_order_value,
            ROUND(AVG(t.is_failed), 4) AS failure_rate,
            ROUND(AVG(r.is_returned), 4) AS return_rate,
            ROUND(SUM(r.refund_amount), 2) AS refund_loss
        FROM transactions t
        JOIN products pr ON t.product_id = pr.product_id
        JOIN returns r ON t.transaction_id = r.transaction_id
        GROUP BY pr.category
        ORDER BY revenue DESC;
    """,
    "partner_health_score_sql": """
        WITH scores AS (
            SELECT
                partner_id,
                category_focus,
                partner_status,
                is_churned,
                avg_rating,
                sla_adherence_rate,
                partner_failure_rate,
                monthly_order_growth_rate,
                inactive_days,
                ROUND(
                    0.30 * MAX(0, MIN(100, ((monthly_order_growth_rate + 0.35) / 0.90) * 100)) +
                    0.25 * (sla_adherence_rate * 100) +
                    0.20 * ((avg_rating / 5.0) * 100) +
                    0.15 * MAX(0, MIN(100, (1 - (partner_failure_rate / 0.18)) * 100)) +
                    0.10 * MAX(0, MIN(100, (1 - (inactive_days / 180.0)) * 100))
                , 2) AS partner_health_score
            FROM partners
        )
        SELECT
            *,
            CASE
                WHEN is_churned = 1 OR partner_health_score < 40 THEN 'Churned'
                WHEN partner_health_score < 60 THEN 'At-risk'
                WHEN partner_health_score < 80 THEN 'Stable'
                ELSE 'Champion'
            END AS partner_segment
        FROM scores
        ORDER BY partner_health_score ASC;
    """,
    "monthly_kpi_trend": """
        WITH monthly AS (
            SELECT
                substr(t.transaction_date, 1, 7) AS month,
                COUNT(*) AS transactions,
                SUM(t.transaction_value) AS revenue,
                AVG(t.is_failed) AS failure_rate,
                AVG(p.is_cod) AS cod_share,
                AVG(r.is_returned) AS return_rate
            FROM transactions t
            JOIN payments p ON t.transaction_id = p.transaction_id
            JOIN returns r ON t.transaction_id = r.transaction_id
            GROUP BY substr(t.transaction_date, 1, 7)
        )
        SELECT
            month,
            transactions,
            ROUND(revenue, 2) AS revenue,
            ROUND(failure_rate, 4) AS failure_rate,
            ROUND(cod_share, 4) AS cod_share,
            ROUND(return_rate, 4) AS return_rate,
            ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) /
                  NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS revenue_mom_growth_pct,
            ROUND(AVG(failure_rate) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 4) AS rolling_3m_failure_rate
        FROM monthly
        ORDER BY month;
    """,
    "customer_repeat_summary": """
        WITH customer_orders AS (
            SELECT
                c.customer_id,
                c.customer_segment,
                COUNT(t.transaction_id) AS orders,
                SUM(t.transaction_value) AS revenue,
                AVG(t.is_failed) AS failure_rate,
                AVG(r.is_returned) AS return_rate
            FROM customers c
            LEFT JOIN transactions t ON c.customer_id = t.customer_id
            LEFT JOIN returns r ON t.transaction_id = r.transaction_id
            GROUP BY c.customer_id, c.customer_segment
        ), customer_type AS (
            SELECT
                *,
                CASE
                    WHEN orders = 0 THEN 'No order'
                    WHEN orders = 1 THEN 'One-time'
                    WHEN orders BETWEEN 2 AND 5 THEN 'Repeat'
                    ELSE 'Power repeat'
                END AS repeat_segment
            FROM customer_orders
        )
        SELECT
            repeat_segment,
            COUNT(*) AS customers,
            ROUND(AVG(orders), 2) AS avg_orders_per_customer,
            ROUND(SUM(revenue), 2) AS revenue,
            ROUND(AVG(failure_rate), 4) AS avg_failure_rate,
            ROUND(AVG(return_rate), 4) AS avg_return_rate
        FROM customer_type
        GROUP BY repeat_segment
        ORDER BY revenue DESC;
    """,
    "high_risk_action_queue": """
        WITH risk_ranked AS (
            SELECT
                t.transaction_id,
                t.transaction_date,
                t.transaction_value,
                t.failure_probability_simulated,
                p.payment_method,
                p.is_cod,
                c.customer_segment,
                pr.category,
                pr.product_risk_score,
                pa.partner_id,
                pa.sla_adherence_rate,
                l.city,
                l.region,
                l.logistics_risk_score,
                NTILE(10) OVER (ORDER BY t.failure_probability_simulated DESC) AS risk_decile
            FROM transactions t
            JOIN payments p ON t.transaction_id = p.transaction_id
            JOIN customers c ON t.customer_id = c.customer_id
            JOIN products pr ON t.product_id = pr.product_id
            JOIN partners pa ON t.partner_id = pa.partner_id
            JOIN locations l ON t.location_id = l.location_id
        )
        SELECT
            transaction_id,
            transaction_date,
            ROUND(transaction_value, 2) AS transaction_value,
            ROUND(failure_probability_simulated, 5) AS failure_probability_simulated,
            payment_method,
            customer_segment,
            category,
            partner_id,
            city,
            region,
            risk_decile,
            CASE
                WHEN risk_decile = 1 AND is_cod = 1 AND transaction_value >= 1500 THEN 'Prepaid nudge + confirmation call'
                WHEN risk_decile = 1 AND logistics_risk_score >= 0.35 THEN 'Address verification + better logistics partner'
                WHEN risk_decile <= 2 AND sla_adherence_rate < 0.75 THEN 'Manual review + partner SLA check'
                WHEN risk_decile <= 3 THEN 'Soft risk monitoring'
                ELSE 'Normal processing'
            END AS recommended_action
        FROM risk_ranked
        WHERE risk_decile <= 3
        ORDER BY failure_probability_simulated DESC
        LIMIT 100;
    """,
}


def load_csvs_to_sqlite(conn: sqlite3.Connection) -> None:
    for table, filename in TABLE_FILES.items():
        path = RAW_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing required file: {path}")
        print(f"Loading {filename} into local SQLite table: {table}")
        df = pd.read_csv(path)
        # SQLite works better if empty values are stored as NULL.
        df = df.replace({"": None})
        df.to_sql(table, conn, if_exists="replace", index=False)


def create_indexes(conn: sqlite3.Connection) -> None:
    index_sql = [
        "CREATE INDEX IF NOT EXISTS idx_transactions_id ON transactions(transaction_id);",
        "CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);",
        "CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id);",
        "CREATE INDEX IF NOT EXISTS idx_transactions_partner ON transactions(partner_id);",
        "CREATE INDEX IF NOT EXISTS idx_payments_transaction ON payments(transaction_id);",
        "CREATE INDEX IF NOT EXISTS idx_returns_transaction ON returns(transaction_id);",
        "CREATE INDEX IF NOT EXISTS idx_locations_id ON locations(location_id);",
        "CREATE INDEX IF NOT EXISTS idx_products_id ON products(product_id);",
        "CREATE INDEX IF NOT EXISTS idx_partners_id ON partners(partner_id);",
        "CREATE INDEX IF NOT EXISTS idx_customers_id ON customers(customer_id);",
    ]
    for statement in index_sql:
        conn.execute(statement)
    conn.commit()


def run_queries(conn: sqlite3.Connection) -> dict:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for name, query in QUERIES.items():
        print(f"Running query: {name}")
        df = pd.read_sql_query(query, conn)
        output_path = OUTPUT_DIR / f"{name}.csv"
        df.to_csv(output_path, index=False)
        outputs[name] = {"rows": len(df), "path": output_path}
    return outputs


def write_report(outputs: dict) -> None:
    lines = [
        "# Phase 6 SQL Analytics Local Run Summary",
        "",
        "## Status",
        "",
        "Phase 6 local SQL analytics completed successfully using SQLite.",
        "",
        "## Important Note",
        "",
        "Azure SQL deployment is paused until Azure subscription setup is completed. These local SQL outputs are for analysis practice and validation. The Azure SQL/T-SQL scripts are available in the `sql/` folder and can be run later after Azure SQL setup is complete.",
        "",
        "## Output Files",
        "",
        "| Output | Rows | File |",
        "|---|---:|---|",
    ]
    for name, meta in outputs.items():
        relative_path = meta["path"].relative_to(PROJECT_ROOT)
        lines.append(f"| {name} | {meta['rows']} | `{relative_path}` |")
    lines.extend([
        "",
        "## Business Questions Covered",
        "",
        "- Overall executive KPIs",
        "- Payment method risk",
        "- Regional demand and risk",
        "- Category performance",
        "- Partner Health Score segmentation",
        "- Monthly KPI trends and rolling averages",
        "- Customer repeat behavior",
        "- High-risk transaction action queue",
    ])
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        DB_PATH.unlink()

    print("Creating local analytics database...")
    with sqlite3.connect(DB_PATH) as conn:
        load_csvs_to_sqlite(conn)
        create_indexes(conn)
        outputs = run_queries(conn)

    write_report(outputs)

    print("\nPhase 6 local SQL analytics completed successfully.")
    print(f"Database saved to: {DB_PATH}")
    print(f"SQL outputs saved to: {OUTPUT_DIR}")
    print(f"Report saved to: {REPORT_PATH}")
    print("\nGenerated outputs:")
    for name, meta in outputs.items():
        print(f"- {name}: {meta['rows']} rows")


if __name__ == "__main__":
    main()
