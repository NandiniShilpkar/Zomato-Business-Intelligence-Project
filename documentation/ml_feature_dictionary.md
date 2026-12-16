

\# Zomato Delivery Time Prediction

\## ML Feature Dictionary – Phase 13



\### 1. Project objective



Predict delivery duration when a customer places an order.



Prediction point:

\- Customer has placed the order.

\- Restaurant acceptance has not yet occurred.

\- Delivery partner assignment is not assumed to be available.



Prediction target:

\- Column: DeliveryTimeMinutes

\- Type: Regression

\- Unit: Minutes



\### 2. Candidate training cohort



Provisional cohort:

\- OrderStatus = Delivered or Delivered Late

\- DeliveryTimeMinutes > 0



Current cohort size: 13,426 records.



Important limitation:

This cohort is selected using the final order outcome.

At prediction time, the final outcome is unknown.

Therefore, the first model estimates delivery duration conditional

on the order eventually being delivered.



This model must not be presented as predicting whether an order

will be delivered or cancelled.



\### 3. Feature dictionary



| Feature | Source | Initial decision | Reason |

|---|---|---|---|

| OrderTime | orders | Candidate | Available at order placement |

| OrderHour | Derived from OrderTime | Candidate | Available at order placement |

| OrderMinute | Derived from OrderTime | Candidate | Available at order placement |

| RestaurantCity | restaurants | Conditional | 13,416 candidate orders matched |

| RestaurantCuisine | restaurants | Conditional | Current profile; historical validity unverified |

| RestaurantArea | restaurants | Conditional | Current profile; historical validity unverified |

| RestaurantType | restaurants | Conditional | Current profile; historical validity unverified |

| RestaurantOpeningTime | restaurants | Conditional | Verify historical availability |

| RestaurantClosingTime | restaurants | Conditional | Verify historical availability |

| CustomerAge | customers | Conditional | Historical profile snapshot unavailable |

| CustomerGender | customers | Conditional | Historical profile snapshot unavailable |

| CustomerCity | customers | Conditional | Historical profile snapshot unavailable |

| Membership | customers | Conditional | May change over time |

| PreferredCuisine | customers | Conditional | Historical profile snapshot unavailable |

| TotalOrders | customers | Exclude | May include future activity |

| RestaurantRating | restaurants | Exclude | May include future reviews |

| DeliveryPartnerID | orders | Exclude | Assignment occurs after prediction point |

| DeliveryPartnerRating | delivery\_partners | Exclude | Partner not known at prediction time |

| CompletedDeliveries | delivery\_partners | Exclude | Partner not known at prediction time |

| TrafficLevel | traffic | Exclude for baseline | Average observation age is about 30.5 hours |

| AverageSpeed | traffic | Exclude for baseline | Observation may be stale |

| Weather | weather | Hold | Same-day observation time unavailable |

| CustomerRating | customer\_feedback | Exclude | Post-delivery information |

| DeliveryRating | customer\_feedback | Exclude | Post-delivery information |

| FoodRating | customer\_feedback | Exclude | Post-delivery information |

| Review | customer\_feedback | Exclude | Post-delivery information |

| Sentiment | customer\_feedback | Exclude | Post-delivery information |

| OrderStatus | orders | Exclude | Final outcome leakage |

| DeliveryTimeMinutes | orders | Target only | Prediction label |

| PaymentStatus | payments | Exclude | Payment outcome may occur later |

| TransactionID | payments | Exclude | Transaction detail |

| PaymentDate | payments | Exclude | May be after placement |

| FinalAmount | orders | Hold | Calculation timing not verified |

| FoodCost | orders | Hold | Calculation timing not verified |

| DeliveryFee | orders | Hold | Calculation timing not verified |

| Discount | orders | Hold | Calculation timing not verified |

| CouponCode | orders | Hold | Availability at placement not verified |

| GST | orders | Hold | Calculation timing not verified |



\### 4. Date handling



Order date formats are mixed.

Ambiguous slash dates must not be guessed.



Validated order timestamps:

\- Candidate orders with validated dates: 10,273

\- Candidate orders with validated dates and times: 10,273

\- Candidate orders with valid order time: 13,426



For the first baseline:

\- Use OrderTime directly.

\- Derive OrderHour and OrderMinute.

\- Do not derive weekday, month, or season until date parsing is resolved.



\### 5. Missing data policy



Do not automatically delete records with missing feature values.



Rules:

\- Preserve source NULL values.

\- Add missing indicators where appropriate.

\- Do not replace missing rainfall with zero.

\- Do not invent restaurant/customer matches.

\- Keep unmatched restaurant/customer records identifiable.

\- Fit imputers only on the training split.



\### 6. Initial baseline feature proposal



Strict initial baseline:

\- OrderHour

\- OrderMinute



Conditional features, pending historical validity checks:

\- RestaurantCity

\- RestaurantCuisine

\- RestaurantArea

\- RestaurantType

\- RestaurantOpeningTime

\- RestaurantClosingTime

\- CustomerAge

\- CustomerGender

\- CustomerCity

\- Membership

\- PreferredCuisine



Target:

\- DeliveryTimeMinutes



Exclude:

\- OrderStatus

\- DeliveryPartnerID

\- Feedback and ratings

\- Traffic and weather

\- Payment outcomes

\- FinalAmount and other unverified financial fields

\- Customer TotalOrders



\### 7. Validation strategy



Before model training:

1\. Confirm one row per OrderID.

2\. Confirm target is positive and non-null.

3\. Confirm all features are available at prediction time.

4\. Split train/test by time where valid dates are available.

5\. Fit preprocessing only on training data.

6\. Compare MAE, RMSE and R².

7\. Inspect errors and extreme delivery durations.

8\. Document the completed-order cohort limitation.



\### 8. Data governance



\- Raw data must never be overwritten.

\- Processed data must remain unchanged.

\- Analytics source tables must remain unchanged.

\- ML dataset must be stored separately.

\- All transformations must be reproducible.

\- Every excluded or transformed field must be documented.



Status: Design draft – pending temporal and business validation.



