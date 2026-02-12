import pandas as pd
import streamlit as st
from datetime import datetime
from typing import Tuple, List

def impute_data(df: pd.DataFrame, column: str, method: str) -> Tuple[pd.DataFrame, str]:
    """
    Impute missing values using Mean, Median, Mode, or Drop.
    """
    if df[column].isnull().sum() == 0:
        return df, f"ไม่พบค่าว่างในคอลัมน์ {column}"
        
    msg = ""
    if method == "Mean":
        val = df[column].mean()
        df[column] = df[column].fillna(val)
        msg = f"เติมค่าว่างคอลัมน์ {column} ด้วยค่าเฉลี่ย: {val:.2f}"
    elif method == "Median":
        val = df[column].median()
        df[column] = df[column].fillna(val)
        msg = f"เติมค่าว่างคอลัมน์ {column} ด้วยค่ามัธยฐาน: {val:.2f}"
    elif method == "Mode":
        val = df[column].mode()[0]
        df[column] = df[column].fillna(val)
        msg = f"เติมค่าว่างคอลัมน์ {column} ด้วยฐานนิยม: {val}"
    elif method == "Drop":
        initial_count = len(df)
        df = df.dropna(subset=[column])
        msg = f"ลบออก {initial_count - len(df)} แถวที่มีค่าว่างใน {column}"
        
    return df, msg

def fix_date_formats(df: pd.DataFrame, column: str) -> Tuple[pd.DataFrame, str]:
    """
    Attempt to convert a column to datetime.
    """
    try:
        df[column] = pd.to_datetime(df[column], errors='coerce')
        msg = f"แปลง {column} เป็นรูปแบบวันที่เสร็จสมบูรณ์"
        return df, msg
    except Exception as e:
        return df, f"แปลง {column} ไม่สำเร็จ: {str(e)}"

def get_before_after_metrics(df_before: pd.DataFrame, df_after: pd.DataFrame) -> dict:
    """
    Calculate metrics to show comparison.
    """
    return {
        "Rows (Before)": len(df_before),
        "Rows (After)": len(df_after),
        "Missing Values (Before)": df_before.isnull().sum().sum(),
        "Missing Values (After)": df_after.isnull().sum().sum(),
        "Change": len(df_after) - len(df_before)
    }
