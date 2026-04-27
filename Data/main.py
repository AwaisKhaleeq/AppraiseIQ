import pandas as pd

# Load dataset (replace with your actual file path)
df = pd.read_csv("house_data.csv")

# Print column names with data types
print("Columns and Data Types:")
print(df.dtypes)

# Print first five rows
print("\nFirst Five Rows:")
print(df.head())
