import pandas as pd
from typing import Dict, Any

def generate_key_insight(df: pd.DataFrame, audit_results: Dict[str, Any]) -> str:
    """
    Generate automated text insights based on data analysis.
    """
    # 1. Identify Top Performer (using GenHealth as example)
    top_performer_msg = "ไม่พบข้อมูล"
    if 'GenHealth' in df.columns:
        best_cat = df['GenHealth'].value_counts().idxmax()
        count = df['GenHealth'].value_counts().max()
        top_performer_msg = f"สถานะสุขภาพที่พบมากที่สุดคือ '{best_cat}' โดยมีรายงานทั้งหมด {count} รายการ"

    # 2. Identify Main Pain Point
    pain_point_msg = "ไม่พบข้อมูล"
    missing_col = max(audit_results['Completeness']['missing_counts'], key=audit_results['Completeness']['missing_counts'].get)
    missing_val = audit_results['Completeness']['missing_counts'][missing_col]
    
    if missing_val > 0:
        pain_point_msg = f"ความครบถ้วนของข้อมูลได้รับผลกระทบจากฟิลด์ '{missing_col}' ซึ่งมีค่าว่างถึง {missing_val} รายการ"
    elif audit_results['Accuracy']['total_accuracy_issues'] > 0:
        pain_point_msg = f"ความถูกต้องของข้อมูลเป็นประเด็นหลักที่ต้องกังวล โดยพบข้อผิดพลาดทางตรรกะทั้งหมด {audit_results['Accuracy']['total_accuracy_issues']} รายการ"
    else:
        pain_point_msg = "ความสอดคล้องของข้อมูลอยู่ในเกณฑ์ปกติ แต่แนะนำให้เฝ้าติดตามฟิลด์ประเภทหมวดหมู่ (Categorical)"

    # Logic for What, Why, So What, Now What
    what = top_performer_msg
    why = "สิ่งนี้สะท้อนถึงการกระจายตัวทั่วไปของสุขภาพที่ประชาชนรายงานด้วยตนเองในชุดข้อมูลปี 2020"
    so_what = f"ด้วยจำนวนข้อมูลทั้งหมด {len(df)} แถว หมวดหมู่นี้ถือเป็นส่วนสำคัญของกลุ่มประชากรพื้นฐาน"
    now_what = "ควรเน้นวิเคราะห์เพิ่มเติมว่าสถานะนี้สัมพันธ์กับ 'HeartDisease' อย่างไรเพื่อระบุปัจจัยเสี่ยง"

    insight_template = f"""
### 💡 ข้อมูลเชิงลึกจากระบบ (Key Insight)
* **What (เกิดอะไรขึ้น):** {what}
* **Why (ทำไมถึงเป็นแบบนั้น):** {why}
* **So What (สำคัญอย่างไร):** {so_what}
* **Now What (ทำอะไรต่อ):** {now_what}
"""
    return insight_template
