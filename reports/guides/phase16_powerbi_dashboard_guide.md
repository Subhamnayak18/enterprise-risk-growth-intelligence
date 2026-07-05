# Phase 16 — Power BI Dashboard Guide

## Objective

Build a professional Power BI dashboard suite for the Enterprise Risk & Growth Intelligence Platform.

The dashboard should support leadership, operations, risk, partner management, growth, and decision intelligence teams.

## Output

Create a Power BI file:

`dashboards/powerbi_dashboard.pbix`

Also save screenshots in:

`dashboards/dashboard_screenshots/`

## Step 1: Export Power BI-ready data

Run:

```powershell
python src/powerbi_export.py
```

This creates:

`data/powerbi/`

## Step 2: Import data into Power BI Desktop

In Power BI Desktop:

1. Click **Get Data**
2. Choose **Text/CSV** or **Folder**
3. Load CSV files from `data/powerbi/`
4. Click **Transform Data** if column types need correction
5. Click **Close & Apply**

## Step 3: Create relationships

Use:

`dashboards/powerbi_relationship_model.md`

## Step 4: Add DAX measures

Use:

`dashboards/dax_measures.md`

## Step 5: Build 5 dashboard pages

Use:

`dashboards/powerbi_dashboard_plan.md`

Pages:

1. Executive Dashboard
2. Risk Dashboard
3. Partner Health Dashboard
4. Demand Forecast Dashboard
5. Decision Intelligence Dashboard

## Step 6: Save screenshots

Use:

`dashboards/powerbi_screenshot_checklist.md`

## Acceptance Criteria

| Requirement | Status |
|---|---|
| Power BI-ready CSV files exported | Pending |
| Data loaded into Power BI | Pending |
| Relationships created | Pending |
| DAX measures added | Pending |
| Executive Dashboard created | Pending |
| Risk Dashboard created | Pending |
| Partner Dashboard created | Pending |
| Demand Dashboard created | Pending |
| Decision Intelligence Dashboard created | Pending |
| Screenshots saved | Pending |
| `.pbix` file saved | Pending |

## Interview Explanation

In Phase 16, the analytics outputs were converted into a Power BI dashboard suite. The dashboards were designed around business decisions instead of only metrics: executive monitoring, risk prioritization, partner intervention, regional expansion, and action recommendation tracking.
