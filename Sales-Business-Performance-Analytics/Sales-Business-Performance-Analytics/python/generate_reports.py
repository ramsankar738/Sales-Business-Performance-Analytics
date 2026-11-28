"""
generate_reports.py
===================
Computes every business metric from the CLEANED data and writes:
    reports/Business_Insights.md
    reports/Recommendations.md
    reports/metrics_summary.json     (reference values for SQL / Power BI validation)

Nothing is typed in by hand: every number in the two reports comes from this script.
The data is SYNTHETIC, so all statements describe the generated dataset only.

Run from the project root (after data_cleaning.py):
    python python/generate_reports.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

import data_cleaning as dc

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ------------------------------------------------------------------ helpers
def m(x, d=1):          # INR millions
    return f"INR {x / 1e6:,.{d}f}M"


def pc(x, d=1):
    return f"{x:.{d}f}%"


def table(df, fmt=None):
    """DataFrame -> GitHub markdown table. fmt: {column: callable}."""
    fmt = fmt or {}
    cols = list(df.columns)
    align = ["---:" if pd.api.types.is_numeric_dtype(df[c]) else "---" for c in cols]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(align) + "|"]
    for _, r in df.iterrows():
        cells = []
        for i, c in enumerate(cols):
            v = r[c]
            cells.append(fmt[c](v) if c in fmt else (f"{v:,.2f}" if isinstance(v, float) else str(v)))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def margin(df):
    return 100 * df["profit"].sum() / df["revenue"].sum()


# ------------------------------------------------------------------ metrics
def compute(clean, master):
    orders = clean["orders"]
    v = master[master["order_status"] == "Completed"].copy()
    M, T = {}, {}

    # --- headline KPIs
    st = orders["order_status"].value_counts()
    M["revenue"], M["profit"] = v["revenue"].sum(), v["profit"].sum()
    M["orders"] = int(v["order_id"].nunique())
    M["aov"] = M["revenue"] / M["orders"]
    M["margin_pct"] = 100 * M["profit"] / M["revenue"]
    M["quantity"] = int(v["quantity"].sum())
    M["return_rate_pct"] = 100 * st["Returned"] / (st["Returned"] + st["Completed"])
    M["cancel_rate_pct"] = 100 * st["Cancelled"] / st.sum()
    M["active_customers"] = int(v["customer_id"].nunique())
    M["returned_revenue"] = master.loc[master["order_status"] == "Returned", "revenue"].sum()
    M["cancelled_revenue"] = master.loc[master["order_status"] == "Cancelled", "revenue"].sum()
    M["returned_orders"], M["cancelled_orders"] = int(st["Returned"]), int(st["Cancelled"])

    # --- time
    y = v.groupby("order_year").agg(revenue=("revenue", "sum"), profit=("profit", "sum"),
                                    orders=("order_id", "nunique"))
    y["margin_pct"] = 100 * y["profit"] / y["revenue"]
    y["aov"] = y["revenue"] / y["orders"]
    y["rev_yoy"] = y["revenue"].pct_change() * 100
    y["profit_yoy"] = y["profit"].pct_change() * 100
    T["yearly"] = y
    mo = v.groupby("order_month").agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    mo["mom"] = mo["revenue"].pct_change() * 100
    T["monthly"] = mo
    M["dec_2024_rev"] = float(mo["revenue"].iloc[-1])
    M["dec_2024_mom"] = float(mo["mom"].iloc[-1])
    M["best_month"], M["worst_month"] = mo["revenue"].idxmax(), mo["revenue"].idxmin()
    M["best_month_rev"], M["worst_month_rev"] = mo["revenue"].max(), mo["revenue"].min()

    cal = v.groupby([v["order_year"], v["order_date"].dt.month.rename("mn")])["revenue"].sum().groupby("mn").mean()
    si = (cal / cal.mean())
    T["seasonality"] = pd.DataFrame({"month": [MONTHS[i - 1] for i in si.index], "seasonality_index": si.values})
    q4 = v[v["order_date"].dt.month >= 10].groupby("order_year")["revenue"].sum() / y["revenue"] * 100
    M["q4_share_by_year"] = {int(k): float(val) for k, val in q4.items()}
    q4mask = v["order_date"].dt.month >= 10
    M["q4_avg_discount_pct"], M["other_avg_discount_pct"] = 100 * v.loc[q4mask, "discount"].mean(), 100 * v.loc[~q4mask, "discount"].mean()
    M["q4_margin_pct"], M["other_margin_pct"] = margin(v[q4mask]), margin(v[~q4mask])
    jan_drop = []
    for yr in [2023, 2024]:
        dec = mo.loc[pd.Timestamp(yr - 1, 12, 1), "revenue"]; jan = mo.loc[pd.Timestamp(yr, 1, 1), "revenue"]
        jan_drop.append(100 * (jan - dec) / dec)
    M["jan_drop_pct"] = jan_drop

    # --- category / sub-category
    def grp(keys):
        g = v.groupby(keys).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), units=("quantity", "sum"),
                                avg_discount=("discount", "mean"))
        g["margin_pct"] = 100 * g["profit"] / g["revenue"]
        g["rev_share"] = 100 * g["revenue"] / g["revenue"].sum()
        g["profit_share"] = 100 * g["profit"] / g["profit"].sum()
        return g
    T["category"] = grp("category").sort_values("revenue", ascending=False)
    T["sub"] = grp(["category", "sub_category"]).reset_index().sort_values("margin_pct")
    cy = v.groupby(["category", "order_year"])["revenue"].sum().unstack()
    T["cat_growth"] = (cy[2024] / cy[2023] - 1) * 100

    # --- products
    p = v.groupby(["product_id", "product_name", "category", "sub_category"]).agg(
        units=("quantity", "sum"), revenue=("revenue", "sum"), profit=("profit", "sum"),
        avg_discount=("discount", "mean")).reset_index()
    p["margin_pct"] = 100 * p["profit"] / p["revenue"]
    T["prod"] = p
    M["n_products"] = len(p)
    M["n_loss_products"] = int((p["profit"] < 0).sum())
    M["loss_products_revenue"] = p.loc[p["profit"] < 0, "revenue"].sum()
    M["loss_products_loss"] = p.loc[p["profit"] < 0, "profit"].sum()
    ps = p.sort_values("revenue", ascending=False)
    M["n_products_80"] = int(((ps["revenue"].cumsum() - ps["revenue"]) / ps["revenue"].sum() < 0.8).sum())

    # --- regions
    r = v.groupby("region").agg(revenue=("revenue", "sum"), profit=("profit", "sum"),
                                customers=("customer_id", "nunique"), orders=("order_id", "nunique"),
                                avg_discount=("discount", "mean"))
    r["margin_pct"] = 100 * r["profit"] / r["revenue"]
    r["rev_share"] = 100 * r["revenue"] / r["revenue"].sum()
    r["rev_per_customer"] = r["revenue"] / r["customers"]
    ry = v.groupby(["region", "order_year"])["revenue"].sum().unstack()
    r["growth_2024"] = (ry[2024] / ry[2023] - 1) * 100
    T["region"] = r.sort_values("revenue", ascending=False)
    rc = v.groupby(["region", "category"]).agg(p=("profit", "sum"), r=("revenue", "sum"))
    T["region_cat_margin"] = (100 * rc["p"] / rc["r"]).unstack()

    # --- segments
    s = v.groupby("segment").agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"),
                                 customers=("customer_id", "nunique"), avg_discount=("discount", "mean"))
    s["margin_pct"] = 100 * s["profit"] / s["revenue"]
    s["rev_share"] = 100 * s["revenue"] / s["revenue"].sum()
    s["aov"] = s["revenue"] / s["orders"]
    s["orders_per_customer"] = s["orders"] / s["customers"]
    T["segment"] = s.sort_values("revenue", ascending=False)
    sy = v.groupby(["segment", "order_year"])["revenue"].sum().unstack()
    T["segment_share_by_year"] = (sy / sy.sum() * 100)

    # --- discounts
    bins = [-0.001, 0, 0.10, 0.20, 0.30, 0.40, 1.0]
    labels = ["No discount", "1-10%", "11-20%", "21-30%", "31-40%", ">40%"]
    v["band"] = pd.cut(v["discount"], bins=bins, labels=labels)
    d = v.groupby("band", observed=True).agg(lines=("order_item_id", "count"), revenue=("revenue", "sum"),
                                             profit=("profit", "sum"), avg_units=("quantity", "mean"))
    d["margin_pct"] = 100 * d["profit"] / d["revenue"]
    d["share_lines"] = 100 * d["lines"] / d["lines"].sum()
    T["discount"] = d
    hi = v[v["discount"] > 0.20]
    M["hi_disc_lines"], M["hi_disc_share_lines"] = len(hi), 100 * len(hi) / len(v)
    M["hi_disc_revenue"], M["hi_disc_profit"], M["hi_disc_margin"] = hi["revenue"].sum(), hi["profit"].sum(), margin(hi)
    M["lo_disc_margin"] = margin(v[v["discount"] <= 0.20])
    M["no_disc_margin"] = margin(v[v["discount"] == 0])
    M["profit_foregone_hi"] = -hi["profit"].clip(upper=0).sum()
    hs = hi.groupby(["category", "sub_category"]).agg(lines=("order_item_id", "count"), revenue=("revenue", "sum"),
                                                      profit=("profit", "sum")).reset_index().sort_values("profit")
    T["hi_disc_sub"] = hs
    M["corr_discount_margin_lines"] = float((v["discount"]).corr(v["profit"] / v["revenue"]))

    # break-even discount per sub-category = margin earned at list (undiscounted) price
    g = v.assign(gross=v["quantity"] * v["unit_price"]).groupby("sub_category").agg(gross=("gross", "sum"), cost=("cost", "sum"))
    lmgn = (1 - g["cost"] / g["gross"])
    v["list_margin"] = v["sub_category"].map(lmgn)
    beyond = v[v["discount"] > v["list_margin"]]
    be = pd.DataFrame({"list_margin_pct": 100 * lmgn})
    bl = beyond.groupby("sub_category").agg(lines=("order_item_id", "count"), profit=("profit", "sum"))
    tot = v.groupby("sub_category")["order_item_id"].count()
    be["lines_beyond_break_even_pct"] = 100 * (bl["lines"] / tot).reindex(be.index).fillna(0)
    be["profit_on_those_lines"] = bl["profit"].reindex(be.index).fillna(0)
    T["break_even"] = be.reset_index().sort_values("list_margin_pct")
    M["beyond_be_lines"], M["beyond_be_profit"] = len(beyond), beyond["profit"].sum()
    M["beyond_be_profitable_share"] = 100 * (beyond["profit"] > 0).mean()

    # volume response: units per line, no discount vs >=30% discount, within the same sub-category
    ups = []
    for sc_, grp_ in v.groupby("sub_category"):
        a_, b_ = grp_[grp_["discount"] == 0]["quantity"], grp_[grp_["discount"] >= 0.30]["quantity"]
        if len(a_) >= 30 and len(b_) >= 30:
            ups.append(100 * (b_.mean() / a_.mean() - 1))
    M["vol_uplift_avg_pct"], M["vol_uplift_min_pct"], M["vol_uplift_max_pct"] = float(np.mean(ups)), float(np.min(ups)), float(np.max(ups))
    M["vol_uplift_n_subs"] = len(ups)

    # scenario: cap discount at 20% (units held constant, then with volume loss on affected lines)
    capped_rev = v["quantity"] * v["unit_price"] * (1 - v["discount"].clip(upper=0.20))
    capped_profit = capped_rev - v["cost"]
    aff = v["discount"] > 0.20
    scen = []
    for retention in (1.0, 0.75, 0.5):
        new_aff_profit = (capped_profit[aff] * retention).sum()
        new_total = M["profit"] - v.loc[aff, "profit"].sum() + new_aff_profit
        scen.append({"units_retained_on_affected_lines": f"{retention:.0%}",
                     "total_profit": new_total, "profit_change": new_total - M["profit"],
                     "total_margin_pct": 100 * new_total / (M["revenue"] - v.loc[aff, "revenue"].sum()
                                                            + (capped_rev[aff] * retention).sum())})
    T["scenario"] = pd.DataFrame(scen)

    # --- returns
    oc = master[["order_id", "order_status", "category", "region", "segment"]].drop_duplicates()
    oc = oc[oc["order_status"].isin(["Completed", "Returned"])]
    T["return_cat"] = oc.groupby("category")["order_status"].apply(lambda x: 100 * (x == "Returned").mean()).sort_values(ascending=False)
    T["return_region"] = oc.drop_duplicates(["order_id", "region"]).groupby("region")["order_status"].apply(lambda x: 100 * (x == "Returned").mean()).sort_values(ascending=False)

    # --- payments
    pay = v.groupby("payment_method").agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"))
    pay["aov"] = pay["revenue"] / pay["orders"]
    pay["share"] = 100 * pay["orders"] / pay["orders"].sum()
    T["payment"] = pay.sort_values("orders", ascending=False)

    # --- customers
    c = v.groupby("customer_id").agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"),
                                     last=("order_date", "max"))
    M["repeat_pct"] = 100 * (c["orders"] >= 2).mean()
    M["repeat_customers"] = int((c["orders"] >= 2).sum())
    M["repeat_rev_share"] = 100 * c.loc[c["orders"] >= 2, "revenue"].sum() / c["revenue"].sum()
    M["orders_per_customer"] = float(c["orders"].mean())
    cs = c.sort_values("revenue", ascending=False)
    k = int(np.ceil(0.2 * len(cs)))
    M["top20_share"] = 100 * cs["revenue"].head(k).sum() / cs["revenue"].sum()
    M["top_customer_share"] = 100 * cs["revenue"].iloc[0] / cs["revenue"].sum()
    end = master["order_date"].max()
    inactive = c[(end - c["last"]).dt.days > 90]
    M["inactive90_customers"] = len(inactive)
    M["inactive90_history_rev"] = inactive["revenue"].sum()
    inactive_valuable = inactive[inactive["orders"] >= cs["orders"].median()]
    M["inactive90_valuable"] = len(inactive_valuable)
    M["inactive90_valuable_rev"] = inactive_valuable["revenue"].sum()
    M["last_order_date"] = str(end.date())
    M["customers_total"] = int(len(clean["customers"]))
    M["customers_never_bought"] = int(len(clean["customers"]) - len(c))
    qrank = pd.qcut(c["revenue"].rank(method="first", ascending=False), 4, labels=["Q1 (top)", "Q2", "Q3", "Q4 (bottom)"])
    T["cust_quartile"] = (c.groupby(qrank, observed=True)["revenue"].sum() / c["revenue"].sum() * 100)

    # attach rate: orders with Phones/Laptops that also contain Accessories
    sub_by_order = v.groupby("order_id")["sub_category"].agg(set)
    core = sub_by_order[sub_by_order.apply(lambda s_: bool({"Phones", "Laptops"} & s_))]
    M["core_tech_orders"] = len(core)
    M["accessory_attach_pct"] = 100 * core.apply(lambda s_: "Accessories" in s_).mean()
    M["accessory_margin_pct"] = float(T["sub"].set_index("sub_category").loc["Accessories", "margin_pct"])
    return M, T, v


# ------------------------------------------------------------------ writers
def write_insights(M, T, path):
    y, cat, sub, reg, seg, d = T["yearly"], T["category"], T["sub"], T["region"], T["segment"], T["discount"]
    p = T["prod"]
    top_rev = p.nlargest(10, "revenue")[["product_name", "sub_category", "revenue", "profit", "margin_pct"]]
    top_pro = p.nlargest(10, "profit")[["product_name", "sub_category", "revenue", "profit", "margin_pct"]]
    bottom = p.nsmallest(10, "profit")[["product_name", "sub_category", "revenue", "profit", "margin_pct", "avg_discount"]]
    mf = {"revenue": lambda x: f"{x:,.0f}", "profit": lambda x: f"{x:,.0f}", "margin_pct": pc,
          "avg_discount": lambda x: pc(100 * x), "units": lambda x: f"{x:,.0f}"}

    loss_sub = sub[sub["profit"] < 0]
    best_cat, top_margin_cat = cat["revenue"].idxmax(), cat["margin_pct"].idxmax()
    lines = []
    A = lines.append
    A("# Business Insights\n")
    A("> **Data notice:** the dataset is **synthetic**. These insights describe this generated data and "
      "are not claims about any real company. Every figure is computed by `python/generate_reports.py` "
      "from the cleaned data (valid sales = `Completed` orders; amounts in INR).\n")

    A("## 1. Headline performance\n")
    A(f"- Revenue **{m(M['revenue'])}**, profit **{m(M['profit'])}** (margin **{pc(M['margin_pct'])}**) from "
      f"**{M['orders']:,}** completed orders and **{M['quantity']:,}** units; average order value **INR {M['aov']:,.0f}**.")
    A(f"- Revenue grew **{pc(y['rev_yoy'].iloc[1])}** in 2023 and **{pc(y['rev_yoy'].iloc[2])}** in 2024, but profit grew "
      f"slightly slower (**{pc(y['profit_yoy'].iloc[1])}** and **{pc(y['profit_yoy'].iloc[2])}**), so margin slipped from "
      f"{pc(y['margin_pct'].iloc[0])} (2022) to {pc(y['margin_pct'].iloc[2])} (2024).\n")
    A(table(y.reset_index()[["order_year", "revenue", "profit", "margin_pct", "rev_yoy", "profit_yoy", "aov"]]
            .rename(columns={"order_year": "year", "rev_yoy": "revenue_yoy_%", "profit_yoy": "profit_yoy_%"})
            .astype({"year": int}),
            {"year": lambda x: str(int(x)), "revenue": mf["revenue"], "profit": mf["profit"], "margin_pct": pc,
             "revenue_yoy_%": lambda x: "-" if pd.isna(x) else pc(x), "profit_yoy_%": lambda x: "-" if pd.isna(x) else pc(x),
             "aov": lambda x: f"{x:,.0f}"}))
    A("\n_Evidence: notebook sections 3-4; SQL Q02, Q03._\n")

    A("## 2. Top-performing categories\n")
    A(f"- **{best_cat}** is the largest category: **{pc(cat.loc[best_cat, 'rev_share'])}** of revenue and "
      f"**{pc(cat.loc[best_cat, 'profit_share'])}** of profit, at a {pc(cat.loc[best_cat, 'margin_pct'])} margin.")
    A(f"- **{top_margin_cat}** has the best margin (**{pc(cat.loc[top_margin_cat, 'margin_pct'])}**) but only "
      f"{pc(cat.loc[top_margin_cat, 'rev_share'])} of revenue, so it contributes {pc(cat.loc[top_margin_cat, 'profit_share'])} of profit.\n")
    A(table(cat.reset_index()[["category", "revenue", "profit", "margin_pct", "rev_share", "profit_share"]]
            .rename(columns={"rev_share": "revenue_share_%", "profit_share": "profit_share_%"}),
            {"revenue": mf["revenue"], "profit": mf["profit"], "margin_pct": pc, "revenue_share_%": pc, "profit_share_%": pc}))
    A("\n_Evidence: notebook section 5; SQL Q09, Q10, Q11._\n")

    A("## 3. Highest revenue-generating products\n")
    A(table(top_rev, mf))
    A(f"\nThe top 10 products are all in sub-categories {', '.join(sorted(set(top_rev['sub_category'])))}. "
      f"**{M['n_products_80']} of {M['n_products']}** products generate 80% of revenue.\n")
    A("_Evidence: notebook section 6; SQL Q06, Q28._\n")

    A("## 4. Most profitable products\n")
    A(table(top_pro, mf))
    A("\n_Evidence: SQL Q07, Q27._\n")

    A("## 5. Underperforming categories and products\n")
    if len(loss_sub):
        names = ", ".join(f"**{r.sub_category}** ({pc(r.margin_pct)} margin, {m(r.profit, 2)})" for r in loss_sub.itertuples())
        A(f"- Sub-categories with negative total profit: {names}. "
          + (f"Both are in the Furniture category, which is why its margin ({pc(cat.loc['Furniture', 'margin_pct'])}) trails Office Supplies and Technology."
             if set(loss_sub['category']) == {"Furniture"} else ""))
    low = sub[sub["profit"] >= 0].head(3)
    A("- Next-lowest margins: " + ", ".join(f"{r.sub_category} ({pc(r.margin_pct)})" for r in low.itertuples()) + ".")
    A(f"- **{M['n_loss_products']} of {M['n_products']}** products lose money overall: combined loss "
      f"{m(-M['loss_products_loss'], 2)} on {m(M['loss_products_revenue'])} of revenue.\n")
    A(table(sub[["category", "sub_category", "revenue", "profit", "margin_pct", "avg_discount"]], mf))
    A("\n**10 least profitable products**\n")
    A(table(bottom, mf))
    A("\n_Evidence: notebook sections 5-6; SQL Q08, Q10, Q17._\n")

    A("## 6. Regional opportunities\n")
    lm, hm = reg["margin_pct"].idxmin(), reg["margin_pct"].idxmax()
    ld = reg["avg_discount"].idxmax()
    if reg.index[0] == hm:
        A(f"- **{reg.index[0]}** leads on both revenue ({pc(reg.iloc[0]['rev_share'])} share) and margin ({pc(reg.loc[hm, 'margin_pct'])}).")
    else:
        A(f"- **{reg.index[0]}** leads on revenue ({pc(reg.iloc[0]['rev_share'])} share); the best margin ({pc(reg.loc[hm, 'margin_pct'])}) is in **{hm}**.")
    A(f"- **{lm}** has the lowest margin (**{pc(reg.loc[lm, 'margin_pct'])}**, {reg.loc[hm, 'margin_pct'] - reg.loc[lm, 'margin_pct']:.1f} points "
      f"below {hm}); the highest average discount is in **{ld}** ({pc(100 * reg.loc[ld, 'avg_discount'])} vs "
      f"{pc(100 * reg['avg_discount'].min())} lowest).")
    fg = reg["growth_2024"].idxmax()
    A(f"- Fastest 2024 revenue growth: **{fg}** ({pc(reg.loc[fg, 'growth_2024'])}); slowest: **{reg['growth_2024'].idxmin()}** "
      f"({pc(reg['growth_2024'].min())}).")
    A(f"- Revenue per active customer ranges from INR {reg['rev_per_customer'].min():,.0f} ({reg['rev_per_customer'].idxmin()}) to "
      f"INR {reg['rev_per_customer'].max():,.0f} ({reg['rev_per_customer'].idxmax()}).\n")
    A(table(reg.reset_index()[["region", "revenue", "profit", "margin_pct", "rev_share", "customers", "rev_per_customer", "avg_discount", "growth_2024"]]
            .rename(columns={"rev_share": "revenue_share_%", "growth_2024": "growth_2024_%"}),
            {"revenue": mf["revenue"], "profit": mf["profit"], "margin_pct": pc, "revenue_share_%": pc, "customers": lambda x: f"{x:,.0f}",
             "rev_per_customer": lambda x: f"{x:,.0f}", "avg_discount": mf["avg_discount"], "growth_2024_%": pc}))
    A("\n_Evidence: notebook section 7; SQL Q12, Q13._\n")

    A("## 7. Customer segment trends\n")
    aov_txt = (f"also the highest average order value (INR {seg['aov'].max():,.0f})." if seg['aov'].idxmax() == seg.index[0]
               else f"the highest average order value belongs to {seg['aov'].idxmax()} (INR {seg['aov'].max():,.0f}).")
    A(f"- **{seg.index[0]}** is the largest segment ({pc(seg.iloc[0]['rev_share'])} of revenue) and " + aov_txt)
    A(f"- Segment margins are close ({pc(seg['margin_pct'].min())} to {pc(seg['margin_pct'].max())}), so segment choice matters more for "
      f"volume than for profitability.")
    sh = T["segment_share_by_year"]
    A("- Revenue share 2022 -> 2024: " + "; ".join(f"{k} {pc(sh.loc[k, 2022])} -> {pc(sh.loc[k, 2024])}" for k in sh.index) + ".\n")
    A(table(seg.reset_index()[["segment", "revenue", "rev_share", "margin_pct", "customers", "orders_per_customer", "aov"]]
            .rename(columns={"rev_share": "revenue_share_%"}),
            {"revenue": mf["revenue"], "revenue_share_%": pc, "margin_pct": pc, "customers": lambda x: f"{x:,.0f}",
             "orders_per_customer": lambda x: f"{x:.1f}", "aov": lambda x: f"{x:,.0f}"}))
    A(f"\n- Customer concentration: the top 20% of customers produce **{pc(M['top20_share'], 0)}** of revenue; "
      f"{M['customers_never_bought']:,} of {M['customers_total']:,} registered customers have no completed order.")
    A(f"- {pc(M['repeat_pct'])} of buying customers placed 2+ orders ({pc(M['repeat_rev_share'])} of revenue). **Caveat:** this is unusually high "
      f"because the generator creates ~{M['orders']:,} orders for only {M['customers_total']:,} customers; do not treat it as a benchmark.\n")
    A("_Evidence: notebook sections 8 and 13; SQL Q14, Q21-Q24._\n")

    A("## 8. Impact of discounts\n")
    A(f"- Margin falls steadily as discounts deepen: **{pc(M['no_disc_margin'])}** with no discount, "
      f"{pc(d.loc['11-20%', 'margin_pct'])} at 11-20%, **{pc(d.loc['21-30%', 'margin_pct'])}** at 21-30% and "
      f"**{pc(d.loc['>40%', 'margin_pct'])}** above 40%.")
    A(f"- Lines discounted above 20% are {pc(M['hi_disc_share_lines'])} of order lines but make a combined **loss of {m(-M['hi_disc_profit'], 2)}** "
      f"on {m(M['hi_disc_revenue'])} revenue (margin {pc(M['hi_disc_margin'])}); lines at or below 20% earn {pc(M['lo_disc_margin'])}.")
    A(f"- **Volume lift is small compared with the price cut:** within the same sub-category, units per line rise only "
      f"**{M['vol_uplift_avg_pct']:.0f}%** on average (range {M['vol_uplift_min_pct']:.0f}% to {M['vol_uplift_max_pct']:.0f}% across "
      f"{M['vol_uplift_n_subs']} sub-categories with enough data) between undiscounted lines and lines discounted 30% or more, while the price falls by at least 30%. "
      f"(The *overall* units-per-line column below drops at high discounts because those bands are mostly Furniture, which sells fewer units per line: a mix effect, not a discount effect.)")
    A(f"- **Break-even rule:** a sub-category's break-even discount equals its margin at list price. {M['beyond_be_lines']:,} lines were discounted beyond their sub-category's break-even; "
      f"{pc(M['beyond_be_profitable_share'])} of them still made a profit (products within a sub-category differ in margin), and together they made {m(M['beyond_be_profit'], 2)}.\n")
    A(table(d.reset_index()[["band", "lines", "share_lines", "revenue", "profit", "margin_pct", "avg_units"]]
            .rename(columns={"band": "discount_band", "share_lines": "share_of_lines_%", "avg_units": "avg_units_per_line"}),
            {"lines": lambda x: f"{x:,.0f}", "share_of_lines_%": pc, "revenue": mf["revenue"], "profit": mf["profit"],
             "margin_pct": pc, "avg_units_per_line": lambda x: f"{x:.2f}"}))
    A("\nBreak-even discount by sub-category (margin at list price) and lines discounted beyond it:\n")
    A(table(T["break_even"], {"list_margin_pct": pc, "lines_beyond_break_even_pct": pc, "profit_on_those_lines": mf["profit"]}))
    A("\nWhere the >20% discounts hurt most (profit on lines discounted above 20%):\n")
    A(table(T["hi_disc_sub"].head(6), {"lines": lambda x: f"{x:,.0f}", "revenue": mf["revenue"], "profit": mf["profit"]}))
    A("\n_Evidence: notebook section 10; SQL Q16, Q17._\n")

    A("## 9. Seasonal trends\n")
    si = T["seasonality"].set_index("month")["seasonality_index"]
    A(f"- Strongest months: **{si.idxmax()}** (index {si.max():.2f}) and {si.drop(si.idxmax()).idxmax()} ({si.drop(si.idxmax()).max():.2f}); "
      f"weakest: **{si.idxmin()}** ({si.min():.2f}). Index 1.00 = average month.")
    A("- Share of annual revenue earned in Oct-Dec: " + ", ".join(f"{k}: {pc(val)}" for k, val in M["q4_share_by_year"].items()) + ".")
    A(f"- January revenue falls by {abs(M['jan_drop_pct'][0]):.0f}% (Dec 2022 -> Jan 2023) and {abs(M['jan_drop_pct'][1]):.0f}% (Dec 2023 -> Jan 2024) after the festive peak.")
    A(f"- Festive-season discounting: average discount is {pc(M['q4_avg_discount_pct'])} in Oct-Dec vs {pc(M['other_avg_discount_pct'])} in other months, "
      f"and margin is {pc(M['q4_margin_pct'])} vs {pc(M['other_margin_pct'])}, so the busiest quarter earns a lower margin than the rest of the year.")
    A(f"- Peak month overall: {M['best_month']:%b %Y} ({m(M['best_month_rev'])}); lowest: {M['worst_month']:%b %Y} ({m(M['worst_month_rev'])}).\n")
    A(table(T["seasonality"], {"seasonality_index": lambda x: f"{x:.2f}"}))
    A("\n_Evidence: notebook section 4; SQL Q04, Q05, Q26._\n")

    A("## 10. Returns, cancellations and payments\n")
    A(f"- Return rate **{pc(M['return_rate_pct'])}** of completed+returned orders ({M['returned_orders']:,} orders, {m(M['returned_revenue'])} refunded revenue); "
      f"cancellation rate **{pc(M['cancel_rate_pct'])}** ({M['cancelled_orders']:,} orders, {m(M['cancelled_revenue'])}).")
    A("- Return rate by category: " + ", ".join(f"{k} {pc(val)}" for k, val in T["return_cat"].items()) + ".")
    A("- Payment mix (share of completed orders): " + ", ".join(f"{k} {pc(r.share)}" for k, r in T["payment"].iterrows()) + ".\n")
    A("_Evidence: notebook sections 11-12; SQL Q18-Q20._\n")

    A("## 11. Business risks (supported by the data)\n")
    risks = [
        f"**Margin erosion:** profit margin fell from {pc(y['margin_pct'].iloc[0])} to {pc(y['margin_pct'].iloc[2])} while revenue grew {pc(100 * (y['revenue'].iloc[2] / y['revenue'].iloc[0] - 1), 0)} over two years.",
        f"**Discount leakage:** lines discounted above 20% lose {m(-M['hi_disc_profit'], 2)} in total, equal to {pc(100 * -M['hi_disc_profit'] / M['profit'])} of reported profit.",
        f"**Loss-making products:** {M['n_loss_products']} products (and the {', '.join(loss_sub['sub_category'])} lines) destroy profit.",
        f"**Category concentration:** Technology provides {pc(cat.loc['Technology', 'rev_share'])} of revenue at a {pc(cat.loc['Technology', 'margin_pct'])} margin; Phones and Laptops alone have margins of "
        f"{pc(sub.set_index('sub_category').loc['Phones', 'margin_pct'])} and {pc(sub.set_index('sub_category').loc['Laptops', 'margin_pct'])}.",
        f"**Seasonal dependence:** Oct-Dec delivers {pc(M['q4_share_by_year'][2024])} of 2024 revenue, then January drops sharply.",
        f"**Customer concentration:** the top 20% of customers drive {pc(M['top20_share'], 0)} of revenue.",
        f"**Order leakage:** returns and cancellations together remove {m(M['returned_revenue'] + M['cancelled_revenue'])} of order value from reported revenue.",
    ]
    for r_ in risks:
        A(f"- {r_}")
    A("\n---\n_Generated by `python/generate_reports.py`. Re-run after changing the data to refresh every number._")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_recommendations(M, T, path):
    cat, sub, reg, seg, d, scen = T["category"], T["sub"], T["region"], T["segment"], T["discount"], T["scenario"]
    p = T["prod"]
    loss_sub = sub[sub["profit"] < 0]["sub_category"].tolist()
    loss_prod = p[p["profit"] < 0].nsmallest(5, "profit")
    lm = reg["margin_pct"].idxmin(); hm = reg["margin_pct"].idxmax()
    si = T["seasonality"].set_index("month")["seasonality_index"]
    best_sub = sub.nlargest(3, "margin_pct")
    s0, s1, s2 = scen.iloc[0], scen.iloc[1], scen.iloc[2]
    L = []
    A = L.append
    A("# Business Recommendations\n")
    A("> **Data notice:** based on a **synthetic** dataset. Recommendations show how the analysis would translate into decisions; "
      "the 'what-if' figures are scenario estimates, not forecasts. Each recommendation points to the evidence in `reports/Business_Insights.md`.\n")

    A("## 1. Pricing and discount strategy (highest impact)\n")
    A(f"**Evidence:** margin is {pc(M['no_disc_margin'])} with no discount but {pc(M['hi_disc_margin'])} on lines discounted above 20% "
      f"({m(-M['hi_disc_profit'], 2)} combined loss). Volume responds only weakly: units per line rise about {M['vol_uplift_avg_pct']:.0f}% on average "
      f"between undiscounted and 30%+ discounted lines within a sub-category, far less than the 30%+ price cut.\n")
    A("**Actions**")
    A("1. Introduce a **20% discount ceiling** that needs manager approval to exceed, with the strictest guard-rails on "
      + ", ".join(loss_sub) + " and Chairs, where discounts above 20% cost the most profit (Business_Insights section 8).")
    A("   Better still, set caps **per sub-category** at a safe margin below its break-even discount (margin at list price, see Business_Insights section 8).")
    A("2. Replace blanket discounts with targeted offers (bundles, volume tiers, loyalty rewards) so discounts reward larger baskets.")
    A(f"3. Review the festive-season promotion calendar: average discount is {pc(M['q4_avg_discount_pct'])} in Oct-Dec vs {pc(M['other_avg_discount_pct'])} in other months "
      f"(margin {pc(M['q4_margin_pct'])} vs {pc(M['other_margin_pct'])}), i.e. discounts are deepest when demand is already highest.\n")
    A("**Scenario (assumption-based):** capping discounts at 20% while keeping the same units would move total profit from "
      f"{m(M['profit'])} to {m(s0['total_profit'])} ({m(s0['profit_change'])} change). Even if 50% of units on the affected lines were lost, "
      f"profit would be {m(s2['total_profit'])} ({m(s2['profit_change'])} vs. today), because those lines currently lose money.\n")
    A(table(scen.rename(columns={"units_retained_on_affected_lines": "units_retained_on_>20%_discount_lines"}),
            {"total_profit": lambda x: f"{x:,.0f}", "profit_change": lambda x: f"{x:+,.0f}", "total_margin_pct": pc}))
    A("")

    A("## 2. Product strategy\n")
    A(f"**Evidence:** {M['n_loss_products']} of {M['n_products']} products lose money ({m(-M['loss_products_loss'], 2)} combined); "
      f"{', '.join(loss_sub)} have negative total profit. The five worst products: "
      + ", ".join(f"{r.product_name} ({m(r.profit, 2)})" for r in loss_prod.itertuples()) + ".\n")
    A("**Actions**")
    A("1. **Reprice or renegotiate cost** for loss-making furniture lines before any further promotion; delist products that stay negative at a 20% discount cap.")
    A(f"2. **Protect and grow the high-margin lines:** {', '.join(f'{r.sub_category} ({pc(r.margin_pct)})' for r in best_sub.itertuples())}.")
    A(f"3. **Raise accessory attach rate:** only {pc(M['accessory_attach_pct'])} of the {M['core_tech_orders']:,} orders containing Phones or Laptops also include Accessories, "
      f"which earn a {pc(M['accessory_margin_pct'])} margin. Bundle them at checkout.")
    A(f"4. **Rationalise the long tail:** {M['n_products_80']} of {M['n_products']} products produce 80% of revenue; review the rest for margin and shelf/stock cost.\n")

    A("## 3. Marketing strategy\n")
    A(f"**Evidence:** {si.idxmax()} has a seasonality index of {si.max():.2f} and {si.idxmin()} only {si.min():.2f}; "
      f"Oct-Dec produced {pc(M['q4_share_by_year'][2024])} of 2024 revenue, and January revenue drops {abs(M['jan_drop_pct'][1]):.0f}% from December.\n")
    A("**Actions**")
    A("1. Start festive campaigns early (September) and focus them on high-margin products rather than deep price cuts.")
    A("2. Run a **January / low-season engagement plan** (loyalty points, bundle offers, B2B contract renewals) to soften the post-peak drop.")
    A(f"3. Prioritise **{seg.index[0]}** buyers for acquisition (largest revenue share at {pc(seg.iloc[0]['rev_share'])}); use "
      f"{seg['aov'].idxmax()} AOV (INR {seg['aov'].max():,.0f}) as the target for upsell messaging.\n")

    A("## 4. Customer retention\n")
    A(f"**Evidence:** the top 20% of customers deliver {pc(M['top20_share'], 0)} of revenue. {M['inactive90_customers']:,} buying customers have not purchased in the "
      f"90 days before the last order date ({M['last_order_date']}); {M['inactive90_valuable']:,} of them had an above-median order history worth "
      f"{m(M['inactive90_valuable_rev'])} historically. {M['customers_never_bought']:,} registered customers have never completed an order.\n")
    A("**Actions**")
    A("1. Create a **VIP programme** for the top revenue quartile (priority delivery, early access) to protect concentrated revenue.")
    A("2. Launch a **win-back campaign** for the above-median customers who have gone quiet for 90+ days (SQL Q24 provides the RFM segmentation).")
    A("3. Add an **onboarding journey** to convert registered-but-never-purchased customers.")
    A(f"4. Reduce order leakage: returns ({pc(M['return_rate_pct'])}) and cancellations ({pc(M['cancel_rate_pct'])}) removed {m(M['returned_revenue'] + M['cancelled_revenue'])} of order value; "
      f"investigate {T['return_cat'].index[0]} first (highest return rate at {pc(T['return_cat'].iloc[0])}).\n")

    A("## 5. Regional growth\n")
    A(f"**Evidence:** {reg.index[0]} is the largest region ({pc(reg.iloc[0]['rev_share'])} of revenue); {lm} has the lowest margin "
      f"({pc(reg.loc[lm, 'margin_pct'])} vs. {pc(reg.loc[hm, 'margin_pct'])} in {hm}) and the highest average discount "
      f"({pc(100 * reg['avg_discount'].max())}).\n")
    A("**Actions**")
    A(f"1. **{lm}:** align discount approval rules with other regions before investing in growth; closing half the margin gap to {hm} is worth about "
      f"{m((reg.loc[hm, 'margin_pct'] - reg.loc[lm, 'margin_pct']) / 2 / 100 * reg.loc[lm, 'revenue'], 2)} of profit at current revenue.")
    A(f"2. **{reg.index[0]} and {reg.index[1]}:** invest in capacity and retention first, since they carry {pc(reg.iloc[0]['rev_share'] + reg.iloc[1]['rev_share'])} of revenue at healthy margins.")
    A(f"3. Pilot targeted acquisition in **{reg['growth_2024'].idxmax()}**, the fastest-growing region in 2024 ({pc(reg['growth_2024'].max())}).\n")

    A("## 6. Profit optimisation (summary roadmap)\n")
    A("| Priority | Initiative | Evidence | Expected effect |\n|---|---|---|---|")
    A(f"| 1 | Discount ceiling at 20% | >20% discount lines lose {m(-M['hi_disc_profit'], 2)} | Largest, fastest profit lift (scenario above) |")
    A(f"| 2 | Fix loss-making furniture lines | {', '.join(loss_sub)} negative; {M['n_loss_products']} products below zero | Stops structural losses |")
    A(f"| 3 | Accessory attach and bundling | {pc(M['accessory_attach_pct'])} attach vs. {pc(M['accessory_margin_pct'])} margin | Higher-margin basket mix |")
    A(f"| 4 | Regional discount alignment ({lm}) | {pc(reg.loc[lm, 'margin_pct'])} margin vs. {pc(reg.loc[hm, 'margin_pct'])} best | Margin gap closure |")
    A("| 5 | Retention and win-back | Concentrated revenue; inactive high-value customers | Protects revenue base |")
    A("| 6 | Seasonal planning | Q4 concentration; January drop | Smoother cash flow, less panic discounting |")
    A("\n---\n_Generated by `python/generate_reports.py`. Scenario figures hold unit prices and costs constant and are illustrative._")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def to_jsonable(o):
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating,)): return float(o)
    if isinstance(o, pd.Timestamp): return str(o.date())
    return str(o)


def main():
    clean, master, _ = dc.run_pipeline(write=True)
    M, T, _v = compute(clean, master)
    REPORTS.mkdir(exist_ok=True)
    write_insights(M, T, REPORTS / "Business_Insights.md")
    write_recommendations(M, T, REPORTS / "Recommendations.md")
    keep = {k: v for k, v in M.items()}
    keep["yearly"] = {int(k): {c: float(val) for c, val in row.items()} for k, row in T["yearly"].iterrows()}
    keep["category"] = {k: {c: float(val) for c, val in row.items()} for k, row in T["category"].iterrows()}
    keep["region"] = {k: {c: float(val) for c, val in row.items()} for k, row in T["region"].iterrows()}
    keep["segment"] = {k: {c: float(val) for c, val in row.items()} for k, row in T["segment"].iterrows()}
    keep["scenario"] = T["scenario"].to_dict(orient="records")
    (REPORTS / "metrics_summary.json").write_text(json.dumps(keep, indent=2, default=to_jsonable), encoding="utf-8")
    print("Wrote reports/Business_Insights.md, reports/Recommendations.md, reports/metrics_summary.json")


if __name__ == "__main__":
    main()
