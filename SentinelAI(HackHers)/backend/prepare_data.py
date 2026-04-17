# ============================================
# Create AML Master Clean Dataset
# ============================================

import pandas as pd
import numpy as np


# --------------------------------------------
# 1. Load CSV Files (from data folder)
# --------------------------------------------

kyc = pd.read_csv("data/customers_kyc.csv")

# Use sar_big as main transaction dataset
sar_data = pd.read_csv("data/sar_big.csv")


print("Loaded:")
print("KYC:", kyc.shape)
print("SAR Data:", sar_data.shape)


# --------------------------------------------
# 2. Clean Function
# --------------------------------------------

def clean(df):

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove fully empty rows
    df = df.dropna(how="all")

    # Fill numeric missing values
    num_cols = df.select_dtypes(include=np.number).columns

    for col in num_cols:
        df[col] = df[col].fillna(df[col].median())

    # Fill text missing values
    cat_cols = df.select_dtypes(include="object").columns

    for col in cat_cols:
        df[col] = df[col].fillna("Unknown")

    return df


# Clean both datasets
kyc = clean(kyc)
sar_data = clean(sar_data)


# --------------------------------------------
# 3. Add Synthetic Time (if missing)
# --------------------------------------------

if "time" not in sar_data.columns:

    sar_data["time"] = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        np.random.randint(0, 90 * 24 * 60, size=len(sar_data)),
        unit="m"
    )


# --------------------------------------------
# 4. Add New KYC Features
# --------------------------------------------

# Age groups
kyc["age_group"] = pd.cut(
    kyc["age"],
    bins=[18, 30, 45, 60, 90],
    labels=["Young", "Mid", "Senior", "Old"]
)

# KYC risk flag
kyc["kyc_risk"] = (
    (kyc["kyc_status"] != "Verified") |
    (kyc["risk_profile"] == "High")
).astype(int)


# --------------------------------------------
# 5. Add Transaction Features
# --------------------------------------------

# High amount risk
sar_data["high_amount_flag"] = (
    sar_data["amount"] > sar_data["salary"] * 3
).astype(int)

# Velocity score
sar_data["velocity_score"] = np.log1p(sar_data["txn_freq"])

# Geo + Crypto combined risk
sar_data["geo_crypto_risk"] = (
    sar_data["foreign_txn"] * sar_data["crypto_ratio"]
)


# --------------------------------------------
# 6. Merge SAR + KYC (Main Merge)
# --------------------------------------------

final = pd.merge(
    sar_data,
    kyc,
    on="customer_id",
    how="left"
)


print("Final dataset:", final.shape)


# --------------------------------------------
# 7. Save Master File
# --------------------------------------------

final.to_csv("data/aml_master_clean.csv", index=False)

print("Saved: data/aml_master_clean.csv")
print(final.head())
