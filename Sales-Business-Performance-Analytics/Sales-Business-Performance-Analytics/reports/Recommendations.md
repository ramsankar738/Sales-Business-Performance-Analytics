# Business Recommendations

> **Data notice:** based on a **synthetic** dataset. Recommendations show how the analysis would translate into decisions; the 'what-if' figures are scenario estimates, not forecasts. Each recommendation points to the evidence in `reports/Business_Insights.md`.

## 1. Pricing and discount strategy (highest impact)

**Evidence:** margin is 25.4% with no discount but -13.0% on lines discounted above 20% (INR 5.25M combined loss). Volume responds only weakly: units per line rise about 27% on average between undiscounted and 30%+ discounted lines within a sub-category, far less than the 30%+ price cut.

**Actions**
1. Introduce a **20% discount ceiling** that needs manager approval to exceed, with the strictest guard-rails on Bookcases, Tables and Chairs, where discounts above 20% cost the most profit (Business_Insights section 8).
   Better still, set caps **per sub-category** at a safe margin below its break-even discount (margin at list price, see Business_Insights section 8).
2. Replace blanket discounts with targeted offers (bundles, volume tiers, loyalty rewards) so discounts reward larger baskets.
3. Review the festive-season promotion calendar: average discount is 9.4% in Oct-Dec vs 7.7% in other months (margin 17.1% vs 18.2%), i.e. discounts are deepest when demand is already highest.

**Scenario (assumption-based):** capping discounts at 20% while keeping the same units would move total profit from INR 74.5M to INR 83.8M (INR 9.3M change). Even if 50% of units on the affected lines were lost, profit would be INR 81.8M (INR 7.3M vs. today), because those lines currently lose money.

| units_retained_on_>20%_discount_lines | total_profit | profit_change | total_margin_pct |
|---|---:|---:|---:|
| 100% | 83,780,374 | +9,297,590 | 19.6% |
| 75% | 82,768,395 | +8,285,611 | 20.0% |
| 50% | 81,756,416 | +7,273,632 | 20.3% |

## 2. Product strategy

**Evidence:** 14 of 102 products lose money (INR 1.67M combined); Bookcases, Tables have negative total profit. The five worst products: Apex Table 352 (INR -0.38M), Summit Table 753 (INR -0.32M), Prime Bookcase 845 (INR -0.14M), Prime Bookcase 491 (INR -0.14M), Pulse Bookcase 361 (INR -0.14M).

**Actions**
1. **Reprice or renegotiate cost** for loss-making furniture lines before any further promotion; delist products that stay negative at a 20% discount cap.
2. **Protect and grow the high-margin lines:** Labels (54.3%), Paper (47.2%), Art (44.7%).
3. **Raise accessory attach rate:** only 24.3% of the 2,445 orders containing Phones or Laptops also include Accessories, which earn a 41.0% margin. Bundle them at checkout.
4. **Rationalise the long tail:** 47 of 102 products produce 80% of revenue; review the rest for margin and shelf/stock cost.

## 3. Marketing strategy

**Evidence:** Nov has a seasonality index of 1.41 and Jan only 0.77; Oct-Dec produced 33.2% of 2024 revenue, and January revenue drops 29% from December.

**Actions**
1. Start festive campaigns early (September) and focus them on high-margin products rather than deep price cuts.
2. Run a **January / low-season engagement plan** (loyalty points, bundle offers, B2B contract renewals) to soften the post-peak drop.
3. Prioritise **Corporate** buyers for acquisition (largest revenue share at 48.8%); use Corporate AOV (INR 32,748) as the target for upsell messaging.

## 4. Customer retention

**Evidence:** the top 20% of customers deliver 64% of revenue. 535 buying customers have not purchased in the 90 days before the last order date (2024-12-31); 158 of them had an above-median order history worth INR 47.5M historically. 361 registered customers have never completed an order.

**Actions**
1. Create a **VIP programme** for the top revenue quartile (priority delivery, early access) to protect concentrated revenue.
2. Launch a **win-back campaign** for the above-median customers who have gone quiet for 90+ days (SQL Q24 provides the RFM segmentation).
3. Add an **onboarding journey** to convert registered-but-never-purchased customers.
4. Reduce order leakage: returns (6.5%) and cancellations (4.0%) removed INR 58.7M of order value; investigate Technology first (highest return rate at 8.3%).

## 5. Regional growth

**Evidence:** West is the largest region (30.1% of revenue); Central has the lowest margin (15.1% vs. 18.4% in West) and the highest average discount (11.5%).

**Actions**
1. **Central:** align discount approval rules with other regions before investing in growth; closing half the margin gap to West is worth about INR 0.41M of profit at current revenue.
2. **West and South:** invest in capacity and retention first, since they carry 57.6% of revenue at healthy margins.
3. Pilot targeted acquisition in **North**, the fastest-growing region in 2024 (31.7%).

## 6. Profit optimisation (summary roadmap)

| Priority | Initiative | Evidence | Expected effect |
|---|---|---|---|
| 1 | Discount ceiling at 20% | >20% discount lines lose INR 5.25M | Largest, fastest profit lift (scenario above) |
| 2 | Fix loss-making furniture lines | Bookcases, Tables negative; 14 products below zero | Stops structural losses |
| 3 | Accessory attach and bundling | 24.3% attach vs. 41.0% margin | Higher-margin basket mix |
| 4 | Regional discount alignment (Central) | 15.1% margin vs. 18.4% best | Margin gap closure |
| 5 | Retention and win-back | Concentrated revenue; inactive high-value customers | Protects revenue base |
| 6 | Seasonal planning | Q4 concentration; January drop | Smoother cash flow, less panic discounting |

---
_Generated by `python/generate_reports.py`. Scenario figures hold unit prices and costs constant and are illustrative._
