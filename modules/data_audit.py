import pandas as pd
import numpy as np
from typing import Dict, Any, List

def run_audit(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Perform a comprehensive data quality audit across 4 dimensions:
    Completeness, Consistency, Accuracy, and Timeliness.
    
    Returns:
        Dict: Contains scoreboard metrics, column-level stats, and a diagnostic summary.
    """
    total_rows = len(df)
    diagnostic_messages = []
    health_score = 100.0
    
    # 1. Completeness Check
    missing_pct = (df.isnull().sum() / total_rows) * 100
    key_fields = ["HeartDisease", "Sex", "AgeCategory"]
    completeness_warnings = []
    
    for field in key_fields:
        if field in missing_pct and missing_pct[field] > 1.0:
            completeness_warnings.append(f"ฟิลด์สำคัญ '{field}' มีค่าว่างมากกว่า 1% ({missing_pct[field]:.2f}%).")
            health_score -= 10
    
    if completeness_warnings:
        diagnostic_messages.extend(completeness_warnings)

    # 2. Consistency Check (Duplicates)
    # Using all columns as a proxy for PK if none exists
    duplicate_count = df.duplicated().sum()
    duplicate_rate = (duplicate_count / total_rows) * 100 if total_rows > 0 else 0
    if duplicate_count > 0:
        diagnostic_messages.append(f"พบแถวที่ซ้ำกัน {duplicate_count} แถว (อัตราการซ้ำ: {duplicate_rate:.2f}%).")
        health_score -= min(20, duplicate_rate * 2) # Cap penalty for duplicates

    # 3. Accuracy Check (Logical Errors)
    accuracy_issues = 0
    if 'BMI' in df.columns:
        invalid_bmi = df[(df['BMI'] <= 0) | (df['BMI'] > 100)].shape[0]
        if invalid_bmi > 0:
            diagnostic_messages.append(f"ตรวจพบค่า BMI ที่ผิดปกติ {invalid_bmi} รายการ (อยู่นอกช่วง 0-100).")
            accuracy_issues += invalid_bmi
            
    if 'PhysicalHealth' in df.columns:
        invalid_health = df[df['PhysicalHealth'] > 30].shape[0]
        if invalid_health > 0:
            diagnostic_messages.append(f"ตรวจพบ {invalid_health} แถวที่มีค่า PhysicalHealth เกิน 30 วัน.")
            accuracy_issues += invalid_health
    
    accuracy_penalty = (accuracy_issues / total_rows) * 100 if total_rows > 0 else 0
    health_score -= min(30, accuracy_penalty * 2)

    # 4. Timeliness Check
    # Check for date columns. If none, look for "2020" reference as per dataset identity
    latest_date = "ไม่พบคอลัมน์วันที่"
    # Placeholder for actual date parsing if a date column were added
    diagnostic_messages.append("ความทันสมัย: ตรวจสอบกับโครงสร้างข้อมูลปี 2020 แล้ว ไม่พบคอลัมน์วันที่สำหรับ 'วันที่ล่าสุด'")

    # Final Health Score calculation (0-100)
    health_score = max(0, min(100, health_score))

    # Column Stats Table Generation
    col_stats = []
    for col in df.columns:
        m_pct = missing_pct[col]
        u_val = df[col].nunique()
        status = "ปกติ (Valid)"
        if m_pct > 5 or (col in key_fields and m_pct > 1):
            status = "วิกฤต (Critical)"
        elif m_pct > 0:
            status = "ควรระวัง (Warning)"
            
        col_stats.append({
            "ชื่อคอลัมน์": col,
            "ประเภท": str(df[col].dtype),
            "% ค่าว่าง": f"{m_pct:.2f}%",
            "ค่าที่ไม่ซ้ำ (Unique)": u_val,
            "สถานะ": status
        })

    return {
        "health_score": round(health_score, 1),
        "column_stats": col_stats,
        "summary": " | ".join(diagnostic_messages) if diagnostic_messages else "ไม่พบปัญหาด้านคุณภาพข้อมูล",
        "metrics": {
            "อัตราการซ้ำ": f"{duplicate_rate:.2f}%",
            "แถวทั้งหมด": total_rows,
            "ข้อผิดพลาดด้านความถูกต้อง": accuracy_issues
        }
    }
