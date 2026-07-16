# Power BI Setup Guide — Ecommerce Dashboard

This project's MySQL warehouse (`ecommerce_dw`) is designed as a star schema,
which maps directly onto a Power BI data model.

## 1. Connect Power BI to MySQL

1. Install the **MySQL Connector/NET** (required by Power BI Desktop to talk to MySQL).
2. In Power BI Desktop: `Get Data` → `More...` → `Database` → `MySQL database`.
3. Server: `localhost:3306` (or your host/port), Database: `ecommerce_dw`.
4. Choose **Import** mode (recommended for this dataset size) or DirectQuery if you want live data.
5. Select these tables/views:
   - `dim_customers`
   - `dim_products`
   - `fact_orders`
   - `fact_order_items`
   - `fact_payments`
   - `vw_order_summary` (optional pre-joined view from analysis_queries.sql)

Alternative (no MySQL server needed): load the CSVs directly from
`data/processed/` using `Get Data → Text/CSV` — same schema, works offline.

## 2. Build the data model

In Power BI's Model view, create these relationships (should mostly auto-detect):

| From                    | To                  | Cardinality  |
|--------------------------|---------------------|--------------|
| fact_orders[customer_id] | dim_customers[customer_id] | Many-to-1 |
| fact_order_items[order_id] | fact_orders[order_id] | Many-to-1 |
| fact_order_items[product_id] | dim_products[product_id] | Many-to-1 |
| fact_payments[order_id]  | fact_orders[order_id] | Many-to-1 |

## 3. Add a Date table

Use Power Query or DAX to create a calendar table for time intelligence:

```
DateTable = CALENDAR (DATE(2024,1,1), DATE(2026,12,31))
```

Mark it as a **Date Table** (Model view → right-click → "Mark as Date Table"),
then relate `DateTable[Date]` to `fact_orders[order_date]`.

## 4. Suggested DAX measures

```
Total Revenue =
CALCULATE(SUM(fact_orders[order_total]), fact_orders[status] = "Completed")

Total Orders =
CALCULATE(DISTINCTCOUNT(fact_orders[order_id]), fact_orders[status] = "Completed")

Average Order Value =
DIVIDE([Total Revenue], [Total Orders])

Total Profit =
SUMX(
    fact_order_items,
    fact_order_items[line_total] -
        (RELATED(dim_products[unit_cost]) * fact_order_items[quantity])
)

Profit Margin % =
DIVIDE([Total Profit], [Total Revenue])

Revenue MoM Growth % =
VAR CurrMonth = [Total Revenue]
VAR PrevMonth = CALCULATE([Total Revenue], DATEADD(DateTable[Date], -1, MONTH))
RETURN DIVIDE(CurrMonth - PrevMonth, PrevMonth)

Repeat Customer Rate =
VAR RepeatCustomers =
    CALCULATE(
        DISTINCTCOUNT(fact_orders[customer_id]),
        FILTER(
            VALUES(fact_orders[customer_id]),
            CALCULATE(COUNTROWS(fact_orders)) > 1
        )
    )
RETURN DIVIDE(RepeatCustomers, DISTINCTCOUNT(fact_orders[customer_id]))
```

## 5. Suggested dashboard pages

1. **Executive Overview** — KPI cards (Revenue, Orders, AOV, Profit Margin), monthly
   revenue trend line, revenue by channel donut.
2. **Product Performance** — top products bar chart, category treemap, margin % by category.
3. **Customer Insights** — RFM segment matrix (use `customer_rfm_metrics.csv`), country
   map, new customers over time, top 10 customers table.
4. **Operations** — order status funnel, payment method mix, cancellations/returns trend.

## 6. Row-level security (optional)

If you want to demo enterprise features, add an RLS role filtering
`dim_customers[country]` to simulate region-based access control for
regional sales managers.
