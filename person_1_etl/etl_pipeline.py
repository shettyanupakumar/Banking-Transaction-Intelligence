
import pandas as pd
import numpy as np
from pathlib import Path

# Step 1: Define project folders
BASE_DIR = Path(__file__).resolve().parent.parent

DATA = BASE_DIR / "data"
OUTPUT = BASE_DIR / "output"

# Step 2: Create output folder
OUTPUT.mkdir(exist_ok=True)

# Step 3: Import four CSV datasets
customers = pd.read_csv(DATA / "customers.csv")
accounts = pd.read_csv(DATA / "accounts.csv")
branches = pd.read_csv(DATA / "branches.csv")
transactions = pd.read_csv(DATA / "transactions.csv")

# Step 4: Display successful import
print("All datasets imported successfully!")

print("Customers:", customers.shape)
print("Accounts:", accounts.shape)
print("Branches:", branches.shape)
print("Transactions:", transactions.shape)


# STEP 5: DATA EXPLORATION

datasets = {
    "Customers": customers,
    "Accounts": accounts,
    "Branches": branches,
    "Transactions": transactions
}

for name, df in datasets.items():

    print("\n================================")
    print("DATASET:", name)
    print("================================")

    # Total rows and columns
    print("Shape:", df.shape)

    # Column names
    print("\nColumns:")
    print(df.columns.tolist())

    # Data types
    print("\nData Types:")
    print(df.dtypes)

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate rows
    print("\nDuplicate Rows:", df.duplicated().sum())

    # First five records
    print("\nFirst Five Records:")
    print(df.head())

# STEP 6: DATA CLEANING

# Create a copy of transaction dataset
transactions_clean = transactions.copy()

# 1. Remove extra spaces
for col in transactions_clean.select_dtypes(include="object").columns:
    transactions_clean[col] = transactions_clean[col].str.strip()

# 2. Standardise transaction type
transactions_clean["transaction_type"] = (
    transactions_clean["transaction_type"].str.title()
)

# 3. Standardise transaction status
transactions_clean["transaction_status"] = (
    transactions_clean["transaction_status"].str.title()
)

# 4. Standardise transaction mode
transactions_clean["transaction_mode"] = (
    transactions_clean["transaction_mode"].str.upper()
)

# 5. Convert transaction amount into numeric
transactions_clean["transaction_amount"] = pd.to_numeric(
    transactions_clean["transaction_amount"],
    errors="coerce"
)

# 6. Standardise transaction date
transactions_clean["transaction_date"] = pd.to_datetime(
    transactions_clean["transaction_date"],
    errors="coerce",
    format="mixed"
)

# 7. Standardise transaction time
parsed_time = pd.to_datetime(
    transactions_clean["transaction_time"],
    errors="coerce",
    format="mixed"
)

transactions_clean["transaction_time"] = parsed_time.dt.strftime("%H:%M:%S")

# 8. Create combined transaction timestamp
transactions_clean["transaction_timestamp"] = pd.to_datetime(
    transactions_clean["transaction_date"].dt.strftime("%Y-%m-%d")
    + " "
    + transactions_clean["transaction_time"],
    errors="coerce"
)

print("\nDATA CLEANING COMPLETED!")
print(transactions_clean.head())

# STEP 7: DUPLICATE DETECTION

# Identify exact duplicate rows
exact_duplicates = transactions_clean[
    transactions_clean.duplicated(keep="first")
].copy()

# Remove repeated identical rows
transactions_clean = transactions_clean.drop_duplicates()

print("\nExact duplicate records:", len(exact_duplicates))

# Identify transaction IDs having conflicting records
conflict_mask = transactions_clean.duplicated(
    subset=["transaction_id"], keep=False
)

conflicting_duplicates = transactions_clean[conflict_mask].copy()

# Remove conflicting IDs from the clean working dataset
transactions_clean = transactions_clean[~conflict_mask].copy()

print("Conflicting transaction records:", len(conflicting_duplicates))


# STEP 8: CHECK ACCOUNT REFERENCES

valid_accounts = set(accounts["account_id"].dropna())

# Find transactions with missing or unknown account IDs
missing_account_records = transactions_clean[
    ~transactions_clean["account_id"].isin(valid_accounts)
].copy()

# Keep these records separately for investigation
transactions_clean = transactions_clean[
    transactions_clean["account_id"].isin(valid_accounts)
].copy()

print("Missing account reference records:", len(missing_account_records))


# STEP 9: SAVE EXCEPTION FILES

exact_duplicates.to_csv(
    OUTPUT / "duplicate_records.csv", index=False
)

conflicting_duplicates.to_csv(
    OUTPUT / "conflicting_duplicates.csv", index=False
)

missing_account_records.to_csv(
    OUTPUT / "missing_account_records.csv", index=False
)

print("\nDuplicate and account validation completed!")

# STEP 10: TRANSACTION VALIDATION

# Define allowed values
valid_types = ["Credit", "Debit"]

valid_status = ["Success", "Failed", "Pending"]

valid_modes = ["UPI", "ATM", "NEFT", "IMPS", "CARD"]

# Check missing required fields
required_columns = [
    "transaction_id",
    "account_id",
    "transaction_timestamp",
    "transaction_type",
    "transaction_amount",
    "transaction_status"
]

missing_required = transactions_clean[
    required_columns
].isnull().any(axis=1)

# Check invalid transaction amounts
bad_amount = (
    transactions_clean["transaction_amount"].isnull()
    | (transactions_clean["transaction_amount"] <= 0)
)

# Check invalid transaction types
bad_type = ~transactions_clean["transaction_type"].isin(valid_types)

# Check invalid transaction status
bad_status = ~transactions_clean["transaction_status"].isin(valid_status)

# Check invalid transaction modes
bad_mode = ~transactions_clean["transaction_mode"].isin(valid_modes)

# Create record classification
transactions_clean["record_class"] = "valid"

# Missing information = incomplete
transactions_clean.loc[
    missing_required, "record_class"
] = "incomplete"

# Invalid values take priority over incomplete
invalid_condition = bad_amount | bad_type | bad_status | bad_mode

transactions_clean.loc[
    invalid_condition, "record_class"
] = "invalid"

# Store reasons for data-quality review
transactions_clean["issue_reason"] = ""

transactions_clean.loc[
    missing_required, "issue_reason"
] += "Missing required information; "

transactions_clean.loc[
    bad_amount, "issue_reason"
] += "Invalid amount; "

transactions_clean.loc[
    bad_type, "issue_reason"
] += "Invalid transaction type; "

transactions_clean.loc[
    bad_status, "issue_reason"
] += "Invalid transaction status; "

transactions_clean.loc[
    bad_mode, "issue_reason"
] += "Invalid transaction mode; "

# Separate records
clean = transactions_clean[
    transactions_clean["record_class"] == "valid"
].copy()

invalid = transactions_clean[
    transactions_clean["record_class"] == "invalid"
].copy()

incomplete = transactions_clean[
    transactions_clean["record_class"] == "incomplete"
].copy()

# Display results
print("\nTRANSACTION VALIDATION COMPLETED")

print("Valid records:", len(clean))
print("Invalid records:", len(invalid))
print("Incomplete records:", len(incomplete))

# Save classified records
clean.to_csv(OUTPUT / "cleaned_transactions.csv", index=False)

invalid.to_csv(OUTPUT / "invalid_records.csv", index=False)

incomplete.to_csv(OUTPUT / "incomplete_records.csv", index=False)

# STEP 11: GENERATE DATA QUALITY REPORT

# Calculate record counts
source_count = len(transactions)

valid_count = len(clean)
invalid_count = len(invalid)
incomplete_count = len(incomplete)

duplicate_count = len(exact_duplicates)
conflict_count = len(conflicting_duplicates)
missing_account_count = len(missing_account_records)

# Create quality report
quality_report = pd.DataFrame({
    "Metric": [
        "Total Source Transactions",
        "Valid Records",
        "Invalid Records",
        "Incomplete Records",
        "Exact Duplicate Records",
        "Conflicting Duplicate Records",
        "Missing Account References"
    ],

    "Count": [
        source_count,
        valid_count,
        invalid_count,
        incomplete_count,
        duplicate_count,
        conflict_count,
        missing_account_count
    ]
})

# Display report
print("\n========== DATA QUALITY REPORT ==========")
print(quality_report.to_string(index=False))

# Save report
quality_report.to_csv(
    OUTPUT / "data_quality_report.csv",
    index=False
)

print("\nData Quality Report Generated Successfully!")

# STEP 12: SUSPICIOUS ACTIVITY DETECTION

alerts = []

# Add account status from Account Master
clean["account_status"] = clean["account_id"].map(
    accounts.set_index("account_id")["account_status"]
)

# --------------------------------
# R01: HIGH VALUE TRANSACTIONS
# --------------------------------

high_value = clean[
    clean["transaction_amount"] > 100000
]

for _, row in high_value.iterrows():

    alerts.append([
        row["transaction_id"],
        row["account_id"],
        row["transaction_amount"],
        "R01",
        "High",
        "Transaction amount exceeds INR 100000"
    ])


# --------------------------------
# R03: HIGH TRANSACTION FREQUENCY
# --------------------------------

daily_counts = clean.groupby(
    ["account_id", clean["transaction_timestamp"].dt.date]
)["transaction_id"].transform("count")

frequent_transactions = clean[daily_counts > 10]

for _, row in frequent_transactions.iterrows():

    alerts.append([
        row["transaction_id"],
        row["account_id"],
        row["transaction_amount"],
        "R03",
        "High",
        "More than 10 transactions in one day"
    ])


# --------------------------------
# R06: INACTIVE OR BLOCKED ACCOUNTS
# --------------------------------

inactive_accounts = clean[
    clean["account_status"].str.lower().isin(
        ["inactive", "blocked"]
    )
]

for _, row in inactive_accounts.iterrows():

    alerts.append([
        row["transaction_id"],
        row["account_id"],
        row["transaction_amount"],
        "R06",
        "High",
        "Transaction linked to inactive or blocked account"
    ])


# --------------------------------
# GENERATE SUSPICIOUS ACTIVITY REPORT
# --------------------------------

alert_columns = [
    "transaction_id",
    "account_id",
    "transaction_amount",
    "detection_rule",
    "risk_category",
    "reason"
]

suspicious_report = pd.DataFrame(
    alerts,
    columns=alert_columns
)

# Save output
suspicious_report.to_csv(
    OUTPUT / "suspicious_person1.csv",
    index=False
)

print("\nSUSPICIOUS ACTIVITY DETECTION COMPLETED")

print("\nDetection Rule Summary:")
print(suspicious_report["detection_rule"].value_counts())

print("\nTotal Suspicious Alerts:", len(suspicious_report))

print("\nSuspicious Activity Report:")
print(suspicious_report.to_string(index=False))

# STEP 13: FINAL PROJECT VERIFICATION

print("\n========== FINAL VERIFICATION ==========")

# 1. Check cleaned dataset
print("\n1. Cleaned Dataset")
print("Total records:", len(clean))
print("Duplicate transaction IDs:",
      clean["transaction_id"].duplicated().sum())

# 2. Check account references
valid_account_ids = set(accounts["account_id"])

invalid_references = ~clean["account_id"].isin(valid_account_ids)

print("\n2. Account Reference Check")
print("Invalid account references:", invalid_references.sum())

# 3. Check detection rules
print("\n3. Detection Rule Summary")

for rule in ["R01", "R03", "R06"]:
    count = (suspicious_report["detection_rule"] == rule).sum()
    print(rule, "Alerts:", count)

# 4. Check output files
print("\n4. Generated Output Files")

for file in OUTPUT.iterdir():
    if file.is_file():
        print(file.name)

# 5. Final status
print("\n========== PIPELINE COMPLETED ==========")
print("Data cleaning: Completed")
print("Data validation: Completed")
print("Duplicate detection: Completed")
print("Account validation: Completed")
print("Suspicious activity detection: Completed")
print("Output generation: Completed")
