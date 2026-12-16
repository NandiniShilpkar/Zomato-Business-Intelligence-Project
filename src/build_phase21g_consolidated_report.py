from pathlib import Path
import json
import pandas as pd

REPORTS = Path("data/reports")
DOCS = Path("documentation")
DOCS.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. Load all completed audit reports
# --------------------------------------------------

files = {
    "21B": "phase21b_candidate_source_audit.json",
    "21C": "phase21c_order_item_integrity.json",
    "21D": "phase21d_item_anomaly_summary.json",
    "21E": "phase21e_order_impact_summary.json",
    "21F": "phase21f_anomaly_group_comparison.json",
}

audit = {}

for phase, filename in files.items():
    path = REPORTS / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Required audit report missing: {path}"
        )
    with path.open("r", encoding="utf-8") as f:
        audit[phase] = json.load(f)

b = audit["21B"]
c = audit["21C"]
d = audit["21D"]
e = audit["21E"]
f = audit["21F"]

item = b["order_item_audit"]
promo = b["promotion_audit"]
quantity = c["quantity"]
unit_price = c["unit_price"]
total_price = c["total_price"]
prep = c["preparation_time"]

groups = {
    row["group"]: row
    for row in f["comparison"]
}

affected = groups["Negative quantity present"]
unaffected = groups["No negative quantity"]

# --------------------------------------------------
# 2. Build consolidated findings
# --------------------------------------------------

findings = {
    "phase": "21G",
    "title": "Historical Feature Availability and Item Feature Eligibility",
    "candidate_orders": 13426,
    "prediction_point": "Customer places the order",
    "target": "DeliveryTimeMinutes",
    "approved_features": ["OrderHour", "OrderMinute"],
    "order_item_audit": {
        "orders_with_items": item["candidate_orders_with_items"],
        "orders_without_items": item["candidate_orders_without_items"],
        "item_rows": item["candidate_order_item_rows"],
        "menu_matched_rows": item["item_rows_with_menu_match"],
        "unmatched_menu_rows": item["item_rows_without_menu_match"],
        "multiple_item_orders": item["orders_with_multiple_item_rows"],
        "single_item_orders": item["orders_with_one_item_row"],
    },
    "menu_price_comparison": item["unit_price_vs_current_menu_price"],
    "quantity_integrity": quantity,
    "unit_price_integrity": unit_price,
    "total_price_integrity": total_price,
    "preparation_time_integrity": prep,
    "promotion_audit": {
        "orders_with_coupon": promo["candidate_orders_with_coupon_code"],
        "matched_coupon_orders": promo[
            "candidate_coupon_orders_matching_promotion_code"
        ],
        "unmatched_coupon_orders": promo[
            "candidate_coupon_orders_not_matching_promotion_code"
        ],
        "promotion_rows": promo["promotion_rows"],
        "date_formats": promo["promotion_date_format_counts"],
    },
    "anomaly_impact": {
        "orders_with_negative_quantity": e[
            "orders_with_negative_quantity"
        ],
        "mixed_positive_negative_orders": e[
            "orders_with_mixed_positive_negative_items"
        ],
        "negative_only_orders": e[
            "orders_with_only_negative_quantity_rows"
        ],
        "negative_item_rows": e["negative_quantity_item_rows"],
        "net_quantity_zero_orders": e["net_quantity_zero_orders"],
        "net_quantity_negative_orders": e[
            "net_quantity_negative_orders"
        ],
    },
    "delivery_time_group_comparison": {
        "negative_quantity_present": affected,
        "no_negative_quantity": unaffected,
        "mean_difference_minutes": round(
            affected["mean_delivery_minutes"]
            - unaffected["mean_delivery_minutes"], 3
        ),
    },
    "feature_decisions": {
        "OrderHour": "APPROVED",
        "OrderMinute": "APPROVED",
        "Quantity": "HOLD",
        "NetQuantity": "HOLD",
        "ItemCount": "HOLD",
        "UnitPrice": "HOLD",
        "TotalPrice": "HOLD",
        "PreparationTime": "HOLD",
        "FoodName": "HOLD",
        "Category": "HOLD",
        "MenuPrice": "HOLD",
        "Availability": "HOLD",
        "CouponCode": "HOLD",
        "PromotionAttributes": "HOLD",
        "DeliveryPartnerID": "REJECT",
        "OrderStatus": "REJECT",
        "CustomerFeedback": "REJECT",
        "FeedbackRating": "REJECT",
        "PaymentOutcome": "REJECT",
    },
    "overall_decision": (
        "Only OrderHour and OrderMinute are approved. "
        "No item-level or promotion feature is approved because "
        "historical availability at the prediction point is unverified."
    ),
    "data_governance": [
        "Raw, processed and analytics datasets remain unchanged.",
        "No anomalous quantities were deleted or corrected.",
        "No missing totals were reconstructed.",
        "No ambiguous promotion dates were guessed.",
        "No orders were excluded based on item anomalies.",
        "The first experiment and its reserved test results remain frozen.",
    ],
}

# --------------------------------------------------
# 3. Generate Markdown decision document
# --------------------------------------------------

markdown = f"""# Phase 21G – Consolidated Feature Eligibility Decision

## 1. Objective

Consolidate Phase 21B–21F findings and determine whether order-item,
menu and promotion features can be approved for a second-generation
delivery-time prediction experiment.

## 2. Prediction Point

**Option A:** Customer places the order.

Target: `DeliveryTimeMinutes`

Candidate cohort: {findings['candidate_orders']:,} orders.

The model estimates delivery duration conditional on the order
eventually being delivered. It does not predict cancellation or
delivery success.

## 3. Order-item and menu linkage

| Metric | Result |
|---|---:|
| Candidate orders with items | {item['candidate_orders_with_items']:,} |
| Candidate orders without items | {item['candidate_orders_without_items']:,} |
| Candidate item rows | {item['candidate_order_item_rows']:,} |
| Menu-matched item rows | {item['item_rows_with_menu_match']:,} |
| Unmatched menu rows | {item['item_rows_without_menu_match']:,} |
| Orders with multiple item rows | {item['orders_with_multiple_item_rows']:,} |
| Orders with one item row | {item['orders_with_one_item_row']:,} |

All candidate item rows matched menu records. This establishes
relational linkage, not historical menu availability.

## 4. Item data quality

| Check | Missing | Zero | Negative | Positive |
|---|---:|---:|---:|---:|
| Quantity | {quantity['missing']} | {quantity['zero']} | {quantity['negative']} | {quantity['positive']} |
| UnitPrice | {unit_price['missing']} | {unit_price['zero']} | {unit_price['negative']} | {unit_price['positive']} |
| TotalPrice | {total_price['missing']} | {total_price['zero']} | {total_price['negative']} | {total_price['positive']} |

PreparationTime:

- Missing: {prep['missing']}
- Zero: {prep['zero']}
- Negative: {prep['negative']}
- Minimum: {prep['minimum']} minutes
- Median: {prep['median']} minutes
- Maximum: {prep['maximum']} minutes

There are {d['negative_quantity_records']} negative-quantity item rows
across {d['negative_quantity_unique_orders']} orders.

All four missing TotalPrice records have quantity -1.
Their calculated quantity × UnitPrice values are not treated as
verified business totals.

Negative quantities may represent returns, corrections or data
anomalies. Their meaning has not been established.

## 5. Menu price comparison

- Rows with both UnitPrice and current menu Price:
  {item['unit_price_vs_current_menu_price']['rows_with_both_prices']:,}
- Equal prices:
  {item['unit_price_vs_current_menu_price']['equal_prices']:,}
- Different prices:
  {item['unit_price_vs_current_menu_price']['different_prices']:,}

The {item['unit_price_vs_current_menu_price']['different_prices']:,}
differences do not establish which price is correct. Historical menu
versions and effective dates are unavailable in the current audit.

## 6. Promotion audit

| Metric | Result |
|---|---:|
| Candidate orders with coupon codes | {promo['candidate_orders_with_coupon_code']:,} |
| Matching promotion codes | {promo['candidate_coupon_orders_matching_promotion_code']:,} |
| Unmatched coupon codes | {promo['candidate_coupon_orders_not_matching_promotion_code']:,} |
| Promotion rows | {promo['promotion_rows']:,} |
| Unique promotion codes | {promo['promotion_unique_coupon_codes']:,} |

Coupon linkage is complete. However, StartDate and EndDate contain
mixed date formats, including ambiguous slash and dash formats.
Promotion validity at order time has not been established.

## 7. Order-level anomaly impact

| Metric | Result |
|---|---:|
| Orders containing negative quantities | {e['orders_with_negative_quantity']:,} |
| Mixed positive and negative item orders | {e['orders_with_mixed_positive_negative_items']:,} |
| Negative-only item orders | {e['orders_with_only_negative_quantity_rows']:,} |
| Net quantity zero orders | {e['net_quantity_zero_orders']:,} |
| Net quantity below zero orders | {e['net_quantity_negative_orders']:,} |

No orders were removed based on these anomalies.

## 8. Delivery-time comparison

| Metric | Negative quantity present | No negative quantity |
|---|---:|---:|
| Orders | {affected['orders']:,} | {unaffected['orders']:,} |
| Mean | {affected['mean_delivery_minutes']:.3f} | {unaffected['mean_delivery_minutes']:.3f} |
| Median | {affected['median_delivery_minutes']:.1f} | {unaffected['median_delivery_minutes']:.1f} |
| P90 | {affected['p90_delivery_minutes']:.1f} | {unaffected['p90_delivery_minutes']:.1f} |
| P95 | {affected['p95_delivery_minutes']:.1f} | {unaffected['p95_delivery_minutes']:.1f} |
| Maximum | {affected['maximum_delivery_minutes']} | {unaffected['maximum_delivery_minutes']} |

Mean difference (affected minus unaffected):
{findings['delivery_time_group_comparison']['mean_difference_minutes']:.3f} minutes.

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
"""

doc_path = DOCS / "phase21G_consolidated_feature_eligibility.md"
doc_path.write_text(markdown, encoding="utf-8")

# --------------------------------------------------
# 4. Save JSON and CSV
# --------------------------------------------------

json_path = REPORTS / "phase21g_consolidated_feature_eligibility.json"
csv_path = REPORTS / "phase21g_feature_decisions.csv"

json_path.write_text(
    json.dumps(findings, indent=4, default=str),
    encoding="utf-8"
)

decision_rows = [
    {"feature": name, "decision": decision}
    for name, decision in findings["feature_decisions"].items()
]

pd.DataFrame(decision_rows).to_csv(csv_path, index=False)

# --------------------------------------------------
# 5. Print verification
# --------------------------------------------------

print("\nPHASE 21G – CONSOLIDATED AUDIT COMPLETED")
print("=" * 65)

print("\nAudit reports loaded:")
for phase, filename in files.items():
    print(f"  {phase}: {filename}")

print("\nCandidate orders:", findings["candidate_orders"])
print("Approved features:", findings["approved_features"])
print("Held features:", sum(
    value == "HOLD"
    for value in findings["feature_decisions"].values()
))
print("Rejected features:", sum(
    value == "REJECT"
    for value in findings["feature_decisions"].values()
))

print("\nFiles generated:")
print(doc_path)
print(json_path)
print(csv_path)

print("\nDATA GOVERNANCE:")
for rule in findings["data_governance"]:
    print(" -", rule)

print("\nNo source datasets or model files were modified.")
