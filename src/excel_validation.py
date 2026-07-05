"""
Phase 4: Excel Validation Workbook
Enterprise Risk & Growth Intelligence Platform

Creates a business-friendly Excel workbook to validate the synthetic marketplace data.

Input files expected in data/raw/:
- customers.csv
- partners.csv
- products.csv
- locations.csv
- transactions.csv
- payments.csv
- returns.csv

Output:
- reports/business_validation_workbook.xlsx

This workbook is for portfolio, GitHub, and interview use. All data is synthetic.
"""

from pathlib import Path
import pandas as pd
import numpy as np


# -----------------------------
# Configuration
# -----------------------------
TARGETS = {
    "COD Share": 0.72,
    "Failure Rate": 0.03,
    "Return Rate Among Delivered": 0.18,
    "Partner Churn Rate": 0.12,
}

AVG_FAILED_TRANSACTION_COST = 90
PREVENTION_SUCCESS_RATE = 0.20
INTERVENTION_COST_PER_ORDER = 8


# -----------------------------
# Helpers
# -----------------------------
def get_project_root() -> Path:
    """Return project root assuming this script is inside src/."""
    return Path(__file__).resolve().parents[1]


def read_csv(root: Path, relative_path: str) -> pd.DataFrame:
    file_path = root / relative_path
    if not file_path.exists():
        raise FileNotFoundError(f"Missing required file: {file_path}")
    return pd.read_csv(file_path)


def safe_divide(numerator: float, denominator: float) -> float:
    return 0 if denominator == 0 else numerator / denominator


def add_table(writer, df: pd.DataFrame, sheet_name: str, startrow: int = 0, startcol: int = 0, table_name: str | None = None):
    """Write dataframe and convert it to an Excel table."""
    workbook = writer.book
    worksheet = writer.sheets[sheet_name]

    if df.empty:
        return

    max_row, max_col = df.shape
    table_name = table_name or sheet_name.replace(" ", "_").replace("-", "_")
    table_name = "tbl_" + "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in table_name)

    columns = [{"header": str(col)} for col in df.columns]
    worksheet.add_table(
        startrow,
        startcol,
        startrow + max_row,
        startcol + max_col - 1,
        {
            "columns": columns,
            "style": "Table Style Medium 2",
            "name": table_name[:250],
        },
    )


def format_sheet(worksheet, df: pd.DataFrame, startrow: int = 0, startcol: int = 0):
    """Apply sensible column widths and formatting."""
    for i, col in enumerate(df.columns):
        series = df[col].astype(str)
        max_len = max([len(str(col))] + [len(x) for x in series.head(1000)])
        width = min(max(max_len + 2, 12), 32)
        worksheet.set_column(startcol + i, startcol + i, width)

    worksheet.freeze_panes(startrow + 1, 0)


# -----------------------------
# Main Workbook Builder
# -----------------------------
def main():
    root = get_project_root()
    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    print("Reading Phase 3 CSV files...")
    customers = read_csv(root, "data/raw/customers.csv")
    partners = read_csv(root, "data/raw/partners.csv")
    products = read_csv(root, "data/raw/products.csv")
    locations = read_csv(root, "data/raw/locations.csv")
    transactions = read_csv(root, "data/raw/transactions.csv")
    payments = read_csv(root, "data/raw/payments.csv")
    returns = read_csv(root, "data/raw/returns.csv")

    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"])
    transactions["month"] = transactions["transaction_date"].dt.to_period("M").astype(str)

    # Join core data for validation analysis.
    print("Creating validation datasets...")
    txn = (
        transactions
        .merge(payments[["transaction_id", "payment_method", "is_cod", "payment_status"]], on="transaction_id", how="left")
        .merge(returns[["transaction_id", "is_returned", "reverse_logistics_cost"]], on="transaction_id", how="left")
        .merge(locations[["location_id", "city", "region", "market_tier", "logistics_risk_score", "demand_index"]], on="location_id", how="left")
        .merge(products[["product_id", "category", "base_price", "product_risk_score"]], on="product_id", how="left")
        .merge(partners[["partner_id", "avg_rating", "sla_adherence_rate", "partner_failure_rate", "is_churned", "partner_status"]], on="partner_id", how="left")
    )
    txn["is_returned"] = txn["is_returned"].fillna(0).astype(int)
    txn["reverse_logistics_cost"] = txn["reverse_logistics_cost"].fillna(0)

    total_transactions = len(txn)
    delivered_orders = int((txn["is_failed"] == 0).sum())
    failed_orders = int(txn["is_failed"].sum())
    returned_orders = int(txn["is_returned"].sum())
    total_revenue = float(txn["transaction_value"].sum())
    revenue_at_risk = float(txn.loc[txn["failure_probability_simulated"] >= 0.70, "transaction_value"].sum())

    actuals = {
        "COD Share": safe_divide(txn["is_cod"].sum(), total_transactions),
        "Failure Rate": safe_divide(failed_orders, total_transactions),
        "Return Rate Among Delivered": safe_divide(returned_orders, delivered_orders),
        "Partner Churn Rate": partners["is_churned"].mean(),
    }

    kpi_validation = pd.DataFrame([
        {
            "Metric": metric,
            "Target": target,
            "Actual": actuals[metric],
            "Variance": actuals[metric] - target,
            "Status": "Pass" if abs(actuals[metric] - target) <= 0.02 else "Review",
            "Business Interpretation": {
                "COD Share": "Validates payment method distribution and COD dependency.",
                "Failure Rate": "Validates base operational failure rate used for risk modeling.",
                "Return Rate Among Delivered": "Validates post-delivery return behavior.",
                "Partner Churn Rate": "Validates annual partner churn behavior.",
            }[metric],
        }
        for metric, target in TARGETS.items()
    ])

    executive_summary = pd.DataFrame([
        ["Total Transactions", total_transactions],
        ["Total Transaction Value", total_revenue],
        ["Average Transaction Value", txn["transaction_value"].mean()],
        ["Median Transaction Value", txn["transaction_value"].median()],
        ["Failed Orders", failed_orders],
        ["Delivered Orders", delivered_orders],
        ["Returned Orders", returned_orders],
        ["Failure Rate", actuals["Failure Rate"]],
        ["COD Share", actuals["COD Share"]],
        ["Return Rate Among Delivered", actuals["Return Rate Among Delivered"]],
        ["Partner Churn Rate", actuals["Partner Churn Rate"]],
        ["Revenue at Risk: High Simulated Risk Only", revenue_at_risk],
    ], columns=["Metric", "Value"])

    payment_summary = (
        txn.groupby("payment_method")
        .agg(
            Transactions=("transaction_id", "count"),
            Transaction_Value=("transaction_value", "sum"),
            Failure_Rate=("is_failed", "mean"),
            Return_Rate=("is_returned", "mean"),
            Avg_Order_Value=("transaction_value", "mean"),
        )
        .reset_index()
        .sort_values("Transactions", ascending=False)
    )

    region_summary = (
        txn.groupby(["region", "city", "market_tier"])
        .agg(
            Transactions=("transaction_id", "count"),
            Transaction_Value=("transaction_value", "sum"),
            Failure_Rate=("is_failed", "mean"),
            Return_Rate=("is_returned", "mean"),
            Avg_Logistics_Risk=("logistics_risk_score", "mean"),
            Avg_Demand_Index=("demand_index", "mean"),
        )
        .reset_index()
        .sort_values("Transaction_Value", ascending=False)
    )

    monthly_demand = (
        txn.groupby("month")
        .agg(
            Transactions=("transaction_id", "count"),
            Transaction_Value=("transaction_value", "sum"),
            Failure_Rate=("is_failed", "mean"),
            Return_Rate=("is_returned", "mean"),
        )
        .reset_index()
    )

    category_summary = (
        txn.groupby("category")
        .agg(
            Transactions=("transaction_id", "count"),
            Transaction_Value=("transaction_value", "sum"),
            Failure_Rate=("is_failed", "mean"),
            Return_Rate=("is_returned", "mean"),
            Avg_Order_Value=("transaction_value", "mean"),
        )
        .reset_index()
        .sort_values("Transactions", ascending=False)
    )

    partner_summary = (
        partners.groupby("partner_status")
        .agg(
            Partners=("partner_id", "count"),
            Avg_Rating=("avg_rating", "mean"),
            Avg_SLA_Adherence=("sla_adherence_rate", "mean"),
            Avg_Failure_Rate=("partner_failure_rate", "mean"),
            Avg_Order_Growth=("monthly_order_growth_rate", "mean"),
            Avg_Inactive_Days=("inactive_days", "mean"),
        )
        .reset_index()
        .sort_values("Partners", ascending=False)
    )

    # ROI scenario table.
    scenario_orders = [100_000, 500_000, 1_000_000, 5_000_000]
    roi_rows = []
    for orders in scenario_orders:
        expected_failures = orders * actuals["Failure Rate"]
        preventable_failures = expected_failures * PREVENTION_SUCCESS_RATE
        gross_savings = preventable_failures * AVG_FAILED_TRANSACTION_COST
        intervention_cost = orders * 0.15 * INTERVENTION_COST_PER_ORDER  # Assume 15% of orders need intervention.
        net_savings = gross_savings - intervention_cost
        roi = safe_divide(net_savings, intervention_cost)
        roi_rows.append({
            "Monthly Orders": orders,
            "Failure Rate Used": actuals["Failure Rate"],
            "Expected Failed Orders": expected_failures,
            "Prevention Success Rate": PREVENTION_SUCCESS_RATE,
            "Prevented Failures": preventable_failures,
            "Avg Failed Transaction Cost": AVG_FAILED_TRANSACTION_COST,
            "Gross Savings": gross_savings,
            "Intervention Cost": intervention_cost,
            "Net Savings": net_savings,
            "ROI Multiple": roi,
        })
    roi_summary = pd.DataFrame(roi_rows)

    data_dictionary_path = root / "data/processed/data_dictionary.csv"
    data_dictionary = pd.read_csv(data_dictionary_path) if data_dictionary_path.exists() else pd.DataFrame()

    output_path = reports_dir / "business_validation_workbook.xlsx"
    print("Creating Excel validation workbook...")

    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        workbook = writer.book

        # Formats
        title_fmt = workbook.add_format({"bold": True, "font_size": 18, "font_color": "#FFFFFF", "bg_color": "#1F4E78", "align": "center", "valign": "vcenter"})
        subtitle_fmt = workbook.add_format({"italic": True, "font_color": "#666666"})
        header_fmt = workbook.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1F4E78", "border": 1})
        note_fmt = workbook.add_format({"text_wrap": True, "font_color": "#666666"})
        money_fmt = workbook.add_format({"num_format": "₹#,##0"})
        number_fmt = workbook.add_format({"num_format": "#,##0"})
        decimal_fmt = workbook.add_format({"num_format": "0.00"})
        pct_fmt = workbook.add_format({"num_format": "0.00%"})
        pass_fmt = workbook.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"})
        review_fmt = workbook.add_format({"bg_color": "#FFEB9C", "font_color": "#9C6500"})

        # Sheet 1: README
        readme = workbook.add_worksheet("README")
        readme.merge_range("A1:H1", "Enterprise Risk & Growth Intelligence Platform", title_fmt)
        readme.write("A3", "Phase 4: Excel Business Validation Workbook", workbook.add_format({"bold": True, "font_size": 14}))
        readme.write("A5", "Purpose", header_fmt)
        readme.merge_range("B5:H5", "Validate whether the synthetic marketplace data generated in Phase 3 matches the business assumptions and is ready for analytics, SQL, ML, Power BI, and Streamlit development.", note_fmt)
        readme.write("A7", "Important Note", header_fmt)
        readme.merge_range("B7:H7", "All data is synthetic and created for portfolio, GitHub, and interview demonstration. It should not be represented as real company data.", note_fmt)
        readme.write("A9", "Workbook Sheets", header_fmt)
        sheet_desc = [
            ["Executive Summary", "High-level KPIs and business validation status."],
            ["KPI Validation", "Checks COD share, failure rate, return rate, and partner churn against assumptions."],
            ["Payment Analysis", "Validates payment method distribution and failure by payment method."],
            ["Regional Demand", "City/region-level demand, risk, and growth signals."],
            ["Monthly Demand", "Monthly transaction trend for seasonality validation."],
            ["Category Analysis", "Category-level demand, failure, return, and AOV summary."],
            ["Partner Summary", "Partner health and churn validation summary."],
            ["ROI Calculator", "Scenario-based savings calculator for failed transaction prevention."],
            ["Data Dictionary", "Column-level descriptions from Phase 3."],
        ]
        readme.write_row("A10", ["Sheet", "Description"], header_fmt)
        for idx, row in enumerate(sheet_desc, start=11):
            readme.write_row(idx - 1, 0, row)
        readme.set_column("A:A", 24)
        readme.set_column("B:H", 36)

        # Sheet 2: Executive Summary
        executive_summary.to_excel(writer, sheet_name="Executive Summary", index=False, startrow=3)
        ws = writer.sheets["Executive Summary"]
        ws.merge_range("A1:D1", "Executive Summary", title_fmt)
        ws.write("A2", "High-level validation metrics from synthetic marketplace data.", subtitle_fmt)
        add_table(writer, executive_summary, "Executive Summary", 3, 0, "Executive_Summary")
        format_sheet(ws, executive_summary, 3, 0)
        ws.set_column("A:A", 38)
        ws.set_column("B:B", 22)
        ws.conditional_format("B11:B13", {"type": "data_bar", "bar_color": "#63C384"})
        ws.set_column("B:B", 22, decimal_fmt)

        # Sheet 3: KPI Validation
        kpi_validation.to_excel(writer, sheet_name="KPI Validation", index=False, startrow=3)
        ws = writer.sheets["KPI Validation"]
        ws.merge_range("A1:F1", "KPI Validation Against Business Assumptions", title_fmt)
        ws.write("A2", "Pass means the generated data is close enough to the target assumptions for portfolio analysis.", subtitle_fmt)
        add_table(writer, kpi_validation, "KPI Validation", 3, 0, "KPI_Validation")
        format_sheet(ws, kpi_validation, 3, 0)
        ws.set_column("B:D", 15, pct_fmt)
        ws.conditional_format("E5:E8", {"type": "text", "criteria": "containing", "value": "Pass", "format": pass_fmt})
        ws.conditional_format("E5:E8", {"type": "text", "criteria": "containing", "value": "Review", "format": review_fmt})

        # Sheet 4: Payment Analysis
        payment_summary.to_excel(writer, sheet_name="Payment Analysis", index=False, startrow=3)
        ws = writer.sheets["Payment Analysis"]
        ws.merge_range("A1:F1", "Payment Method Validation", title_fmt)
        ws.write("A2", "Checks COD share and payment-method-level failure/return behavior.", subtitle_fmt)
        add_table(writer, payment_summary, "Payment Analysis", 3, 0, "Payment_Analysis")
        format_sheet(ws, payment_summary, 3, 0)
        ws.set_column("B:B", 14, number_fmt)
        ws.set_column("C:C", 18, money_fmt)
        ws.set_column("D:E", 14, pct_fmt)
        ws.set_column("F:F", 16, money_fmt)
        chart = workbook.add_chart({"type": "column"})
        chart.add_series({"name": "Transactions", "categories": "='Payment Analysis'!$A$5:$A$10", "values": "='Payment Analysis'!$B$5:$B$10"})
        chart.set_title({"name": "Transactions by Payment Method"})
        chart.set_legend({"none": True})
        ws.insert_chart("H4", chart, {"x_scale": 1.25, "y_scale": 1.1})

        # Sheet 5: Regional Demand
        region_summary.to_excel(writer, sheet_name="Regional Demand", index=False, startrow=3)
        ws = writer.sheets["Regional Demand"]
        ws.merge_range("A1:H1", "Regional Demand and Risk Summary", title_fmt)
        ws.write("A2", "Validates city-level demand concentration, logistics risk, failure rate, and regional opportunity.", subtitle_fmt)
        add_table(writer, region_summary, "Regional Demand", 3, 0, "Regional_Demand")
        format_sheet(ws, region_summary, 3, 0)
        ws.set_column("D:D", 14, number_fmt)
        ws.set_column("E:E", 18, money_fmt)
        ws.set_column("F:G", 14, pct_fmt)
        ws.set_column("H:I", 16, decimal_fmt)
        chart = workbook.add_chart({"type": "bar"})
        top_region_rows = min(14, len(region_summary) + 4)
        chart.add_series({"name": "Transaction Value", "categories": f"='Regional Demand'!$B$5:$B${top_region_rows}", "values": f"='Regional Demand'!$E$5:$E${top_region_rows}"})
        chart.set_title({"name": "Top Cities by Transaction Value"})
        chart.set_legend({"none": True})
        ws.insert_chart("K4", chart, {"x_scale": 1.35, "y_scale": 1.25})

        # Sheet 6: Monthly Demand
        monthly_demand.to_excel(writer, sheet_name="Monthly Demand", index=False, startrow=3)
        ws = writer.sheets["Monthly Demand"]
        ws.merge_range("A1:E1", "Monthly Demand Trend", title_fmt)
        ws.write("A2", "Validates date coverage, demand trend, and seasonality before forecasting.", subtitle_fmt)
        add_table(writer, monthly_demand, "Monthly Demand", 3, 0, "Monthly_Demand")
        format_sheet(ws, monthly_demand, 3, 0)
        ws.set_column("B:B", 16, number_fmt)
        ws.set_column("C:C", 18, money_fmt)
        ws.set_column("D:E", 14, pct_fmt)
        chart = workbook.add_chart({"type": "line"})
        last_row = len(monthly_demand) + 4
        chart.add_series({"name": "Transactions", "categories": f"='Monthly Demand'!$A$5:$A${last_row}", "values": f"='Monthly Demand'!$B$5:$B${last_row}"})
        chart.set_title({"name": "Monthly Transaction Trend"})
        chart.set_legend({"none": True})
        ws.insert_chart("G4", chart, {"x_scale": 1.45, "y_scale": 1.15})

        # Sheet 7: Category Analysis
        category_summary.to_excel(writer, sheet_name="Category Analysis", index=False, startrow=3)
        ws = writer.sheets["Category Analysis"]
        ws.merge_range("A1:F1", "Category-Level Business Validation", title_fmt)
        ws.write("A2", "Validates category-level demand, failure, return, and average order value patterns.", subtitle_fmt)
        add_table(writer, category_summary, "Category Analysis", 3, 0, "Category_Analysis")
        format_sheet(ws, category_summary, 3, 0)
        ws.set_column("B:B", 14, number_fmt)
        ws.set_column("C:C", 18, money_fmt)
        ws.set_column("D:E", 14, pct_fmt)
        ws.set_column("F:F", 16, money_fmt)

        # Sheet 8: Partner Summary
        partner_summary.to_excel(writer, sheet_name="Partner Summary", index=False, startrow=3)
        ws = writer.sheets["Partner Summary"]
        ws.merge_range("A1:G1", "Partner Health and Churn Validation", title_fmt)
        ws.write("A2", "Validates partner churn, activity, SLA, rating, growth, and failure behavior.", subtitle_fmt)
        add_table(writer, partner_summary, "Partner Summary", 3, 0, "Partner_Summary")
        format_sheet(ws, partner_summary, 3, 0)
        ws.set_column("B:B", 14, number_fmt)
        ws.set_column("C:C", 14, decimal_fmt)
        ws.set_column("D:F", 18, pct_fmt)
        ws.set_column("G:G", 18, decimal_fmt)
        chart = workbook.add_chart({"type": "pie"})
        partner_last_row = len(partner_summary) + 4
        chart.add_series({"name": "Partner Status", "categories": f"='Partner Summary'!$A$5:$A${partner_last_row}", "values": f"='Partner Summary'!$B$5:$B${partner_last_row}"})
        chart.set_title({"name": "Partner Status Distribution"})
        ws.insert_chart("I4", chart, {"x_scale": 1.15, "y_scale": 1.15})

        # Sheet 9: ROI Calculator
        roi_summary.to_excel(writer, sheet_name="ROI Calculator", index=False, startrow=8)
        ws = writer.sheets["ROI Calculator"]
        ws.merge_range("A1:J1", "ROI Calculator: Failure Prevention Scenario", title_fmt)
        ws.write("A3", "Editable Assumptions", header_fmt)
        assumptions = [
            ["Average Failed Transaction Cost", AVG_FAILED_TRANSACTION_COST],
            ["Prevention Success Rate", PREVENTION_SUCCESS_RATE],
            ["Intervention Cost per Flagged Order", INTERVENTION_COST_PER_ORDER],
            ["Intervention Coverage", 0.15],
        ]
        for idx, row in enumerate(assumptions, start=4):
            ws.write_row(idx - 1, 0, row)
        ws.set_column("A:A", 34)
        ws.set_column("B:B", 18)
        ws.write("D3", "Note", header_fmt)
        ws.merge_range("E3:J6", "This is a scenario calculator using synthetic failure-rate assumptions. It estimates potential savings if high-risk transactions receive targeted interventions such as prepaid nudges, confirmation calls, or address verification.", note_fmt)
        add_table(writer, roi_summary, "ROI Calculator", 8, 0, "ROI_Calculator")
        format_sheet(ws, roi_summary, 8, 0)
        ws.set_column("A:A", 16, number_fmt)
        ws.set_column("B:B", 16, pct_fmt)
        ws.set_column("C:C", 20, number_fmt)
        ws.set_column("D:D", 20, pct_fmt)
        ws.set_column("E:E", 18, number_fmt)
        ws.set_column("F:H", 20, money_fmt)
        ws.set_column("I:I", 18, money_fmt)
        ws.set_column("J:J", 14, decimal_fmt)
        chart = workbook.add_chart({"type": "column"})
        roi_last_row = len(roi_summary) + 9
        chart.add_series({"name": "Net Savings", "categories": f"='ROI Calculator'!$A$10:$A${roi_last_row}", "values": f"='ROI Calculator'!$I$10:$I${roi_last_row}"})
        chart.set_title({"name": "Estimated Net Savings by Scale"})
        chart.set_legend({"none": True})
        ws.insert_chart("L8", chart, {"x_scale": 1.3, "y_scale": 1.15})

        # Sheet 10: Data Dictionary
        if not data_dictionary.empty:
            data_dictionary.to_excel(writer, sheet_name="Data Dictionary", index=False, startrow=3)
            ws = writer.sheets["Data Dictionary"]
            ws.merge_range("A1:C1", "Data Dictionary", title_fmt)
            ws.write("A2", "Column-level description for synthetic datasets.", subtitle_fmt)
            add_table(writer, data_dictionary, "Data Dictionary", 3, 0, "Data_Dictionary")
            format_sheet(ws, data_dictionary, 3, 0)
            ws.set_column("A:A", 18)
            ws.set_column("B:B", 30)
            ws.set_column("C:C", 80)

        # Set workbook properties.
        workbook.set_properties({
            "title": "Enterprise Risk & Growth Intelligence Platform - Phase 4 Excel Validation",
            "subject": "Synthetic data validation workbook",
            "author": "Portfolio Project",
            "comments": "All outputs are based on synthetic data generated for portfolio and interview use.",
        })

    print("\nPhase 4 Excel validation workbook created successfully.")
    print(f"File saved to: {output_path}")
    print("\nKey validation metrics:")
    print(kpi_validation[["Metric", "Target", "Actual", "Variance", "Status"]].to_string(index=False))


if __name__ == "__main__":
    main()
