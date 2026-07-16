# Ecommerce Data Engineering Project

An end-to-end data engineering project simulating a real ecommerce analytics
pipeline: **Python (pandas/numpy) → MySQL → SQL analytics → Power BI**.

## Architecture

```
generate_data.py (pandas/numpy)
        │  synthetic raw data
        ▼
   data/raw/*.csv
        │
        ▼
transform.py (pandas/numpy)   <-- cleaning, feature engineering, RFM scoring
        │
        ▼
 data/processed/*.csv
        │
        ▼
load_to_mysql.py (SQLAlchemy + PyMySQL)
        │
        ▼
   MySQL: ecommerce_dw        <-- star schema (schema.sql)
        │
        ▼
 analysis_queries.sql          <-- 10+ business queries + a reporting view
        │
        ▼
   Power BI dashboard          <-- see powerbi/PowerBI_Setup_Guide.md
```

## Folder structure

```
ecommerce_data_project/
├── data/
│   ├── raw/                  # synthetic source data (customers, products, orders, order_items, payments)
│   └── processed/            # cleaned/enriched tables ready for MySQL & Power BI
├── etl/
│   ├── generate_data.py      # step 1: synthesize realistic raw data
│   ├── transform.py          # step 2: clean + feature engineer with pandas/numpy
│   └── load_to_mysql.py      # step 3: load into MySQL via SQLAlchemy
├── sql/
│   ├── schema.sql            # star-schema DDL (dims + facts)
│   └── analysis_queries.sql  # business/reporting SQL + a Power BI view
├── notebooks/
│   ├── eda.py                # exploratory analysis + chart generation
│   └── charts/               # output PNGs (revenue trend, category mix, etc.)
├── powerbi/
│   └── PowerBI_Setup_Guide.md  # connection steps, data model, DAX measures
├── requirements.txt
├── .env.example
└── README.md
```

## Dataset

Synthetic but realistic, generated with numpy random distributions:

| Table          | Rows (approx.) | Description                          |
|----------------|---------------:|---------------------------------------|
| customers      | 2,000          | Customer profile, segment, signup date |
| products       | ~98            | 6 categories, price & cost per SKU     |
| orders         | 12,000         | Order header, status, channel          |
| order_items    | ~25,000        | Line items per order                   |
| payments       | ~8,600         | Payment method & status                |

## Setup & run order

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic raw data
cd etl
python generate_data.py

# 3. Clean & engineer features
python transform.py

# 4. Create the MySQL database + tables
mysql -u root -p < ../sql/schema.sql

# 5. Configure DB credentials
cp ../.env.example ../.env   # then edit with your MySQL password

# 6. Load processed data into MySQL
python load_to_mysql.py

# 7. (Optional) Run exploratory analysis / generate charts
cd ../notebooks
python eda.py

# 8. Open MySQL Workbench and run sql/analysis_queries.sql for reporting queries
# 9. Open Power BI Desktop and follow powerbi/PowerBI_Setup_Guide.md
```

## Key features

- **Star schema** design (`dim_customers`, `dim_products`, `fact_orders`,
  `fact_order_items`, `fact_payments`) with proper foreign keys and indexes.
- **RFM customer segmentation** (Recency/Frequency/Monetary quartile scoring)
  computed in pandas using `numpy`/`pd.qcut`.
- **10+ production-style SQL queries**: revenue trends, category profitability,
  top products/customers, channel mix, cohort signups, discount impact.
- **A pre-joined SQL view** (`vw_order_summary`) for simpler Power BI modeling.
- **DAX measure library** for revenue, profit margin, MoM growth, repeat-purchase rate.
- Clean separation of raw vs. processed data, mirroring a real medallion
  (bronze/silver) pattern.

## Tech stack

Python 3.10+, pandas, numpy, SQLAlchemy, PyMySQL, MySQL 8.0+, matplotlib, Power BI Desktop.

## Notes

- All data is synthetically generated (`np.random.seed(42)` for reproducibility) —
  no real customer data is used.
- `load_to_mysql.py` reads DB credentials from environment variables (or `.env`),
  never hardcode real credentials into version control.
