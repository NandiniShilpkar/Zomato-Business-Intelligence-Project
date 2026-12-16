\# Date Standardization Decision Report



\## 1. Objective

Investigate mixed date formats in the Zomato analytics dataset without modifying original records.



\## 2. Dataset

\- Table: `analytics.orders`

\- Total records: 20,500

\- Unique orders: 20,500



\## 3. Date Format Classification



| Classification | Records | Converted |

|---|---:|---:|

| YYYY\_MM\_DD\_DOT | 4,153 | 4,153 |

| ISO\_YYYY\_MM\_DD | 4,074 | 4,074 |

| DD\_MM\_YYYY\_DASH | 2,543 | 2,543 |

| MM\_DD\_YYYY\_SLASH | 2,489 | 2,489 |

| DD\_MM\_YYYY\_SLASH | 2,433 | 2,433 |

| AMBIGUOUS\_SLASH | 3,189 | 0 |

| AMBIGUOUS\_DASH | 1,619 | 0 |

| \*\*Total\*\* | \*\*20,500\*\* | \*\*15,692\*\* |



\## 4. Validation

\- Converted records: 15,692

\- Year mismatches: 0

\- Date component mismatches: 0

\- Unique order IDs preserved: 20,500



\## 5. Payment Date Cross-Validation



Payment dates also contain mixed formats.



| Ambiguous format | Records compared | DD/MM before payment | MM/DD before payment |

|---|---:|---:|---:|

| DASH | 627 | 627 | 349 |

| SLASH | 1,290 | 686 | 1,290 |



These comparisons provide supporting evidence only, not definitive proof of source date conventions.



\## 6. Final Decision

\- Preserve original date columns.

\- Keep ambiguous dates unconverted.

\- Do not modify staging or raw datasets.

\- Use the audit view for validated date analysis.

\- Revisit ambiguous dates when reliable source-level evidence becomes available.



\## 7. Current Status

15,692 of 20,500 order dates (76.55%) are standardized in the audit view. The remaining 4,808 records are retained as ambiguous.



\*\*Status: PARTIALLY VALIDATED — AMBIGUOUS DATES PENDING\*\*

