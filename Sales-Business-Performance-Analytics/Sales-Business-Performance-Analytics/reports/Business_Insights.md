# Business Insights

> **Data notice:** the dataset is **synthetic**. These insights describe this generated data and are not claims about any real company. Every figure is computed by `python/generate_reports.py` from the cleaned data (valid sales = `Completed` orders; amounts in INR).

## 1. Headline performance

- Revenue **INR 417.4M**, profit **INR 74.5M** (margin **17.8%**) from **19,520** completed orders and **193,739** units; average order value **INR 21,383**.
- Revenue grew **23.1%** in 2023 and **20.4%** in 2024, but profit grew slightly slower (**20.5%** and **18.9%**), so margin slipped from 18.2% (2022) to 17.6% (2024).

| year | revenue | profit | margin_pct | revenue_yoy_% | profit_yoy_% | aov |
|---:|---:|---:|---:|---:|---:|---:|
| 2022 | 112,402,114 | 20,476,343 | 18.2% | - | - | 21,128 |
| 2023 | 138,386,598 | 24,671,766 | 17.8% | 23.1% | 20.5% | 21,192 |
| 2024 | 166,609,159 | 29,334,674 | 17.6% | 20.4% | 18.9% | 21,722 |

_Evidence: notebook sections 3-4; SQL Q02, Q03._

## 2. Top-performing categories

- **Technology** is the largest category: **63.2%** of revenue and **59.5%** of profit, at a 16.8% margin.
- **Office Supplies** has the best margin (**40.7%**) but only 11.2% of revenue, so it contributes 25.5% of profit.

| category | revenue | profit | margin_pct | revenue_share_% | profit_share_% |
|---|---:|---:|---:|---:|---:|
| Technology | 263,892,448 | 44,302,269 | 16.8% | 63.2% | 59.5% |
| Furniture | 106,833,989 | 11,166,859 | 10.5% | 25.6% | 15.0% |
| Office Supplies | 46,671,434 | 19,013,656 | 40.7% | 11.2% | 25.5% |

_Evidence: notebook section 5; SQL Q09, Q10, Q11._

## 3. Highest revenue-generating products

| product_name | sub_category | revenue | profit | margin_pct |
|---|---|---:|---:|---:|
| Summit Phone 714 | Phones | 24,481,740 | 3,284,309 | 13.4% |
| Atlas Laptop 697 | Laptops | 18,819,456 | 1,933,029 | 10.3% |
| Atlas Laptop 106 | Laptops | 16,299,543 | 1,407,412 | 8.6% |
| Lumen Phone 139 | Phones | 15,351,106 | 2,121,860 | 13.8% |
| Atlas Phone 274 | Phones | 15,046,519 | 2,621,233 | 17.4% |
| Lumen Phone 902 | Phones | 14,620,669 | 1,445,850 | 9.9% |
| Summit Phone 418 | Phones | 11,872,753 | 1,908,109 | 16.1% |
| Aura Laptop 823 | Laptops | 10,689,352 | 1,386,934 | 13.0% |
| Core Laptop 359 | Laptops | 10,626,352 | 1,083,283 | 10.2% |
| Pulse Laptop 225 | Laptops | 10,042,203 | 797,414 | 7.9% |

The top 10 products are all in sub-categories Laptops, Phones. **47 of 102** products generate 80% of revenue.

_Evidence: notebook section 6; SQL Q06, Q28._

## 4. Most profitable products

| product_name | sub_category | revenue | profit | margin_pct |
|---|---|---:|---:|---:|
| Summit Phone 714 | Phones | 24,481,740 | 3,284,309 | 13.4% |
| Atlas Phone 274 | Phones | 15,046,519 | 2,621,233 | 17.4% |
| Summit Accessory Kit 515 | Accessories | 5,009,932 | 2,261,119 | 45.1% |
| Lumen Phone 139 | Phones | 15,351,106 | 2,121,860 | 13.8% |
| Core Accessory Kit 550 | Accessories | 4,807,931 | 1,994,271 | 41.5% |
| Atlas Laptop 697 | Laptops | 18,819,456 | 1,933,029 | 10.3% |
| Summit Phone 418 | Phones | 11,872,753 | 1,908,109 | 16.1% |
| Vertex Furnishing Set 973 | Furnishings | 4,769,011 | 1,753,793 | 36.8% |
| Prime Furnishing Set 378 | Furnishings | 3,675,076 | 1,639,254 | 44.6% |
| Apex Accessory Kit 180 | Accessories | 3,760,155 | 1,562,549 | 41.6% |

_Evidence: SQL Q07, Q27._

## 5. Underperforming categories and products

- Sub-categories with negative total profit: **Bookcases** (-5.6% margin, INR -0.60M), **Tables** (-3.0% margin, INR -1.04M). Both are in the Furniture category, which is why its margin (10.5%) trails Office Supplies and Technology.
- Next-lowest margins: Chairs (9.8%), Laptops (10.6%), Phones (13.8%).
- **14 of 102** products lose money overall: combined loss INR 1.67M on INR 42.7M of revenue.

| category | sub_category | revenue | profit | margin_pct | avg_discount |
|---|---|---:|---:|---:|---:|
| Furniture | Bookcases | 10,643,008 | -596,998 | -5.6% | 20.4% |
| Furniture | Tables | 34,782,656 | -1,044,967 | -3.0% | 21.8% |
| Furniture | Chairs | 38,515,457 | 3,783,199 | 9.8% | 21.1% |
| Technology | Laptops | 92,189,565 | 9,786,051 | 10.6% | 5.2% |
| Technology | Phones | 111,909,492 | 15,397,348 | 13.8% | 5.0% |
| Technology | Monitors | 22,857,143 | 3,990,639 | 17.5% | 8.3% |
| Office Supplies | Storage | 15,939,674 | 4,924,837 | 30.9% | 8.5% |
| Furniture | Furnishings | 22,892,867 | 9,025,625 | 39.4% | 8.4% |
| Technology | Accessories | 36,936,248 | 15,128,231 | 41.0% | 8.1% |
| Office Supplies | Binders | 10,628,219 | 4,478,513 | 42.1% | 8.2% |
| Office Supplies | Art | 4,828,931 | 2,156,393 | 44.7% | 5.0% |
| Office Supplies | Paper | 11,733,044 | 5,532,463 | 47.2% | 5.2% |
| Office Supplies | Labels | 3,541,566 | 1,921,450 | 54.3% | 5.2% |

**10 least profitable products**

| product_name | sub_category | revenue | profit | margin_pct | avg_discount |
|---|---|---:|---:|---:|---:|
| Apex Table 352 | Tables | 6,889,649 | -380,958 | -5.5% | 24.9% |
| Summit Table 753 | Tables | 8,190,748 | -324,058 | -4.0% | 20.0% |
| Prime Bookcase 845 | Bookcases | 837,370 | -143,574 | -17.1% | 20.2% |
| Prime Bookcase 491 | Bookcases | 3,220,565 | -141,225 | -4.4% | 20.3% |
| Pulse Bookcase 361 | Bookcases | 1,318,525 | -135,795 | -10.3% | 21.2% |
| Vertex Table 842 | Tables | 3,901,377 | -131,981 | -3.4% | 22.0% |
| Sigma Bookcase 385 | Bookcases | 999,835 | -121,512 | -12.2% | 21.4% |
| Sigma Table 398 | Tables | 1,757,857 | -120,231 | -6.8% | 22.5% |
| Vista Table 494 | Tables | 3,085,800 | -53,400 | -1.7% | 22.4% |
| Core Bookcase 330 | Bookcases | 1,722,553 | -50,339 | -2.9% | 19.9% |

_Evidence: notebook sections 5-6; SQL Q08, Q10, Q17._

## 6. Regional opportunities

- **West** leads on both revenue (30.1% share) and margin (18.4%).
- **Central** has the lowest margin (**15.1%**, 3.3 points below West); the highest average discount is in **Central** (11.5% vs 7.8% lowest).
- Fastest 2024 revenue growth: **North** (31.7%); slowest: **West** (12.8%).
- Revenue per active customer ranges from INR 205,247 (Central) to INR 272,177 (South).

| region | revenue | profit | margin_pct | revenue_share_% | customers | rev_per_customer | avg_discount | growth_2024_% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| West | 125,784,897 | 23,174,287 | 18.4% | 30.1% | 486 | 258,817 | 7.8% | 12.8% |
| South | 114,586,502 | 20,710,702 | 18.1% | 27.5% | 421 | 272,177 | 8.0% | 17.9% |
| North | 102,659,141 | 18,300,779 | 17.8% | 24.6% | 419 | 245,010 | 7.9% | 31.7% |
| East | 49,327,177 | 8,513,135 | 17.3% | 11.8% | 191 | 258,257 | 9.2% | 19.3% |
| Central | 25,040,154 | 3,783,882 | 15.1% | 6.0% | 122 | 205,247 | 11.5% | 30.4% |

_Evidence: notebook section 7; SQL Q12, Q13._

## 7. Customer segment trends

- **Corporate** is the largest segment (48.8% of revenue) and also the highest average order value (INR 32,748).
- Segment margins are close (17.7% to 18.4%), so segment choice matters more for volume than for profitability.
- Revenue share 2022 -> 2024: Consumer 37.2% -> 39.2%; Corporate 52.3% -> 48.4%; Home Office 10.5% -> 12.4%.

| segment | revenue | revenue_share_% | margin_pct | customers | orders_per_customer | aov |
|---|---:|---:|---:|---:|---:|---:|
| Corporate | 203,853,565 | 48.8% | 17.7% | 495 | 12.6 | 32,748 |
| Consumer | 163,312,245 | 39.1% | 17.9% | 868 | 11.8 | 15,942 |
| Home Office | 50,232,061 | 12.0% | 18.4% | 276 | 11.1 | 16,464 |

- Customer concentration: the top 20% of customers produce **64%** of revenue; 361 of 2,000 registered customers have no completed order.
- 85.2% of buying customers placed 2+ orders (98.8% of revenue). **Caveat:** this is unusually high because the generator creates ~19,520 orders for only 2,000 customers; do not treat it as a benchmark.

_Evidence: notebook sections 8 and 13; SQL Q14, Q21-Q24._

## 8. Impact of discounts

- Margin falls steadily as discounts deepen: **25.4%** with no discount, 13.5% at 11-20%, **-0.7%** at 21-30% and **-48.7%** above 40%.
- Lines discounted above 20% are 7.9% of order lines but make a combined **loss of INR 5.25M** on INR 40.3M revenue (margin -13.0%); lines at or below 20% earn 21.1%.
- **Volume lift is small compared with the price cut:** within the same sub-category, units per line rise only **27%** on average (range 20% to 38% across 8 sub-categories with enough data) between undiscounted lines and lines discounted 30% or more, while the price falls by at least 30%. (The *overall* units-per-line column below drops at high discounts because those bands are mostly Furniture, which sells fewer units per line: a mix effect, not a discount effect.)
- **Break-even rule:** a sub-category's break-even discount equals its margin at list price. 1,587 lines were discounted beyond their sub-category's break-even; 4.3% of them still made a profit (products within a sub-category differ in margin), and together they made INR -6.64M.

| discount_band | lines | share_of_lines_% | revenue | profit | margin_pct | avg_units_per_line |
|---|---:|---:|---:|---:|---:|---:|
| No discount | 14,567 | 35.0% | 148,641,477 | 37,774,657 | 25.4% | 4.69 |
| 1-10% | 15,789 | 37.9% | 154,925,672 | 32,048,171 | 20.7% | 4.72 |
| 11-20% | 7,985 | 19.2% | 73,573,150 | 9,909,629 | 13.5% | 4.81 |
| 21-30% | 2,160 | 5.2% | 23,705,947 | -164,498 | -0.7% | 4.14 |
| 31-40% | 734 | 1.8% | 10,244,148 | -2,015,071 | -19.7% | 3.20 |
| >40% | 387 | 0.9% | 6,307,477 | -3,070,104 | -48.7% | 2.76 |

Break-even discount by sub-category (margin at list price) and lines discounted beyond it:

| sub_category | list_margin_pct | lines_beyond_break_even_pct | profit_on_those_lines |
|---|---:|---:|---:|
| Laptops | 15.5% | 5.6% | -184,340 |
| Bookcases | 17.8% | 58.0% | -1,189,720 |
| Phones | 18.4% | 3.6% | -128,107 |
| Tables | 21.1% | 44.3% | -3,412,207 |
| Monitors | 24.6% | 4.3% | -83,209 |
| Chairs | 30.0% | 22.2% | -1,644,090 |
| Storage | 37.3% | 0.0% | 0 |
| Furnishings | 44.9% | 0.0% | 0 |
| Accessories | 46.1% | 0.0% | 0 |
| Binders | 47.1% | 0.0% | 0 |
| Art | 47.6% | 0.0% | 0 |
| Paper | 50.0% | 0.0% | 0 |
| Labels | 56.7% | 0.0% | 0 |

Where the >20% discounts hurt most (profit on lines discounted above 20%):

| category | sub_category | lines | revenue | profit |
|---|---|---:|---:|---:|
| Furniture | Tables | 560 | 13,972,135 | -3,411,487 |
| Furniture | Chairs | 829 | 14,488,724 | -1,527,278 |
| Furniture | Bookcases | 323 | 4,126,999 | -1,141,702 |
| Technology | Laptops | 12 | 1,084,368 | -107,215 |
| Technology | Monitors | 49 | 907,072 | -80,813 |
| Technology | Phones | 14 | 820,415 | -57,805 |

_Evidence: notebook section 10; SQL Q16, Q17._

## 9. Seasonal trends

- Strongest months: **Nov** (index 1.41) and Dec (1.41); weakest: **Jan** (0.77). Index 1.00 = average month.
- Share of annual revenue earned in Oct-Dec: 2022: 34.1%, 2023: 35.4%, 2024: 33.2%.
- January revenue falls by 38% (Dec 2022 -> Jan 2023) and 29% (Dec 2023 -> Jan 2024) after the festive peak.
- Festive-season discounting: average discount is 9.4% in Oct-Dec vs 7.7% in other months, and margin is 17.1% vs 18.2%, so the busiest quarter earns a lower margin than the rest of the year.
- Peak month overall: Dec 2024 (INR 19.1M); lowest: Jul 2022 (INR 6.5M).

| month | seasonality_index |
|---|---:|
| Jan | 0.77 |
| Feb | 0.77 |
| Mar | 0.91 |
| Apr | 0.85 |
| May | 0.90 |
| Jun | 0.84 |
| Jul | 0.78 |
| Aug | 0.98 |
| Sep | 1.11 |
| Oct | 1.28 |
| Nov | 1.41 |
| Dec | 1.41 |

_Evidence: notebook section 4; SQL Q04, Q05, Q26._

## 10. Returns, cancellations and payments

- Return rate **6.5%** of completed+returned orders (1,361 orders, INR 37.2M refunded revenue); cancellation rate **4.0%** (859 orders, INR 21.5M).
- Return rate by category: Technology 8.3%, Furniture 6.2%, Office Supplies 6.2%.
- Payment mix (share of completed orders): Credit Card 34.8%, Debit Card 21.9%, UPI 21.8%, Net Banking 11.5%, Cash on Delivery 8.0%, Unknown 2.0%.

_Evidence: notebook sections 11-12; SQL Q18-Q20._

## 11. Business risks (supported by the data)

- **Margin erosion:** profit margin fell from 18.2% to 17.6% while revenue grew 48% over two years.
- **Discount leakage:** lines discounted above 20% lose INR 5.25M in total, equal to 7.0% of reported profit.
- **Loss-making products:** 14 products (and the Bookcases, Tables lines) destroy profit.
- **Category concentration:** Technology provides 63.2% of revenue at a 16.8% margin; Phones and Laptops alone have margins of 13.8% and 10.6%.
- **Seasonal dependence:** Oct-Dec delivers 33.2% of 2024 revenue, then January drops sharply.
- **Customer concentration:** the top 20% of customers drive 64% of revenue.
- **Order leakage:** returns and cancellations together remove INR 58.7M of order value from reported revenue.

---
_Generated by `python/generate_reports.py`. Re-run after changing the data to refresh every number._
