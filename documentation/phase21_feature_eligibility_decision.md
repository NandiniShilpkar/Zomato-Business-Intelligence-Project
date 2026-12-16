# Phase 21 – Historical Feature Availability and Leakage Decision

## 1. Prediction Point

Option A: Customer places the order.

The prediction must use only information available at this point.
The target is DeliveryTimeMinutes.

## 2. Approved Features

| Feature | Decision | Reason |
|---|---|---|
| OrderHour | APPROVED | Available when order is placed |
| OrderMinute | APPROVED | Available when order is placed |

These are the only currently approved baseline predictors.

## 3. Held Features – Historical Availability Not Proven

| Feature | Decision | Reason |
|---|---|---|
| Customer Age | HOLD | Current customer profile may not represent historical values |
| Customer Gender | HOLD | Historical snapshot unavailable |
| Customer Membership | HOLD | Membership status at order time unverified |
| Preferred Cuisine | HOLD | Historical profile availability unverified |
| Customer Registration Date | HOLD | Date parsing and historical interpretation require validation |
| Restaurant Cuisine | HOLD | Historical restaurant snapshot unavailable |
| Restaurant Area | HOLD | Historical availability unverified |
| Restaurant Type | HOLD | Historical availability unverified |
| Restaurant Opening/Closing Time | HOLD | Historical values unverified |
| Restaurant Average Cost | HOLD | Historical values unverified |
| Restaurant Rating | HOLD | May include reviews received after the order |
| Traffic | HOLD | Average matched observation age was approximately 30.5 hours |
| Weather | HOLD | Same-day observations are not proven available at prediction time |
| Customer City | HOLD | Customer and restaurant city differ for many records; meaning unresolved |
| Financial Fields | HOLD | Availability and calculation timing not verified |

## 4. Rejected Features – Leakage or Post-Order Information

| Feature | Decision | Reason |
|---|---|---|
| OrderStatus | REJECT | Determined after order placement |
| DeliveryPartnerID | REJECT | Partner assignment occurs after the prediction point |
| Delivery Partner Attributes | REJECT | Not available at Option A |
| Customer Feedback | REJECT | Post-delivery information |
| Feedback Rating | REJECT | Post-delivery information |
| Review/Sentiment | REJECT | Post-delivery information |
| Payment Outcomes | REJECT | Payment outcome information is not approved for this prediction point |
| Transaction Identifiers | REJECT | Not a valid pre-order predictor |
| Customer TotalOrders | REJECT | May include future orders |

## 5. Target and Cohort

- Candidate cohort: Delivered and Delivered Late orders.
- Candidate rows: 13,426.
- Target: DeliveryTimeMinutes.
- Target must be positive.
- The model estimates delivery duration conditional on an order eventually being delivered.
- This model does not predict cancellation or delivery success.

## 6. Data Quality Decisions

- Preserve original raw data.
- Preserve processed data and analytics tables.
- Do not guess ambiguous dates.
- Do not delete or cap extreme delivery times without supporting evidence.
- Keep missing values visible.
- Do not use post-order information as predictors.

## 7. First Experiment – Frozen Benchmark

The first experiment's test results must remain unchanged.

| Model | Test MAE |
|---|---:|
| Dummy Median | 13.4538 |
| Ridge Cyclical | 13.9638 |
| Linear Regression Raw | 13.9804 |
| Random Forest Raw | 14.8867 |
| Random Forest Cyclical | 14.8965 |

Conclusion: No tested ML model outperformed the Dummy Median benchmark. Order time alone has weak predictive power.

## 8. Phase 21 Conclusion

Only OrderHour and OrderMinute are currently approved.

No additional feature will be added until its historical availability at order placement is demonstrated using reliable source evidence.

The first experiment and its reserved test results remain frozen.

## 9. Next Phase

Phase 22: Identify and validate additional pre-order features using source-level evidence, then build a separately versioned second-generation dataset only if new features pass the eligibility checks.
