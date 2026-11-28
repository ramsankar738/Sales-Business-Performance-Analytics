# Validation Summary

Checks that the **SQL**, **Python** and **Power BI (DAX)** layers agree. The data is synthetic.

## 1. SQL vs Python (executed)

- SQL: `sql/schema.sql` + `sql/business_analysis.sql` executed on **MariaDB 10.11** (MySQL-compatible; supports the CTEs and window functions used). All 29 queries ran without errors.
- Python: pandas results from `python/generate_reports.py` on the same cleaned files.
- Result: **39 of 39 checks match** (tolerance 0.01 on currency values, exact on counts).
- The SQL was developed against MariaDB, not Oracle MySQL 8.0. It uses only syntax common to both, but run `sql/business_analysis.sql` on your own MySQL 8 once to confirm.

| Check | SQL (MariaDB 10.11) | Python (pandas) | Result |
|---|---|---|---|
| Q02 total revenue | 417,397,871.14 | 417,397,871.14 | PASS |
| Q02 total profit | 74,482,783.85 | 74,482,783.85 | PASS |
| Q02 total orders | 19,520.00 | 19,520.00 | PASS |
| Q02 avg order value | 21,383.09 | 21,383.09 | PASS |
| Q02 profit margin % | 17.84 | 17.84 | PASS |
| Q02 quantity sold | 193,739.00 | 193,739.00 | PASS |
| Q02 active customers | 1,639.00 | 1,639.00 | PASS |
| Q03 revenue 2022 | 112,402,114.05 | 112,402,114.05 | PASS |
| Q03 revenue 2023 | 138,386,597.65 | 138,386,597.65 | PASS |
| Q03 revenue 2024 | 166,609,159.44 | 166,609,159.44 | PASS |
| Q03 revenue YoY 2024 % | 20.39 | 20.39 | PASS |
| Q09 revenue Technology | 263,892,447.92 | 263,892,447.92 | PASS |
| Q09 margin % Technology | 16.79 | 16.79 | PASS |
| Q09 revenue Furniture | 106,833,989.22 | 106,833,989.22 | PASS |
| Q09 margin % Furniture | 10.45 | 10.45 | PASS |
| Q09 revenue Office Supplies | 46,671,434.00 | 46,671,434.00 | PASS |
| Q09 margin % Office Supplies | 40.74 | 40.74 | PASS |
| Q12 revenue West | 125,784,897.28 | 125,784,897.28 | PASS |
| Q12 revenue South | 114,586,501.62 | 114,586,501.62 | PASS |
| Q12 revenue North | 102,659,141.01 | 102,659,141.01 | PASS |
| Q12 revenue East | 49,327,176.95 | 49,327,176.95 | PASS |
| Q12 revenue Central | 25,040,154.28 | 25,040,154.28 | PASS |
| Q14 AOV Corporate | 32,747.56 | 32,747.56 | PASS |
| Q14 AOV Consumer | 15,942.23 | 15,942.23 | PASS |
| Q14 AOV Home Office | 16,464.13 | 16,464.13 | PASS |
| Q16 margin % band No discount | 25.41 | 25.41 | PASS |
| Q16 margin % band 1-10% | 20.69 | 20.69 | PASS |
| Q16 margin % band 11-20% | 13.47 | 13.47 | PASS |
| Q16 margin % band 21-30% | -0.69 | -0.69 | PASS |
| Q16 margin % band 31-40% | -19.67 | -19.67 | PASS |
| Q16 margin % band >40% | -48.67 | -48.67 | PASS |
| Q21 repeat customers | 1,397.00 | 1,397.00 | PASS |
| Q21 repeat customer % | 85.23 | 85.23 | PASS |
| Q18 returned orders | 1,361.00 | 1,361.00 | PASS |
| Q18 cancelled orders | 859.00 | 859.00 | PASS |
| Q19 return rate % Technology | 8.32 | 8.32 | PASS |
| Q19 return rate % Furniture | 6.21 | 6.21 | PASS |
| Q19 return rate % Office Supplies | 6.19 | 6.19 | PASS |
| Q28 products for 80% revenue | 47.00 | 47.00 | PASS |

## 2. Python vs Power BI (not executed here)

Power BI Desktop is not available in the build environment, so the DAX could not be run. The measures mirror the SQL/Python definitions
(`Completed` orders only; revenue = quantity x unit_price x (1 - discount); profit = revenue - cost). `powerbi/DAX_Measures.md` section 7 lists the expected value of each KPI;
once your model is built, those cards must match to rounding. Any mismatch points to a relationship, data type or measure set-up issue (see troubleshooting in `Dashboard_Guide.md`).

## 3. Integrity checks built into the pipeline

- `data_cleaning.validate()` asserts unique primary keys, valid foreign keys, positive quantities, discount in 0-80%, valid order statuses and no missing derived measures.
- SQL Q01 re-checks orphan keys and the revenue formula inside the database (all zeros).
