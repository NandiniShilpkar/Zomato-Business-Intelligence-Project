

\# Phase 13C – Final Baseline Design Decision



\## Prediction objective

Predict delivery duration in minutes when the customer places an order.



\## Prediction point

Order placement, before restaurant acceptance and delivery partner assignment.



\## Training cohort

\- Delivered: 11,289 records

\- Delivered Late: 2,137 records

\- Total: 13,426 records

\- Target must be positive and non-null.



\## Approved baseline inputs

\- OrderHour

\- OrderMinute



\## Target

\- DeliveryTimeMinutes



\## Audit identifier

\- OrderID



\## Excluded from model inputs

\- OrderStatus

\- CustomerID and customer profile fields

\- RestaurantID and restaurant profile fields

\- DeliveryPartnerID and delivery partner profile fields

\- Feedback and ratings

\- Payment fields

\- Traffic and weather

\- Unverified financial fields



\## Cohort limitation

Training examples are selected using final order status.

The model therefore estimates delivery duration conditional on

the order eventually being delivered.



It does not predict cancellation or delivery success.



\## Data limitations

\- Historical customer and restaurant profile snapshots unavailable.

\- Ambiguous order dates remain unresolved.

\- Traffic observations are generally stale.

\- Weather observation timestamps are unavailable.

\- Extreme positive delivery times require further investigation.



\## Data governance

\- Raw data unchanged.

\- Processed data unchanged.

\- Analytics tables unchanged.

\- ML dataset will be stored separately.

\- OrderStatus retained only in audit metadata, never as a predictor.



Status: Baseline design approved for dataset construction.



