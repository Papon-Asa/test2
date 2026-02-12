import pandas as pd
import streamlit as st
from datetime import datetime
from typing import List, Tuple

def log_action(df_history: pd.DataFrame, action: str, details: str) -> pd.DataFrame:
    """
    Log a cleaning action to the history log.
    """
    new_log = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Action": action,
        "Details": details
    }])
    return pd.concat([df_history, new_log], ignore_index=True)

def remove_nulls(df: pd.DataFrame) -> Tuple[pd.DataFrame, str]:
    """
    Remove rows with any null values.
    """
    initial_rows = len(df)
    df_clean = df.dropna()
    dropped_rows = initial_rows - len(df_clean)
    return df_clean, f"Removed {dropped_rows} rows containing null values."

def cap_bmi(df: pd.DataFrame) -> Tuple[pd.DataFrame, str]:
    """
    Cap BMI to reasonable range [10, 100].
    """
    affected = df[(df['BMI'] < 10) | (df['BMI'] > 100)].shape[0]
    df['BMI'] = df['BMI'].clip(lower=10, upper=100)
    return df, f"Clipped BMI for {affected} rows to range [10, 100]."

def standardize_diabetic(df: pd.DataFrame) -> Tuple[pd.DataFrame, str]:
    """
    Simplify'Diabetic' column to standard categories.
    """
    # Mapping borderline and pregnancy-related to simplified Yes/No if desired, 
    # but here we just ensure consistency by stripping whitespace and handling NaNs.
    df['Diabetic'] = df['Diabetic'].str.strip()
    df['Diabetic'] = df['Diabetic'].fillna("No") # Default to No if missing
    return df, "Standardized 'Diabetic' column values and filled NaNs with 'No'."

def perform_auto_clean(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    Perform a series of predefined cleaning steps.
    """
    messages = []
    
    # 1. Standardize columns
    df, msg1 = standardize_diabetic(df)
    messages.append(msg1)
    
    # 2. Accuracy fixes
    df, msg2 = cap_bmi(df)
    messages.append(msg2)
    
    # 3. Handle nulls
    df, msg3 = remove_nulls(df)
    messages.append(msg3)
    
    return df, messages
