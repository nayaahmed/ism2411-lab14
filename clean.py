"""
REFLECTION QUESTIONS: 
1. Filling in missing values feels the most confusing to me because you are basically guessing numbers using the average, which might not actually be what happened. If I was looking at real sales data in medical sales, I would want to ask the sales rep or check the CRM system first to see why a number was left blank, like if it was just a typo or if a hospital didn't actually place an order, before I just plug in an average.
2. I went through my comments to make sure they don't just say what the code is doing, and instead explain why I dropped or changed things so someone else is looking at the sales numbers understands the reaosn behind it. 
3. The biggest thing I noticed that I didn't expect at first was seeing negative numbers for revenue alongside crazy high quantitues like 9,999. At first, I thought the negatove numbers were mistakes too, so it was helpful to realize those are actual returns from customers that we have to keep, while 9,999 was just a fake placeholder someone typed in.
"""

import pandas as pd

# Exercise 1
df = pd.read_csv("data/messy_sales.csv")

print("--- INITIAL INFO ---")
print(df.info())
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())
# Data Quality Issues Observed:
# 1. Column 'Unit Price' is stored as sting/object text because of the "$" and "," signs, when it should be a float.
# 2. Column 'Order Date' is stored as string/object text instead of a datetime format, and has 25 missing values (0.52%).
# 3. Column 'Quantity Sold' has 94 missing values (1.96% missing) and is stored as float64instead of an integer.
# 4. Column 'Customer ID' has 362 missing values (7.54% missing) and 'Region' has 111 missing values (2.31% missing).

# Exercise 2
# Make all column names lowercase with underscores so they are easier to work with
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print("\n--- STANDARDIZED COLUMNS ---")
print(df.columns.tolist())

# Exercise 3
print(f"\nShape before handling missing values: {df.shape}")

# Drop rows missing order_id or order_date because you can't track a sale without an ID or date
df = df.dropna(subset=["order_id", "order_date"])

# Remove "$" and "," from unit_price first so we can calculate the average price 
df["unit_price"] = (
        df["unit_price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Fill missing prices and quantities with the column average so we don't lose those sales rows
df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean())
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].mean())

print(f"Shape after dropping a missing essential IDs: {df.shape}")
print("\n--- MISSING VALUES AFTER CLEANING ---")
print(df.isnull().sum())

# Exercise 4
# Convert order_date to datetime; 'coerce' turns text like 'TBD' or wrong date formats into NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
nat_count = df["order_date"].isna().sum()
print(f"\nDates that became NaT after coercion: {nat_count}")

# Drop rows where order_date turned into NaT since we need valid dates for sales tracking
df = df.dropna(subset=["order_date"])

# Make sure unit_price is a float
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

# Convert quantity_sold to a whole integer 
df["quantity_sold"] = df["quantity_sold"].round().astype(int)

# Calculate total revenue for each order so we can analyze sales totals next week
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print("\n--- UPDATED DTYPES ---")
print(df.dtypes)

# Exercise 5 
dup_count = df.duplicated().sum()
print(f"\nDuplicate rows found: {dup_count}")

# Drop exact duplicate rows so we don't accidentally count the same order twice 
if dup_count > 0:
    df = df.drop_duplicates()
print(f"Shape after checking/removing duplicates: {df.shape}")

# Exercise 6
print("\n--- SUMMARY STATISTIC ---")
print(df.describe())

# Suspicious Statistics Observed:
# 1. Negative minimum values in 'quantity_sold' and 'revenue': These are product returns/refunds, which happen in sales and need to stay in the data. 
# 2. Maximum 'quantity_sold' of 9,999: Someone typed 9,999 as a fake placeholder number, not a real order, so it throws off the totals.

# Remove the fake 9,999 rows while keeping the negative return rows
df = df[df["quantity_sold"] !=9999]
print(f"\nShape after removing 9,999 placeholder rows: {df.shape}")

# Exercise 7
# Save the cleaned dataset without the extra index column
df.to_csv("data/clean_sales.csv", index=False)

# Reload the saved CSV to double check that order_date loads properly as datetime64
clean_check = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print("\n--- FINAL RELOADED CLEAN DATA INFO ---")
print(clean_check.info())