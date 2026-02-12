import pandas as pd
import plotly.express as px
import streamlit as st
from typing import Optional

def plot_trend(df: pd.DataFrame, date_col: str, target_col: str, rolling_mean: bool = False):
    """
    Plot Trend Analysis with optional Rolling Mean.
    """
    if date_col not in df.columns or target_col not in df.columns:
        return None
        
    temp_df = df.copy()
    temp_df = temp_df.sort_values(date_col)
    
    fig = px.line(temp_df, x=date_col, y=target_col, title=f"การวิเคราะห์แนวโน้ม: {target_col} ในช่วงเวลา {date_col}")
    
    if rolling_mean:
        temp_df['Rolling Mean'] = temp_df[target_col].rolling(window=7).mean()
        fig.add_scatter(x=temp_df[date_col], y=temp_df['Rolling Mean'], name='ค่าเฉลี่ยเคลื่อนที่ 7 วัน', mode='lines')
        
    return fig

def plot_distribution(df: pd.DataFrame, column: str, show_outliers: bool = True):
    """
    Plot Histogram and Boxplot with outlier toggle.
    """
    if column not in df.columns:
        return None
        
    if not show_outliers:
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        df_plot = df[(df[column] >= Q1 - 1.5 * IQR) & (df[column] <= Q3 + 1.5 * IQR)]
        title_suffix = " (ซ่อนค่าผิดปกติ)"
    else:
        df_plot = df
        title_suffix = ""

    fig = px.histogram(df_plot, x=column, marginal="box", title=f"การกระจายตัวของ {column}{title_suffix}")
    return fig

def plot_comparison(df: pd.DataFrame, cat_col: str, num_col: str = None):
    """
    Plot Categorical Comparison (Bar Charts) sorted descending.
    """
    if cat_col not in df.columns:
        return None
        
    if num_col:
        agg_df = df.groupby(cat_col)[num_col].mean().reset_index().sort_values(num_col, ascending=False)
        fig = px.bar(agg_df, x=cat_col, y=num_col, title=f"ค่าเฉลี่ยของ {num_col} แบ่งตาม {cat_col}")
    else:
        agg_df = df[cat_col].value_counts().reset_index()
        agg_df.columns = [cat_col, 'จำนวน (count)']
        agg_df = agg_df.sort_values('จำนวน (count)', ascending=False)
        fig = px.bar(agg_df, x=cat_col, y='จำนวน (count)', title=f"ความถี่ของข้อมูลใน {cat_col}")
        
    return fig

def plot_scatter_sampled(df: pd.DataFrame, x_col: str, y_col: str):
    """
    Scatter plot with performance sampling for large datasets.
    """
    title = f"กราฟการกระจาย (Scatter Plot): {x_col} และ {y_col}"
    if len(df) > 50000:
        df_sample = df.sample(n=10000)
        title += " (สุ่มตัวอย่าง 10,000 แถว)"
    else:
        df_sample = df
        
    fig = px.scatter(df_sample, x=x_col, y=y_col, title=title, trendline="ols")
    return fig
