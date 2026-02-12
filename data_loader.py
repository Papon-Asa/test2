import pandas as pd
import streamlit as st
from typing import Optional

@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """
    Load data from a CSV file with caching.
    
    Args:
        file_path (str): The path to the CSV file.
        
    Returns:
        pd.DataFrame: The loaded dataset.
    """
    try:
        # Load the dataset
        df = pd.read_csv(file_path)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def get_data_dictionary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a simple data dictionary for the dataframe.
    
    Args:
        df (pd.DataFrame): The dataframe to describe.
        
    Returns:
        pd.DataFrame: A description of columns and types.
    """
    dict_df = pd.DataFrame({
        "Column": df.columns,
        "Type": [str(t) for t in df.dtypes.values],
        "Non-Null Count": df.notnull().sum().values,
        "Unique Values": [df[col].nunique() for col in df.columns]
    })
    return dict_df
