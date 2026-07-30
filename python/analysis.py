"""
analysis.py
-----------
Core analytics for the UPI Payments Analytics project.
Reads data/upi_transactions.csv, computes KPIs, and saves chart images +
summary CSVs (for Power BI / reporting) into the outputs/ folder.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_PATH = "../data/upi_transactions.csv"
OUT_DIR = "../outputs"

plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3


def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    df["date"] = df["timestamp"].dt.date
    df["month"] = df["timestamp"].dt.to_period("M").astype(str)
    df["day_of_week"] = df["timestamp"].dt.day_name()
    return df


def success_rate_overview(df):
    print("\n=== 1. TRANSACTION SUCCESS RATE ===")
    counts = df["status"].value_counts()
    pct = (counts / len(df) * 100).round(2)
    summary = pd.DataFrame({"count": counts, "pct": pct})
    print(summary)

    overall_success = (df["status"] == "SUCCESS").mean() * 100
    print(f"\nOverall success rate: {overall_success:.2f}%")

    fig, ax = plt.subplots()
    colors = {"SUCCESS": "#1DB954", "FAILED": "#E63946", "PENDING": "#F4A261"}
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
           colors=[colors.get(s, "#999") for s in counts.index], startangle=90)
    ax.set_title("Transaction Status Distribution")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/01_success_rate_pie.png", dpi=150)
    plt.close()

    summary.to_csv(f"{OUT_DIR}/summary_status_overview.csv")
    return summary


def peak_hours(df):
    print("\n=== 2. PEAK TRANSACTION HOURS ===")
    by_hour = df.groupby("hour").agg(
        txn_count=("transaction_id", "count"),
        success_rate=("status", lambda s: (s == "SUCCESS").mean() * 100),
        avg_amount=("amount_inr", "mean")
    ).round(2)
    print(by_hour.sort_values("txn_count", ascending=False).head(10))

    fig, ax1 = plt.subplots()
    ax1.bar(by_hour.index, by_hour["txn_count"], color="#4361EE", alpha=0.85, label="Volume")
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Transaction Volume", color="#4361EE")
    ax1.set_title("Transaction Volume & Success Rate by Hour of Day")

    ax2 = ax1.twinx()
    ax2.plot(by_hour.index, by_hour["success_rate"], color="#E63946", marker="o", label="Success Rate %")
    ax2.set_ylabel("Success Rate (%)", color="#E63946")
    ax2.set_ylim(80, 100)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/02_peak_hours.png", dpi=150)
    plt.close()

    by_hour.to_csv(f"{OUT_DIR}/summary_by_hour.csv")
    return by_hour


def failed_transactions(df):
    print("\n=== 3. FAILED TRANSACTIONS BREAKDOWN ===")
    failed = df[df["status"] == "FAILED"]
    reasons = failed["failure_reason"].value_counts()
    print(reasons)

    fig, ax = plt.subplots()
    reasons.sort_values().plot(kind="barh", ax=ax, color="#E63946")
    ax.set_title("Failed Transactions by Reason")
    ax.set_xlabel("Count")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/03_failure_reasons.png", dpi=150)
    plt.close()

    # daily failure rate trend
    daily = df.groupby("date").agg(
        total=("transaction_id", "count"),
        failed=("status", lambda s: (s == "FAILED").sum())
    )
    daily["failure_rate_pct"] = (daily["failed"] / daily["total"] * 100).round(2)

    fig, ax = plt.subplots()
    ax.plot(pd.to_datetime(daily.index), daily["failure_rate_pct"], color="#E63946", linewidth=1)
    ax.set_title("Daily Failure Rate Trend (2025)")
    ax.set_ylabel("Failure Rate (%)")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/04_daily_failure_trend.png", dpi=150)
    plt.close()

    reasons.to_csv(f"{OUT_DIR}/summary_failure_reasons.csv")
    return reasons


def bank_performance(df):
    print("\n=== 4. BANK-WISE PERFORMANCE ===")
    by_bank = df.groupby("sender_bank").agg(
        total_txns=("transaction_id", "count"),
        success_rate=("status", lambda s: (s == "SUCCESS").mean() * 100),
        avg_response_ms=("response_time_ms", "mean"),
        total_value=("amount_inr", "sum")
    ).round(2).sort_values("success_rate", ascending=False)
    print(by_bank)

    fig, ax = plt.subplots(figsize=(11, 6))
    by_bank["success_rate"].sort_values().plot(kind="barh", ax=ax, color="#2A9D8F")
    ax.set_title("Success Rate by Sending Bank")
    ax.set_xlabel("Success Rate (%)")
    ax.set_xlim(80, 100)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/05_bank_performance.png", dpi=150)
    plt.close()

    by_bank.to_csv(f"{OUT_DIR}/summary_bank_performance.csv")
    return by_bank


def state_adoption(df):
    print("\n=== 5. STATE-WISE ADOPTION ===")
    by_state = df.groupby("state").agg(
        txn_count=("transaction_id", "count"),
        total_value=("amount_inr", "sum"),
        success_rate=("status", lambda s: (s == "SUCCESS").mean() * 100)
    ).round(2).sort_values("txn_count", ascending=False)
    print(by_state.head(10))

    fig, ax = plt.subplots(figsize=(11, 7))
    by_state["txn_count"].sort_values().plot(kind="barh", ax=ax, color="#9B5DE5")
    ax.set_title("Transaction Volume by State")
    ax.set_xlabel("Transaction Count")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/06_state_adoption.png", dpi=150)
    plt.close()

    by_state.to_csv(f"{OUT_DIR}/summary_state_adoption.csv")
    return by_state


def payment_trends(df):
    print("\n=== 6. PAYMENT TRENDS ===")

    # Monthly trend
    monthly = df.groupby("month").agg(
        txn_count=("transaction_id", "count"),
        total_value=("amount_inr", "sum")
    ).round(2)
    print(monthly)

    fig, ax1 = plt.subplots()
    ax1.plot(monthly.index, monthly["txn_count"], marker="o", color="#4361EE", label="Volume")
    ax1.set_ylabel("Transaction Volume", color="#4361EE")
    ax1.set_title("Monthly Transaction Volume Trend (2025)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/07_monthly_trend.png", dpi=150)
    plt.close()

    # PSP market share
    psp_share = df["psp_app"].value_counts(normalize=True).mul(100).round(2)
    fig, ax = plt.subplots()
    psp_share.plot(kind="bar", ax=ax, color="#F4A261")
    ax.set_title("PSP App Market Share (%)")
    ax.set_ylabel("Market Share (%)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/08_psp_market_share.png", dpi=150)
    plt.close()

    # P2P vs P2M
    type_split = df["transaction_type"].value_counts()

    # Day of week pattern
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_dow = df.groupby("day_of_week")["transaction_id"].count().reindex(dow_order)
    fig, ax = plt.subplots()
    by_dow.plot(kind="bar", ax=ax, color="#2A9D8F")
    ax.set_title("Transaction Volume by Day of Week")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/09_day_of_week.png", dpi=150)
    plt.close()

    monthly.to_csv(f"{OUT_DIR}/summary_monthly_trend.csv")
    psp_share.to_csv(f"{OUT_DIR}/summary_psp_market_share.csv")
    type_split.to_csv(f"{OUT_DIR}/summary_txn_type_split.csv")

    return monthly, psp_share, type_split


def write_kpi_headline(df):
    kpis = {
        "total_transactions": len(df),
        "total_value_inr": round(df["amount_inr"].sum(), 2),
        "overall_success_rate_pct": round((df["status"] == "SUCCESS").mean() * 100, 2),
        "overall_failure_rate_pct": round((df["status"] == "FAILED").mean() * 100, 2),
        "avg_ticket_size_inr": round(df["amount_inr"].mean(), 2),
        "peak_hour": int(df["hour"].value_counts().idxmax()),
        "top_state": df["state"].value_counts().idxmax(),
        "top_bank": df["sender_bank"].value_counts().idxmax(),
        "top_psp_app": df["psp_app"].value_counts().idxmax(),
        "avg_response_time_ms": round(df["response_time_ms"].mean(), 0),
    }
    kpi_df = pd.DataFrame(list(kpis.items()), columns=["kpi", "value"])
    kpi_df.to_csv(f"{OUT_DIR}/summary_kpi_headline.csv", index=False)
    print("\n=== HEADLINE KPIs ===")
    print(kpi_df.to_string(index=False))
    return kpi_df


def main():
    df = load_data()
    print(f"Loaded {len(df):,} transactions spanning "
          f"{df['timestamp'].min()} to {df['timestamp'].max()}")

    success_rate_overview(df)
    peak_hours(df)
    failed_transactions(df)
    bank_performance(df)
    state_adoption(df)
    payment_trends(df)
    write_kpi_headline(df)

    print(f"\nAll charts & summary CSVs saved to {OUT_DIR}/")


if __name__ == "__main__":
    main()
