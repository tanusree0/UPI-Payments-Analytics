# 💳 UPI Payments Analytics

An end-to-end analytics project on synthetic UPI (Unified Payments
Interface) transaction data — covering data generation, SQL analysis,
Python EDA/visualization, and a Power BI dashboard blueprint.

## 📁 Project Structure
```
upi_payments_analytics/
├── data/
│   └── upi_transactions.csv          # 25,000 synthetic UPI transactions
├── sql/
│   └── analysis_queries.sql          # Schema + all analysis queries
├── python/
│   ├── generate_data.py              # Synthetic dataset generator
│   └── analysis.py                   # EDA, KPIs, chart generation
├── outputs/
│   ├── *.png                         # 9 charts
│   └── summary_*.csv                 # Pre-aggregated tables for BI/reporting
├── powerbi/
│   └── PowerBI_Setup_Guide.md        # DAX measures + dashboard layout
└── README.md
```

## 🎯 Objective
Simulate a real-world National Payments Corporation of India (NPCI) /
bank-side analytics workflow to answer:
- What's the overall transaction success rate?
- When do transactions peak during the day?
- Why do transactions fail, and how often?
- Which banks perform best/worst?
- Which states have the highest UPI adoption?
- What are the broader payment trends (P2P vs P2M, PSP app share, seasonality)?

## 🛠️ Tech Stack
| Layer | Tool |
|---|---|
| Data storage / querying | SQL (MySQL/PostgreSQL syntax) |
| Data generation & analysis | Python (pandas, matplotlib) |
| Dashboarding | Power BI |

## 📊 Dataset
`data/upi_transactions.csv` — 25,000 rows, Jan–Dec 2025, with columns:

| Column | Description |
|---|---|
| `transaction_id` | Unique transaction ID |
| `timestamp` | Date & time of transaction |
| `sender_bank` / `receiver_bank` | Bank names (12 major Indian banks) |
| `psp_app` | PhonePe, Google Pay, Paytm, BHIM, Amazon Pay, WhatsApp Pay |
| `transaction_type` | P2P or P2M |
| `merchant_category` | Grocery, Food & Dining, Recharge, E-commerce, etc. |
| `state` | Indian state |
| `amount_inr` | Transaction amount (₹) |
| `status` | SUCCESS / FAILED / PENDING |
| `failure_reason` | Reason (only populated when FAILED) |
| `response_time_ms` | Bank/NPCI switch response time |

The data is synthetically generated with realistic weighting (bank
market share, PSP app share, state population/usage skew, hourly
congestion patterns, and bank-specific failure tendencies) so the
analysis produces plausible, presentable insights — regenerate anytime
with `python/generate_data.py`.

## ▶️ How to Run

```bash
cd python
pip install pandas matplotlib

# 1. (Re)generate the dataset
python generate_data.py

# 2. Run the full analysis — prints KPIs, saves charts + summary CSVs
python analysis.py
```

For SQL: load `data/upi_transactions.csv` into MySQL/PostgreSQL using
the schema at the top of `sql/analysis_queries.sql`, then run the
queries individually.

For Power BI: follow `powerbi/PowerBI_Setup_Guide.md`.

## 📈 Key Findings (from the generated sample)
- **Overall success rate: ~95.1%** (4.1% failed, 0.8% pending)
- **Peak hour: 8–9 PM**, which also shows a dip in success rate
  (~91–93%) — consistent with real-world evening congestion on
  bank servers
- **Top failure reasons:** Insufficient Balance, Bank Server Down,
  Incorrect UPI PIN
- **Best-performing bank:** Union Bank of India (~96.5% success);
  **lowest:** Punjab National Bank (~93.0%)
- **Highest adoption states:** Maharashtra, Uttar Pradesh, Tamil Nadu,
  Karnataka
- **PhonePe and Google Pay** dominate PSP market share (~42% / ~35%)
- Transaction volume is fairly stable month-to-month with mild
  seasonal upticks (e.g., festive months)

## 📌 Notes
- All data is **synthetic** — generated for learning/portfolio
  purposes and not sourced from any real NPCI/bank system.
- Numbers are randomized with a fixed seed (`random.seed(42)`) so
  results are reproducible.
- Feel free to swap in a real UPI dataset (e.g., from Kaggle) with
  the same column structure — every SQL query, Python script, and
  Power BI measure will work unchanged.
