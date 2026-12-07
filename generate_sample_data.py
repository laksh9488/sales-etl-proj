import os
import pandas as pd

os.makedirs("input_data", exist_ok=True)

# 1. Sample CSV File (with duplicates, missing values, messy dates, currency symbols)
csv_data = {
    "order_id": ["ORD101", "ORD102", "ORD102", "ORD103", "ORD104", "ORD105"],
    "order_date": ["2026-12-01", "01/12/2026", "01/12/2026", "2026-12-02", None, "2026-12-02"],
    "customer_name": ["  arun kumar ", "Priya S", "Priya S", "", "Karthik R", "Meena V"],
    "product": ["Laptop", "Mouse", "Mouse", "Keyboard", "Monitor", "Headset"],
    "amount": ["₹55,000", "800", "800", "1500", "12000", "-500"],  # -500 is invalid!
}
df_csv = pd.DataFrame(csv_data)
df_csv.to_csv("input_data/sales_chennai.csv", index=False)

# 2. Sample Excel File (with slightly different column names - inconsistent schema!)
excel_data = {
    "OrderID": ["ORD201", "ORD202", "ORD203"],
    "Date": ["2026-12-01", "2026-12-02", "2026-12-02"],
    "Customer": ["divya n", "Suresh K", "Anitha M"],
    "Item": ["Tablet", "Webcam", "Charger"],
    "SalesAmount": ["$250", "3200", "0"],  # 0 is invalid!
}
df_excel = pd.DataFrame(excel_data)
df_excel.to_excel("input_data/sales_bangalore.xlsx", index=False)

print("Sample CSV and Excel files created inside 'input_data/' folder!")