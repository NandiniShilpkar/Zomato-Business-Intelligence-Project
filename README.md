# Zomato Business Intelligence & Delivery Time Prediction Platform

## Project Overview

An end-to-end Business Intelligence and Machine Learning capstone project focused on analysing a Zomato-themed food delivery operations dataset.

The project covers data inspection, quality auditing, cleaning, PostgreSQL analytics, exploratory data analysis, business reporting and delivery-time prediction experiments.

**Classification:** Internal Training Use  
**Project type:** Business Intelligence, Data Analytics and Machine Learning

## Project Objectives

- Inspect and assess the quality of operational datasets.
- Clean and validate data while preserving data-quality evidence.
- Store and analyse structured data using PostgreSQL.
- Develop SQL-based business performance analyses.
- Visualise operational and customer metrics using Python.
- Explore delivery-time prediction using machine learning.
- Translate findings into actionable business recommendations.

## Technology Stack

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- Streamlit
- Plotly
- PostgreSQL
- SQL
- Power BI (six-page dashboard developed; PBIX retained in the private submission package and excluded from this public repository)

## Dataset

The project uses an internally supplied Zomato-themed analytics capstone dataset.

The accompanying project documentation describes it as an operational snapshot covering multiple Indian cities over a 24-month window.

The original publisher and data-generation methodology have not been independently verified. Therefore, this project does not claim that the supplied records are verified Zomato production data.

The dataset contains operational entities such as:

- Cities
- Customers
- Restaurants
- Menu items
- Orders
- Order items
- Payments
- Delivery partners
- Customer feedback
- Promotions
- Traffic
- Weather

## Project Workflow

### 1. Data Inspection and Quality Assessment

- Inspected source CSV files.
- Profiled datasets and missing values.
- Audited primary and foreign key relationships.
- Identified duplicate and orphan records.
- Generated data-quality reports.

### 2. Data Cleaning and Validation

- Implemented cleaning scripts.
- Preserved missing-value indicators where applicable.
- Removed identified duplicate records according to the cleaning workflow.
- Validated key relationships.
- Retained data-quality issues that could not be safely resolved.

### 3. PostgreSQL Analytics

- Created the `zomato_analytics` database.
- Loaded analytical tables into the `analytics` schema.
- Created date-audit views.
- Executed 24 SQL business analysis queries.
- Validated SQL result files.

### 4. Exploratory Data Analysis

Generated 40 visualisations covering:

- Order status
- Delivery performance
- Hourly order volume
- City performance
- Restaurant performance
- Cuisine analysis
- Customer behaviour
- Membership
- Payment status and methods
- Promotions
- Customer feedback
- Menu categories
- Delivery partners
- Traffic and weather
- Order-item categories

The charts are stored in:

`reports/phase24a_eda/charts/`

### 5. Business Findings

The Phase 24B report contains 27 structured findings derived from SQL result files.

Key descriptive observations include:

- 20,500 orders in the order-status analysis.
- 55.64% marked Delivered.
- 22.31% marked Cancelled.
- 11.53% marked Food Not Delivered.
- 10.52% marked Delivered Late.
- Average positive recorded delivery time for Delivered orders: 35.40 minutes.
- Highest order volume among the returned city results: Delhi, with 981 orders.

See:

`reports/phase24b_eda/phase24b_eda_business_findings.md`

### 6. Machine Learning Experiments

Delivery-time prediction experiments and benchmark evaluations are documented in the project.

The modelling analysis identified important limitations:

- The prediction cohort contains orders eventually marked Delivered or Delivered Late with positive delivery time.
- The prediction target is conditional on eventual delivery.
- Only OrderHour and OrderMinute were approved as features for the original order-placement prediction point.
- Other operational features were held or rejected because their availability at prediction time was not established.
- The median baseline outperformed the tested machine learning models on the frozen test set.

Test-set MAE comparison:

| Model | MAE |
|---|---:|
| Dummy Median | 13.453835 |
| Ridge Cyclical | 13.963752 |
| Linear Raw | 13.980445 |
| Random Forest Raw | 14.886742 |
| Random Forest Cyclical | 14.896530 |

The results do not establish a production-ready predictive model. The baseline comparison is retained as an important experimental finding.

## Important Data Limitations

- Original dataset publisher and generation methodology are unverified.
- Mixed and ambiguous date formats limit reliable time-series analysis.
- Recorded order amounts are not independently verified revenue.
- Traffic and weather observations are not proven to be available at order-placement time.
- Missing values are not automatically treated as zero.
- Descriptive associations do not establish causation.
- Restaurant cancellation rates may be unstable for low-volume restaurants.

## Important Directories

| Directory | Purpose |
|---|---|
| `data/raw/` | Supplied source datasets |
| `data/processed/` | Cleaned datasets |
| `data/analytics/` | Analytical data and SQL outputs |
| `src/` | Python source scripts |
| `sql/` | SQL queries |
| `models/` | Model artefacts |
| `reports/` | Analysis reports and charts |
| `documentation/` | Technical and governance documentation |
| `tests/` | Project tests |

## Environment Setup

Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure PostgreSQL credentials using `.env.example` as a template.

Do not commit `.env` or share database passwords.

## Reproducing Selected Analysis Steps

Run commands from the project root with the virtual environment activated.

Data key audit:

```powershell
python -m src.key_audit
```

SQL analytical queries:

```powershell
python src/run_phase23b_sql.py
```

EDA chart generation:

```powershell
python src/run_phase24a_eda.py
```

EDA report generation:

```powershell
python src/generate_phase24b_report.py
```

These commands assume their required input data and database setup are available. Do not rerun data loading or cleaning blindly against an existing database.

## Phase 24A and 24B Outputs

Phase 24A:

- 40 chart images
- Chart inventory CSV
- EDA summary JSON

Phase 24B:

- `phase24b_eda_business_findings.md`
- `phase24b_business_findings.csv`
- `phase24b_execution_summary.json`

## Dashboard Status

- Power BI: Six-page dashboard developed. The PBIX file is retained in the private submission package and excluded from this public repository.
- Streamlit: Six-page application developed. Cloud deployment and hosted database configuration are pending.
- Reports, datasets and model artefacts are excluded from this public repository.

## Conclusion

This project demonstrates an end-to-end analytics workflow involving data quality assessment, Python, SQL, PostgreSQL, exploratory analysis, business reporting and machine learning evaluation.

It also documents the limitations of the supplied dataset and the predictive experiments transparently rather than overstating model performance.


