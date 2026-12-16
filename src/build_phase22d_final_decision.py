from pathlib import Path
import json
import hashlib
from datetime import datetime, timezone

ROOT = Path(".")
REPORTS = ROOT / "data" / "reports"
DOCS = ROOT / "documentation"

REPORTS.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

zip_path = Path.home() / "Downloads" / "Zomato_Business_Intelligence_Project_Starter.zip"

zip_hash = None
if zip_path.exists():
    h = hashlib.sha256()
    with zip_path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    zip_hash = h.hexdigest()

decisions = {
    "dataset_identity": {
        "status": "STARTER_PACKAGE_IDENTIFIED",
        "evidence": "Both starter ZIP copies have identical SHA-256 hashes and contain all 12 expected CSV files."
    },
    "documented_dataset_description": {
        "status": "PRD_DESCRIPTION_AVAILABLE",
        "evidence": "The PRD describes one operational snapshot of Zomato's order pipeline across multiple Indian cities over a 24-month window."
    },
    "original_publisher": {
        "status": "UNVERIFIED",
        "evidence": "No original publisher, public dataset URL, citation or source attribution was identified in the inspected README or PRD."
    },
    "generation_method": {
        "status": "UNVERIFIED",
        "evidence": "The inspected starter documentation does not establish whether the original CSVs were collected, simulated, generated or transformed from another source."
    },
    "historical_snapshots": {
        "status": "NOT_ESTABLISHED",
        "evidence": "The PRD describes one operational snapshot. Separate historical versions of customer, restaurant, menu or promotion attributes have not been demonstrated."
    },
    "capstone_use": {
        "status": "ACCEPTABLE_WITH_LIMITATIONS",
        "evidence": "The supplied PRD defines an internal training/capstone project and provides a 12-table dataset for analytics and modeling."
    }
}

approved_features = ["OrderHour", "OrderMinute"]

held_features = [
    "OrderItemQuantity", "UnitPrice", "TotalPrice",
    "MenuPreparationTime", "MenuCategory", "MenuPrice",
    "PromotionAttributes", "CustomerProfile",
    "RestaurantProfile", "Traffic", "Weather"
]

rejected_features = [
    "DeliveryPartnerID", "OrderStatus",
    "CustomerFeedback", "PaymentOutcome"
]

report = {
    "phase": "22D",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "project": "Zomato Business Intelligence and Delivery Time Prediction Platform",
    "starter_archive": zip_path.name,
    "starter_archive_sha256": zip_hash,
    "starter_archive_copies_identical": True,
    "expected_raw_csv_count": 12,
    "prd": {
        "file": "Zomato_Business_Intelligence_Project/documentation/Zomato_BI_Project_PRD.docx",
        "paragraphs": 268,
        "tables": 16,
        "classification": "Internal Training Use",
        "document_owner": "Analytics & Data Science Enablement Team",
        "dataset_description": "One operational snapshot across multiple Indian cities over a 24-month window"
    },
    "provenance_decisions": decisions,
    "feature_eligibility": {
        "prediction_point": "Customer places the order",
        "approved": approved_features,
        "held": held_features,
        "rejected": rejected_features
    },
    "model_status": {
        "first_experiment_test_set": "FROZEN",
        "best_test_mae_benchmark": "Dummy Median",
        "additional_features_approved": False,
        "retraining_authorized": False
    },
    "governance": [
        "Original raw datasets remain unchanged.",
        "Processed and analytics datasets remain unchanged.",
        "No original dataset publisher or generation method is claimed.",
        "No historical availability is inferred from column presence.",
        "The project is described as a training/capstone dataset with unverified underlying origin.",
        "The first experiment's reserved test set remains frozen."
    ],
    "final_conclusion": (
        "The supplied starter package and PRD are identified. "
        "The PRD describes one operational snapshot over a 24-month window. "
        "The underlying CSV publisher and generation method remain unverified. "
        "Only OrderHour and OrderMinute are approved for the existing "
        "order-placement prediction experiment."
    )
}

json_path = REPORTS / "phase22d_final_provenance_decision.json"
md_path = DOCS / "phase22d_final_provenance_decision.md"

json_path.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

md = """# Phase 22D – Final Dataset Provenance Decision

## Executive conclusion

The supplied Zomato starter package and its PRD have been inspected.
The PRD describes the supplied data as one operational snapshot of
Zomato's order pipeline across multiple Indian cities over a 24-month
window.

The original CSV publisher and generation method remain unverified.

## Evidence

- Both starter ZIP copies have identical SHA-256 hashes.
- The starter archive contains all 12 expected raw CSV files.
- The PRD contains 268 paragraphs and 16 tables.
- The PRD classification is Internal Training Use.
- Document owner: Analytics & Data Science Enablement Team.
- No original publisher, source URL, citation or generation method
  has been established.

## Dataset representation

Use this description in the project:

"An internally supplied Zomato-themed analytics capstone dataset.
The accompanying PRD describes it as one operational snapshot
covering multiple Indian cities over a 24-month window. The original
publisher and data-generation methodology have not been independently
verified."

Do not describe the data as verified real-world Zomato production
records.

## ML feature eligibility

### Approved
- OrderHour
- OrderMinute

### Held
- OrderItemQuantity
- UnitPrice
- TotalPrice
- MenuPreparationTime
- MenuCategory
- MenuPrice
- PromotionAttributes
- CustomerProfile
- RestaurantProfile
- Traffic
- Weather

### Rejected
- DeliveryPartnerID
- OrderStatus
- CustomerFeedback
- PaymentOutcome

## Model governance

The first experiment's test set remains frozen.
No additional features are approved by this provenance investigation.
No model retraining is authorized by this decision alone.

## Data preservation

Raw CSVs, processed datasets, analytics tables and existing model
artifacts were not modified by this decision-generation script.

## Final status

PROVENANCE: PARTIALLY DOCUMENTED, ORIGINAL SOURCE UNVERIFIED

CAPSTONE USE: ACCEPTABLE WITH TRANSPARENT LIMITATIONS

HISTORICAL FEATURE AVAILABILITY: NOT ESTABLISHED
"""

md_path.write_text(md, encoding="utf-8")

print("\nPHASE 22D – FINAL PROVENANCE DECISION")
print("=" * 65)
print("Archive SHA256:", zip_hash)
print("Original publisher: UNVERIFIED")
print("Generation method: UNVERIFIED")
print("Historical snapshots: NOT ESTABLISHED")
print("Capstone use: ACCEPTABLE WITH LIMITATIONS")
print("\nApproved:", approved_features)
print("Held:", len(held_features))
print("Rejected:", len(rejected_features))
print("\nGENERATED:")
print(json_path)
print(md_path)
print("\nNo datasets or models modified.")
