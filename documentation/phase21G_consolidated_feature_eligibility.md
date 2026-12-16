# Phase 21G – Consolidated Feature Eligibility Decision

## 1. Objective

Consolidate Phase 21B–21F findings and determine whether order-item,
menu and promotion features can be approved for a second-generation
delivery-time prediction experiment.

## 2. Prediction Point

**Option A:** Customer places the order.

Target: `DeliveryTimeMinutes`

Candidate cohort: 13,426 orders.

The model estimates delivery duration conditional on the order
eventually being delivered. It does not predict cancellation or
delivery success.

## 3. Order-item and menu linkage

| Metric | Result |
|---|---:|
| Candidate orders with items | 13,416 |
| Candidate orders without items | 10 |
| Candidate item rows | 27,642 |
| Menu-matched item rows | 27,642 |
| Unmatched menu rows | 0 |
| Orders with multiple item rows | 8,642 |
| Orders with one item row | 4,774 |

All candidate item rows matched menu records. This establishes
relational linkage, not historical menu availability.

## 4. Item data quality

| Check | Missing | Zero | Negative | Positive |
|---|---:|---:|---:|---:|
| Quantity | 0 | 0 | 259 | 27383 |
| UnitPrice | 0 | 0 | 0 | 27642 |
| TotalPrice | 4 | 0 | 0 | 27638 |

PreparationTime:

- Missing: 0
- Zero: 0
- Negative: 0
- Minimum: 3.0 minutes
- Median: 17.0 minutes
- Maximum: 48.0 minutes

There are 259 negative-quantity item rows
across 257 orders.

All four missing TotalPrice records have quantity -1.
Their calculated quantity × UnitPrice values are not treated as
verified business totals.

Negative quantities may represent returns, corrections or data
anomalies. Their meaning has not been established.

## 5. Menu price comparison

- Rows with both UnitPrice and current menu Price:
  27,642
- Equal prices:
  27,356
- Different prices:
  286

The 286
differences do not establish which price is correct. Historical menu
versions and effective dates are unavailable in the current audit.

## 6. Promotion audit

| Metric | Result |
|---|---:|
| Candidate orders with coupon codes | 4,745 |
| Matching promotion codes | 4,745 |
| Unmatched coupon codes | 0 |
| Promotion rows | 300 |
| Unique promotion codes | 300 |

Coupon linkage is complete. However, StartDate and EndDate contain
mixed date formats, including ambiguous slash and dash formats.
Promotion validity at order time has not been established.

## 7. Order-level anomaly impact

| Metric | Result |
|---|---:|
| Orders containing negative quantities | 257 |
| Mixed positive and negative item orders | 201 |
| Negative-only item orders | 56 |
| Net quantity zero orders | 30 |
| Net quantity below zero orders | 93 |

No orders were removed based on these anomalies.

## 8. Delivery-time comparison

| Metric | Negative quantity present | No negative quantity |
|---|---:|---:|
| Orders | 257 | 13,169 |
| Mean | 40.089 | 40.065 |
| Median | 37.0 | 36.0 |
| P90 | 59.4 | 61.0 |
| P95 | 70.0 | 72.0 |
| Maximum | 257 | 399 |

Mean difference (affected minus unaffected):
0.024 minutes.

This is a descriptive comparison only. It does not establish
causality, statistical equivalence or record validity.

## 9. Final feature decisions

| Feature | Decision | Reason |
|---|---|---|
| OrderHour | APPROVED | Available at order placement |
| OrderMinute | APPROVED | Available at order placement |
| Quantity | HOLD | Negative values require business interpretation |
| NetQuantity | HOLD | Depends on unresolved negative quantities |
| ItemCount | HOLD | Historical feature construction not yet validated |
| UnitPrice | HOLD | Prediction-time availability needs proof |
| TotalPrice | HOLD | Four missing values and timing concerns |
| PreparationTime | HOLD | Historical menu validity unverified |
| FoodName | HOLD | Historical menu version unavailable |
| Category | HOLD | Historical menu version unavailable |
| MenuPrice | HOLD | 286 differences from UnitPrice |
| Availability | HOLD | Historical menu availability unverified |
| CouponCode | HOLD | Promotion timing and validity unresolved |
| PromotionAttributes | HOLD | Date formats and historical validity unresolved |
| DeliveryPartnerID | REJECT | Assigned after prediction point |
| OrderStatus | REJECT | Post-order information |
| CustomerFeedback | REJECT | Post-delivery information |
| FeedbackRating | REJECT | Post-delivery information |
| PaymentOutcome | REJECT | Not approved at prediction point |

## 10. Final conclusion

Only `OrderHour` and `OrderMinute` remain approved.

No new item, menu or promotion feature is approved in Phase 21G.
Relational matches and complete column coverage do not prove
historical availability at order placement.

## 11. Data governance

- Raw, processed and analytics datasets remain unchanged.
- Negative quantities remain preserved.
- Missing totals remain missing.
- Ambiguous dates remain unresolved.
- No orders are excluded solely due to item anomalies.
- The first experiment's test set and evaluation remain frozen.

## 12. Next phase

Phase 22: Seek source-level historical evidence for candidate
predictors. Build a separately versioned second-generation dataset
only after additional features pass prediction-time eligibility checks.
