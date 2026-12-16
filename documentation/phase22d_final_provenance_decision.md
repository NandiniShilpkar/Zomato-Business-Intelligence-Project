# Phase 22D – Final Dataset Provenance Decision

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
