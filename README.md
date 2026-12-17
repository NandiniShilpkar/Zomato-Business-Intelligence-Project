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

The project includes delivery-time prediction experiments using
chronological train, validation and test datasets.

#### Prediction use case

The intended prediction point is order placement, before a delivery
partner is assigned.

The temporal modelling experiment uses only these five order-time
features:

- OrderHour
- OrderMinute
- OrderDayOfWeek
- OrderMonth
- IsWeekend

DeliveryPartnerID and final OrderStatus are excluded because they are
not reliably available at the intended prediction point.
LongDeliveryFlag is excluded because it is derived directly from the
delivery-time target and would cause target leakage.

#### Data preparation and temporal evaluation

The modelling cohort contains completed orders with valid positive
delivery-time targets and successfully parsed order dates.

- Training records: 7,192
- Validation records: 1,542
- Test records: 1,539
- The chronological split has no overlapping OrderIDs.
- The 137 negative delivery-time records in the original completed-order
  cohort were excluded from modelling.
- Positive extreme delivery times were retained rather than capped or
  deleted.

The original source also contains 4,808 ambiguous or unparsed order
dates. These were not guessed during temporal feature preparation.

#### Temporal experiment results

The median baseline was selected using validation MAE. It predicts the
training-set median delivery time of 36 minutes.

Validation results:

| Model | MAE | RMSE | R-squared |
|---|---:|---:|---:|
| Median Baseline | 13.0214 | 26.9679 | -0.0227 |
| Linear Regression | 13.5404 | 26.6719 | -0.0004 |
| Gradient Boosting | 13.6735 | 26.7293 | -0.0047 |
| Random Forest | 15.6784 | 29.1045 | -0.1912 |
| Decision Tree | 21.0707 | 38.4730 | -1.0815 |

Final test evaluation of the selected median baseline:

| Metric | Test result |
|---|---:|
| Test records | 1,539 |
| MAE | 13.0000 minutes |
| RMSE | 26.3974 minutes |
| R-squared | -0.0225 |

The test set was evaluated after model selection. It was not used for
feature selection or model tuning.

The negative R-squared indicates that the selected baseline does not explain
meaningful variation in delivery times. The tested features provide
limited predictive signal. These results should not be represented as
evidence of a production-ready prediction system.

#### Extreme delivery-time analysis

The original completed-order cohort contains 89 positive delivery-time
records above 120 minutes. These values were retained.

A source audit confirmed that the 10 extreme validation records above
120 minutes matched their original source OrderIDs and target values.
This confirms consistency with the supplied source, not independent
real-world accuracy.

The final test sensitivity report separates 1,529 records with
delivery times of 120 minutes or less from 10 records above 120 minutes.

- Records at or below 120 minutes: MAE 11.3741 minutes.
- Records above 120 minutes: MAE 261.6000 minutes.
- All test records combined: MAE 13.0000 minutes.

This is a diagnostic breakdown of the already-evaluated test set. It
was not used for model selection or tuning.

#### Separate earlier experiment

An earlier, non-temporal experiment used a different split and feature
setup. Its reported test MAE values were:

| Model | MAE |
|---|---:|
| Dummy Median | 13.453835 |
| Ridge Cyclical | 13.963752 |
| Linear Raw | 13.980445 |
| Random Forest Raw | 14.886742 |
| Random Forest Cyclical | 14.896530 |

These results belong to a separate experiment and are not directly
comparable with the chronological evaluation above.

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


