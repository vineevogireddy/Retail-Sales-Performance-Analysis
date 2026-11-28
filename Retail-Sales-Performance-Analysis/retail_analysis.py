
import pandas as pd
import numpy as np
import os

# Project dataset location
DATA_PATH = "data/SampleSuperstore.csv"

# Check whether dataset exists
if not os.path.exists(DATA_PATH):
    print("Dataset not found. Check the data folder.")

else:
    # Load the dataset
    df = pd.read_csv(DATA_PATH, encoding="latin1")

    print("\n================================")
    print("RETAIL SALES PERFORMANCE ANALYSIS")
    print("================================")

    # Display first five records
    print("\n1. FIRST FIVE RECORDS")
    print(df.head())

    # Display dataset dimensions
    print("\n2. DATASET INFORMATION")
    print("Total Rows:", df.shape[0])
    print("Total Columns:", df.shape[1])

    # Display column names
    print("\n3. COLUMN NAMES")
    print(df.columns.tolist())

    # Display data types
    print("\n4. DATA TYPES")
    print(df.dtypes)

    # Check missing values
    print("\n5. MISSING VALUES")
    print(df.isnull().sum())

    # Check duplicate records
    print("\n6. DUPLICATE RECORDS")
    print(df.duplicated().sum())

    print("\nDATASET LOADED SUCCESSFULLY!")
