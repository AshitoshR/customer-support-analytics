import pandas as pd
import numpy as np
import argparse
from pathlib import Path

SLA_HOURS = {
    ("urgent", "platinum"): 2, ("urgent", "gold"): 4, ("urgent", "standard"): 8,
    ("high", "platinum"): 8, ("high", "gold"): 12, ("high", "standard"): 24,
    ("medium", "platinum"): 12, ("medium", "gold"): 24, ("medium", "standard"): 48,
    ("low", "platinum"): 24, ("low", "gold"): 48, ("low", "standard"): 72,
}

KEEP = [
    "ticket_id", "created_at", "customer_id", "customer_segment", "channel",
    "product_area", "issue_type", "priority", "status", "sla_plan",
    "resolution_time_hours", "reopened", "customer_sentiment", "csat_score",
    "has_attachment", "platform", "region", "resolved_at", "sla_breached"
]

def build_model(path):
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.loc[:, ~df.columns.str.startswith("unnamed")]
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    for col in ["status", "priority", "sla_plan", "issue_type", "product_area",
                "channel", "customer_segment", "region", "platform"]:
        df[col] = df[col].astype(str).str.strip().str.lower()
    df["resolution_time_hours"] = pd.to_numeric(df["resolution_time_hours"], errors="coerce")
    df["csat_score"] = pd.to_numeric(df["csat_score"], errors="coerce")
    df["reopened"] = pd.to_numeric(df["reopened"], errors="coerce").fillna(0).astype(int)

    df["has_attachment"] = pd.to_numeric(df["has_attachment"], errors="coerce").fillna(0).astype(int)
    df["is_closed"] = df["status"].isin({"resolved", "closed_no_action"})
    df["resolved_at"] = df["created_at"] + pd.to_timedelta(df["resolution_time_hours"], unit="h")
    df.loc[~df["is_closed"], "resolved_at"] = pd.NaT
    df["sla_hours"] = [SLA_HOURS.get((p, s), 48) for p, s in zip(df["priority"], df["sla_plan"])]
    snapshot = df["created_at"].max()
    df["age_hours"] = (snapshot - df["created_at"]).dt.total_seconds() / 3600
    df["sla_breached"] = np.where(
        df["is_closed"] & df["resolution_time_hours"].notna(),
        df["resolution_time_hours"] > df["sla_hours"],
        df["age_hours"] > df["sla_hours"],
    ).astype(int)

    for col in ["created_at", "resolved_at"]:
        df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    return df[KEEP]

DIR = Path(__file__).resolve().parent.parent
DATA_FILE = DIR / "data"
INPUT = DATA_FILE / "raw" / "synthetic_it_support_ticket.csv"
OUTPUT = DATA_FILE / "processed" / "support_tickets_model.csv"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default = str(INPUT) )
    parser.add_argument("--output", default = str(OUTPUT) )
    args = parser.parse_args()
    input_file = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents = True, exist_ok = True)
    df = build_model(input_file)
    df.to_csv(out, index = False)
    print(f"Wrote {len(df):,} rows and {len(df.columns)} columns to {out}")

if __name__ == "__main__":
    main()