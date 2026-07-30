"""
generate_data.py
----------------
Generates a realistic synthetic dataset of UPI (Unified Payments Interface)
transactions for the UPI Payments Analytics project.

Output: ../data/upi_transactions.csv
"""

import csv
import random
import uuid
from datetime import datetime, timedelta

random.seed(42)

N_ROWS = 25000

# ---------------------------------------------------------------
# Reference lists (representative, not exhaustive)
# ---------------------------------------------------------------
BANKS = [
    "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank",
    "Punjab National Bank", "Bank of Baroda", "Kotak Mahindra Bank",
    "Canara Bank", "Union Bank of India", "IDFC First Bank", "Yes Bank",
    "IndusInd Bank"
]

# Rough weight so SBI/HDFC/ICICI dominate volume, like real UPI usage
BANK_WEIGHTS = [22, 16, 14, 10, 8, 7, 6, 5, 4, 3, 3, 2]

PSP_APPS = ["PhonePe", "Google Pay", "Paytm", "BHIM", "Amazon Pay", "WhatsApp Pay"]
PSP_WEIGHTS = [42, 35, 14, 4, 3, 2]

STATES = [
    "Maharashtra", "Uttar Pradesh", "Karnataka", "Tamil Nadu", "Gujarat",
    "West Bengal", "Rajasthan", "Telangana", "Madhya Pradesh", "Delhi",
    "Andhra Pradesh", "Bihar", "Kerala", "Punjab", "Haryana",
    "Odisha", "Assam", "Tripura", "Jharkhand", "Chhattisgarh"
]
STATE_WEIGHTS = [14, 11, 9, 9, 8, 7, 6, 6, 5, 5, 4, 4, 3, 2, 2, 1.5, 1, 0.7, 1, 1]

TXN_TYPES = ["P2P", "P2M"]
TXN_TYPE_WEIGHTS = [55, 45]

MERCHANT_CATS = [
    "Grocery", "Food & Dining", "Recharge & Bills", "E-commerce",
    "Fuel", "Travel", "Entertainment", "Healthcare", "Education", "P2P Transfer"
]

FAILURE_REASONS = [
    "Insufficient Balance", "Bank Server Down", "Incorrect UPI PIN",
    "Transaction Timeout", "Daily Limit Exceeded", "Invalid VPA",
    "PSP Technical Error", "NPCI Switch Error"
]

def weighted_choice(options, weights):
    return random.choices(options, weights=weights, k=1)[0]

def random_timestamp(start, end):
    """Bias transaction volume toward realistic peak hours: 10-12, 14-15, 19-22"""
    hour_weights = {
        0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 4, 7: 8, 8: 12,
        9: 16, 10: 20, 11: 20, 12: 16, 13: 14, 14: 18, 15: 18,
        16: 14, 17: 14, 18: 18, 19: 24, 20: 26, 21: 22, 22: 14, 23: 6
    }
    hours = list(hour_weights.keys())
    weights = list(hour_weights.values())
    hour = weighted_choice(hours, weights)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)

    delta_days = (end - start).days
    day_offset = random.randint(0, delta_days)
    d = start + timedelta(days=day_offset)
    return d.replace(hour=hour, minute=minute, second=second)

def generate_row():
    sender_bank = weighted_choice(BANKS, BANK_WEIGHTS)
    receiver_bank = weighted_choice(BANKS, BANK_WEIGHTS)
    psp = weighted_choice(PSP_APPS, PSP_WEIGHTS)
    state = weighted_choice(STATES, STATE_WEIGHTS)
    txn_type = weighted_choice(TXN_TYPES, TXN_TYPE_WEIGHTS)
    merchant_cat = "P2P Transfer" if txn_type == "P2P" else random.choice(
        [c for c in MERCHANT_CATS if c != "P2P Transfer"]
    )

    ts = random_timestamp(datetime(2025, 1, 1), datetime(2025, 12, 31))

    # amount distribution: mostly small, some large (log-normal-ish)
    amount = round(random.choices(
        [random.uniform(10, 500), random.uniform(500, 2000),
         random.uniform(2000, 10000), random.uniform(10000, 100000)],
        weights=[50, 30, 15, 5], k=1
    )[0], 2)

    # success probability varies slightly by bank & hour to create realistic patterns
    base_success_rate = 0.965
    bank_penalty = {"Punjab National Bank": 0.02, "Bank of Baroda": 0.015,
                    "Yes Bank": 0.025, "IDFC First Bank": 0.01}.get(sender_bank, 0)
    hour_penalty = 0.03 if ts.hour in (19, 20, 21) else 0  # peak hour congestion
    success_prob = max(0.80, base_success_rate - bank_penalty - hour_penalty)

    status = "SUCCESS" if random.random() < success_prob else random.choices(
        ["FAILED", "PENDING"], weights=[85, 15], k=1
    )[0]

    failure_reason = weighted_choice(FAILURE_REASONS, [20, 15, 15, 15, 10, 10, 10, 5]) \
        if status == "FAILED" else ""

    response_time_ms = random.randint(300, 2500) if status != "PENDING" else random.randint(3000, 8000)

    return {
        "transaction_id": str(uuid.uuid4())[:12].upper(),
        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
        "sender_bank": sender_bank,
        "receiver_bank": receiver_bank,
        "psp_app": psp,
        "transaction_type": txn_type,
        "merchant_category": merchant_cat,
        "state": state,
        "amount_inr": amount,
        "status": status,
        "failure_reason": failure_reason,
        "response_time_ms": response_time_ms,
    }

def main():
    rows = [generate_row() for _ in range(N_ROWS)]
    rows.sort(key=lambda r: r["timestamp"])

    out_path = "../data/upi_transactions.csv"
    fieldnames = list(rows[0].keys())
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} rows -> {out_path}")

if __name__ == "__main__":
    main()
