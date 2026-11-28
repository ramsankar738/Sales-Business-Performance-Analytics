# Portfolio Kit

Ready-to-use text for GitHub, your resume and LinkedIn. **The data is synthetic; say so.** Only claim the Power BI dashboard on your resume after you have built it in Power BI Desktop from `powerbi/`.

## GitHub upload instructions
1. Create an empty repository on github.com (name: `Sales-Business-Performance-Analytics`, public, **do not** add a README or .gitignore because they already exist).
2. In a terminal, from the project folder:
```bash
git init
git add .
git commit -m "Initial commit: sales and business performance analytics project"
git branch -M main
git remote add origin https://github.com/<your-username>/Sales-Business-Performance-Analytics.git
git push -u origin main
```
3. On the repo page add the description and topics below, pin the repo on your profile, and add Power BI screenshots (`images/dashboard_screenshots/`) once built.
4. Check that images render in the README and that the notebook displays its outputs on GitHub.

## Repository description (under 350 characters)
End-to-end retail analytics on a synthetic dataset: Python/Pandas cleaning and EDA, 29 MySQL business queries (CTEs, window functions, RFM), and a 3-page Power BI design with 27 DAX measures. Finds discount-driven profit leakage and quantifies a profit scenario.

**Topics:** `data-analysis` `python` `pandas` `sql` `mysql` `power-bi` `dax` `eda` `data-cleaning` `business-analytics` `portfolio-project`

## Resume bullets (3)
- Cleaned and validated a synthetic 4-table retail dataset (46,667 order lines) in Python/Pandas: de-duplication, key and date validation, outlier policy and 25 documented cleaning decisions, producing an analysis-ready model with automated integrity checks.
- Wrote 29 MySQL-compatible queries (CTEs, window functions, RFM segmentation) and reconciled 39 KPIs against Pandas with zero differences; identified that discounts above 20% generated a INR 5.25M loss and modelled a INR 7.3M-INR 9.3M profit improvement from a discount cap.
- Designed a 3-page Power BI dashboard (8 KPIs, slicers, 27 DAX measures, star schema) and wrote insight and recommendation reports covering products, regions, segments, seasonality and risks. *(Use this bullet after you build the dashboard.)*

## LinkedIn project description
**Sales & Business Performance Analytics** (Python, SQL, Power BI)

I built an end-to-end analytics project on a synthetic retail dataset to practise turning messy data into business decisions. I cleaned four raw tables with Pandas (documenting every decision), explored trends in a notebook, wrote 29 MySQL queries with window functions and RFM segmentation, and designed a Power BI dashboard with DAX.

The most interesting result: revenue grew 20% in 2024, yet margin slipped, because discounts above 20% were loss-making (-13.0% margin) with only a small volume lift. A discount-cap scenario suggested INR 7.3M-INR 9.3M of extra profit. Data is synthetic, so the value is in the method.

Code, SQL and documentation on GitHub: <link>. #DataAnalytics #Python #SQL #PowerBI #Portfolio

## Interview preparation
See [`Interview_Questions.md`](Interview_Questions.md).
