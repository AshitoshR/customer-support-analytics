
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PRIORITY_ORDER = ["low", "medium", "high", "urgent"]
CLOSED_STATUSES = {"resolved", "closed_no_action"}
OPEN_STATUSES = {"open", "in_progress", "on_hold"}

SLA_HOURS = {
    ("urgent", "platinum"): 2, ("urgent", "gold"): 4, ("urgent", "standard"): 8,
    ("high", "platinum"): 8, ("high", "gold"): 12, ("high", "standard"): 24,
    ("medium", "platinum"): 12, ("medium", "gold"): 24, ("medium", "standard"): 48,
    ("low", "platinum"): 24, ("low", "gold"): 48, ("low", "standard"): 72,
}


def clean(df):
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    for col in ["status", "priority", "sla_plan", "issue_type", "product_area",
                "channel", "customer_segment", "region", "platform"]:
        df[col] = df[col].astype(str).str.strip().str.lower()
    df["resolution_time_hours"] = pd.to_numeric(df["resolution_time_hours"], errors="coerce")
    df["csat_score"] = pd.to_numeric(df["csat_score"], errors="coerce")
    df["reopened"] = pd.to_numeric(df["reopened"], errors="coerce").fillna(0).astype(int)

    df["is_resolved"] = df["status"].eq("resolved")
    df["is_closed"] = df["status"].isin(CLOSED_STATUSES)
    df["is_open"] = df["status"].isin(OPEN_STATUSES)

    df["resolved_at"] = df["created_at"] + pd.to_timedelta(df["resolution_time_hours"], unit="h")
    df.loc[~df["is_closed"], "resolved_at"] = pd.NaT

    df["sla_hours"] = [
        SLA_HOURS.get((p, s), 48)
        for p, s in zip(df["priority"], df["sla_plan"])
    ]
    snapshot = df["created_at"].max()
    df["age_hours"] = (snapshot - df["created_at"]).dt.total_seconds() / 3600
    df["sla_breached"] = np.where(
        df["is_closed"] & df["resolution_time_hours"].notna(),
        df["resolution_time_hours"] > df["sla_hours"],
        df["age_hours"] > df["sla_hours"],
    )
    df["first_month"] = df["created_at"].dt.to_period("M").astype(str)
    return df


def category_summary(df):
    out = df.groupby("issue_type").agg(
        tickets=("ticket_id", "count"),
        avg_resolution_hours=("resolution_time_hours", "mean"),
        median_resolution_hours=("resolution_time_hours", "median"),
        p90_resolution_hours=("resolution_time_hours", lambda x: x.quantile(0.90)),
        open_tickets=("is_open", "sum"),
        sla_breach_pct=("sla_breached", "mean"),
        avg_csat=("csat_score", "mean"),
        reopen_pct=("reopened", "mean"),
    ).reset_index()
    out["sla_breach_pct"] *= 100
    out["reopen_pct"] *= 100
    return out.sort_values("tickets", ascending=False)


def channel_summary(df):
    out = df.groupby("channel").agg(
        tickets=("ticket_id", "count"),
        avg_resolution_hours=("resolution_time_hours", "mean"),
        sla_breach_pct=("sla_breached", "mean"),
        avg_csat=("csat_score", "mean"),
    ).reset_index()
    out["sla_breach_pct"] *= 100
    return out.sort_values("tickets", ascending=False)


def backlog_trend(df):
    opened = df.set_index("created_at").resample("W-MON").size().rename("opened")
    resolved = df.dropna(subset=["resolved_at"]).set_index("resolved_at").resample("W-MON").size().rename("resolved")
    out = pd.concat([opened, resolved], axis=1).fillna(0).reset_index()
    out.columns = ["week", "opened", "resolved"]
    out["net_change"] = out["opened"] - out["resolved"]
    out["cumulative_backlog"] = out["net_change"].cumsum()
    return out


def status_summary(df):
    out = df.groupby("status").agg(tickets=("ticket_id", "count")).reset_index()
    out["share_pct"] = out["tickets"] / len(df) * 100
    return out.sort_values("tickets", ascending=False)


def sla_summary(df):
    out = df.groupby(["issue_type", "priority"]).agg(
        tickets=("ticket_id", "count"),
        sla_breach_pct=("sla_breached", "mean"),
        avg_resolution_hours=("resolution_time_hours", "mean"),
    ).reset_index()
    out["sla_breach_pct"] *= 100
    return out.sort_values(["sla_breach_pct", "tickets"], ascending=False)


def customer_table(df):
    cust = df.groupby("customer_id").agg(
        tickets=("ticket_id", "count"),
        open_tickets=("is_open", "sum"),
        sla_breaches=("sla_breached", "sum"),
        reopened=("reopened", "sum"),
        avg_csat=("csat_score", "mean"),
        first_ticket=("created_at", "min"),
        last_ticket=("created_at", "max"),
    ).reset_index()
    cust["is_repeat"] = cust["tickets"] >= 2
    cust["first_month"] = cust["first_ticket"].dt.to_period("M").astype(str)

    second = df.groupby("customer_id")["created_at"].apply(
        lambda s: s.sort_values().iloc[1] if len(s) > 1 else pd.NaT
    ).rename("second_ticket").reset_index()
    cust = cust.merge(second, on="customer_id", how="left")
    cust["repeat_within_90d"] = (
        cust["second_ticket"].notna()
        & ((cust["second_ticket"] - cust["first_ticket"]).dt.total_seconds() / 86400 <= 90)
    )
    return cust.sort_values(["tickets", "sla_breaches"], ascending=False)


def cohort_view(cust):
    total = len(cust)
    repeat = int(cust["is_repeat"].sum())
    within_90 = int(cust["repeat_within_90d"].sum())
    overall = pd.DataFrame({
        "metric": ["customers", "repeat_customers", "repeat_rate_pct",
                   "repeat_within_90d", "repeat_within_90d_pct",
                   "avg_tickets_per_customer"],
        "value": [total, repeat, repeat / total * 100 if total else 0,
                  within_90, within_90 / total * 100 if total else 0,
                  cust["tickets"].mean()],
    })
    by_month = cust.groupby("first_month").agg(
        customers=("customer_id", "count"),
        repeat_customers=("is_repeat", "sum"),
        repeat_within_90d=("repeat_within_90d", "sum"),
        avg_tickets=("tickets", "mean"),
    ).reset_index()
    by_month["repeat_rate_pct"] = by_month["repeat_customers"] / by_month["customers"] * 100
    by_month["repeat_90d_pct"] = by_month["repeat_within_90d"] / by_month["customers"] * 100
    return overall, by_month


def root_cause(df):
    out = df.groupby(["issue_type", "product_area"]).agg(
        tickets=("ticket_id", "count"),
        avg_resolution_hours=("resolution_time_hours", "mean"),
        sla_breach_pct=("sla_breached", "mean"),
        open_tickets=("is_open", "sum"),
        reopen_pct=("reopened", "mean"),
        avg_csat=("csat_score", "mean"),
    ).reset_index()
    out["sla_breach_pct"] *= 100
    out["reopen_pct"] *= 100
    return out.sort_values(["sla_breach_pct", "tickets"], ascending=False)


def save_charts(tables, charts_dir):
    cat = tables["category_summary"].sort_values("tickets")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(cat["issue_type"], cat["tickets"], color="#3b82f6")
    ax.set_title("Ticket Volume by Issue Type")
    ax.set_xlabel("Tickets")
    fig.tight_layout()
    fig.savefig(charts_dir / "ticket_volume_by_category.png", dpi=160)
    plt.close(fig)

    cat2 = tables["category_summary"].sort_values("avg_resolution_hours")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(cat2["issue_type"], cat2["avg_resolution_hours"], color="#f59e0b")
    ax.set_title("Average Resolution Time by Issue Type")
    ax.set_xlabel("Hours")
    fig.tight_layout()
    fig.savefig(charts_dir / "avg_resolution_by_category.png", dpi=160)
    plt.close(fig)

    trend = tables["backlog_trend"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(trend["week"], trend["cumulative_backlog"], color="#ef4444", linewidth=2)
    ax.set_title("Cumulative Support Backlog Trend")
    ax.set_xlabel("Week")
    ax.set_ylabel("Cumulative net backlog")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(charts_dir / "backlog_trend.png", dpi=160)
    plt.close(fig)

    heat = tables["sla_summary"].pivot(index="issue_type", columns="priority", values="sla_breach_pct")
    heat = heat.reindex(columns=[p for p in PRIORITY_ORDER if p in heat.columns])
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(heat.fillna(0).values, aspect="auto", cmap="Reds")
    ax.set_xticks(range(len(heat.columns)), heat.columns)
    ax.set_yticks(range(len(heat.index)), heat.index)
    ax.set_title("SLA Breach Rate by Issue Type and Priority")
    fig.colorbar(im, ax=ax, label="Breach %")
    fig.tight_layout()
    fig.savefig(charts_dir / "sla_breach_heatmap.png", dpi=160)
    plt.close(fig)


def write_excel(df, tables, path):
    cohort = tables["cohort_view"]
    summary = pd.DataFrame({
        "Metric": ["Total tickets", "Resolved tickets", "Closed without action",
                   "Open backlog", "SLA breach rate %", "Reopen rate %",
                   "Repeat customer rate %", "Repeat within 90 days %", "Average CSAT"],
        "Value": [
            len(df),
            int(df["is_resolved"].sum()),
            int(df["status"].eq("closed_no_action").sum()),
            int(df["is_open"].sum()),
            round(df["sla_breached"].mean() * 100, 2),
            round(df["reopened"].mean() * 100, 2),
            round(cohort.loc[cohort["metric"] == "repeat_rate_pct", "value"].iloc[0], 2),
            round(cohort.loc[cohort["metric"] == "repeat_within_90d_pct", "value"].iloc[0], 2),
            round(df["csat_score"].mean(), 2),
        ],
    })
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Summary", index=False)
        tables["status_summary"].to_excel(writer, sheet_name="Status Mix", index=False)
        tables["category_summary"].to_excel(writer, sheet_name="Category Summary", index=False)
        tables["channel_summary"].to_excel(writer, sheet_name="Channel Summary", index=False)
        tables["backlog_trend"].to_excel(writer, sheet_name="Weekly Backlog", index=False)
        tables["sla_summary"].to_excel(writer, sheet_name="SLA Summary", index=False)
        tables["repeat_customers"].head(1000).to_excel(writer, sheet_name="Repeat Customers", index=False)
        tables["cohort_by_month"].to_excel(writer, sheet_name="Repeat Cohort", index=False)
        tables["root_cause"].to_excel(writer, sheet_name="Root Cause", index=False)
        for sheet in writer.sheets.values():
            for column_cells in sheet.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in column_cells) + 2
                sheet.column_dimensions[column_cells[0].column_letter].width = min(width, 40)

DIR = Path(__file__).resolve().parent.parent
DATA_FILE = DIR / "data"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default = str(DATA_FILE / "raw" / "synthetic_it_support_ticket.csv") )
    parser.add_argument("--output", default= str(DIR / "outputs") )
    args = parser.parse_args()
    out = Path(args.output)
    (out / "tables").mkdir(parents=True, exist_ok=True)
    (out / "charts").mkdir(parents=True, exist_ok=True)

    df = clean(pd.read_csv(args.input))
    repeat_customers = customer_table(df)
    cohort, cohort_by_month = cohort_view(repeat_customers)

    tables = {
        "status_summary": status_summary(df),
        "category_summary": category_summary(df),
        "channel_summary": channel_summary(df),
        "backlog_trend": backlog_trend(df),
        "sla_summary": sla_summary(df),
        "repeat_customers": repeat_customers,
        "cohort_view": cohort,
        "cohort_by_month": cohort_by_month,
        "root_cause": root_cause(df),
    }

    for name, table in tables.items():
        table.to_csv(out / "tables" / f"{name}.csv", index=False)

    save_charts(tables, out / "charts")
    write_excel(df, tables, out / "support_ops_dashboard.xlsx")
    print(f"Analysis complete: {out / 'support_ops_dashboard.xlsx'}" )


if __name__ == "__main__":
    main()
