import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

@st.cache_resource
def get_heart_disease_distribution(df: pd.DataFrame):
    """
    Heavy computation/plot generation for Heart Disease distribution.
    """
    counts = df['HeartDisease'].value_counts()
    return counts

def plot_bmi_distribution(df: pd.DataFrame):
    """
    Plot BMI distribution filtered by Heart Disease.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.histplot(data=df, x='BMI', hue='HeartDisease', element='step', palette='viridis', ax=ax)
    ax.set_title('BMI Distribution by Heart Disease Status')
    return fig

def plot_correlation_heatmap(df: pd.DataFrame):
    """
    Plot correlation heatmap for numerical columns.
    """
    # Select numerical columns
    numeric_df = df.select_dtypes(include=['float64', 'int64'])
    if numeric_df.empty:
        return None
        
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(numeric_df.corr(), annot=True, cmap='coolwarm', fmt=".2f", ax=ax)
    ax.set_title('Correlation Heatmap')
    return fig

def plot_age_distribution(df: pd.DataFrame):
    """
    Plot age category distribution.
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    order = sorted(df['AgeCategory'].unique()) if 'AgeCategory' in df.columns else None
    sns.countplot(data=df, x='AgeCategory', hue='HeartDisease', order=order, ax=ax, palette='magma')
    ax.set_title('Heart Disease by Age Category')
    plt.xticks(rotation=45)
    return fig
