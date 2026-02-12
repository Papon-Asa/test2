import streamlit as st
import pandas as pd
from data_loader import load_data, get_data_dictionary
from modules.data_audit import run_audit
from modules.cleaning import impute_data, fix_date_formats, get_before_after_metrics
from modules.visualization import plot_trend, plot_distribution, plot_comparison, plot_scatter_sampled
from modules.insights import generate_key_insight
import os

# Page Config
st.set_page_config(page_title="ระบบวิเคราะห์ข้อมูลโรคหัวใจ 2020", layout="wide")

# Initialize Session State
if 'data' not in st.session_state:
    st.session_state.data = None
if 'original_data' not in st.session_state:
    st.session_state.original_data = None
if 'cleaning_log' not in st.session_state:
    st.session_state.cleaning_log = []

DATA_PATH = "5_heart_2020.csv"

# Sidebar Navigation
st.sidebar.title("เมนูการใช้งาน")
page = st.sidebar.radio("ไปยังหน้า", ["หน้าแรก", "การตรวจสอบคุณภาพข้อมูล", "การทำความสะอาดข้อมูล", "การวิเคราะห์ด้วยภาพขั้นสูง", "คำแนะนำอัตโนมัติ"])

# Sidebar Pipeline Logger
if st.session_state.cleaning_log:
    st.sidebar.markdown("---")
    st.sidebar.subheader("📜 ขั้นตอนการแปลงข้อมูล")
    for log in st.session_state.cleaning_log:
        st.sidebar.caption(f"✓ {log}")

# Home Page
if page == "หน้าแรก":
    st.title("🏥 ระบบวิเคราะห์ข้อมูลโรคหัวใจ 2020")
    st.markdown("""
    แอปพลิเคชันประสิทธิภาพสูงนี้ถูกออกแบบมาสำหรับ **การแข่งขันทักษะวิชาชีพ**
    สามารถรองรับข้อมูลกว่า 200,000 แถว พร้อมระบบทำความสะอาด การวิเคราะห์ด้วยภาพ และการสรุปข้อมูลอัตโนมัติ
    """)
    
    if st.button("โหลดข้อมูลชุดข้อมูล"):
        with st.spinner("กำลังโหลดข้อมูล 200k แถว..."):
            df = load_data(DATA_PATH)
            st.session_state.data = df.copy()
            st.session_state.original_data = df.copy()
            st.success("โหลดชุดข้อมูลสำเร็จ!")
    
    if st.session_state.data is not None:
        st.subheader("ตัวอย่างข้อมูล")
        st.dataframe(st.session_state.data.head(10))
        st.subheader("พจนานุกรมข้อมูล")
        st.table(get_data_dictionary(st.session_state.data))
    else:
        st.info("กรุณาโหลดชุดข้อมูลเพื่อเริ่มต้นใช้งาน")

# Data Quality Audit
elif page == "การตรวจสอบคุณภาพข้อมูล":
    st.title("🔍 การตรวจสอบคุณภาพข้อมูลและคะแนนสุขภาพข้อมูล")
    if st.session_state.data is None:
        st.warning("สถานะว่าง: ยังไม่ได้โหลดข้อมูล")
    else:
        audit_results = run_audit(st.session_state.data)
        st.metric("คะแนนสุขภาพข้อมูล", f"{audit_results['health_score']}/100")
        st.info(f"**สรุปผลการตรวจสอบ:** {audit_results['summary']}")
        
        st.subheader("รายงานคุณภาพรายคอลัมน์แบบละเอียด")
        stats_df = pd.DataFrame(audit_results['column_stats'])
        st.dataframe(stats_df, use_container_width=True)

# Interactive Cleaning
elif page == "การทำความสะอาดข้อมูล":
    st.title("🧹 ขั้นตอนการทำความสะอาดข้อมูล")
    if st.session_state.data is None:
        st.warning("สถานะว่าง: ยังไม่ได้โหลดข้อมูล")
    else:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("ส่วนควบคุมการทำความสะอาด")
            impute_col = st.selectbox("เลือกคอลัมน์ที่ต้องการเติมค่า", st.session_state.data.columns)
            method = st.radio("วิธีการเติมค่า (Imputation)", ["ค่าเฉลี่ย (Mean)", "ค่ามัธยฐาน (Median)", "ฐานนิยม (Mode)", "ลบแถวที่ว่าง (Drop)"])
            
            # Map Thai methods back to English for logic
            method_map = {"ค่าเฉลี่ย (Mean)": "Mean", "ค่ามัธยฐาน (Median)": "Median", "ฐานนิยม (Mode)": "Mode", "ลบแถวที่ว่าง (Drop)": "Drop"}
            
            if st.button("เริ่มเติมค่าลงในข้อมูล"):
                df_before = st.session_state.data.copy()
                st.session_state.data, msg = impute_data(st.session_state.data, impute_col, method_map[method])
                st.session_state.cleaning_log.append(msg)
                st.success(msg)
                
                metrics = get_before_after_metrics(df_before, st.session_state.data)
                st.session_state.last_metrics = metrics

            st.markdown("---")
            date_col = st.selectbox("เลือกคอลัมน์วันที่เพื่อปรับรูปแบบ", st.session_state.data.columns)
            if st.button("ปรับรูปแบบวันที่"):
                st.session_state.data, msg = fix_date_formats(st.session_state.data, date_col)
                st.session_state.cleaning_log.append(msg)
                st.success(msg)

        with col2:
            st.subheader("การตรวจสอบเปรียบเทียบ ก่อน vs หลัง")
            if 'last_metrics' in st.session_state:
                m = st.session_state.last_metrics
                c1, c2, c3 = st.columns(3)
                c1.metric("จำนวนแถว", m["Rows (After)"], m["Change"])
                c2.metric("ค่าที่ว่าง (ก่อน)", m["Missing Values (Before)"])
                c3.metric("ค่าที่ว่าง (หลัง)", m["Missing Values (After)"], m["Missing Values (After)"] - m["Missing Values (Before)"], delta_color="inverse")
            else:
                st.info("ยังไม่มีการทำความสะอาดข้อมูลในเซสชันนี้")
            
            st.subheader("ตัวอย่างข้อมูลปัจจุบัน")
            st.dataframe(st.session_state.data.head(10))

# Advanced Visualization
elif page == "การวิเคราะห์ด้วยภาพขั้นสูง":
    st.title("📊 แดชบอร์ดการวิเคราะห์ข้อมูล")
    if st.session_state.data is None:
        st.warning("สถานะว่าง: ยังไม่ได้โหลดข้อมูล")
    else:
        # Global Filters in Sidebar
        st.sidebar.subheader("ตัวกรองข้อมูล")
        sex_filter = st.sidebar.multiselect("กรองตามเพศ (Sex)", st.session_state.data['Sex'].unique(), default=st.session_state.data['Sex'].unique())
        
        filtered_df = st.session_state.data[st.session_state.data['Sex'].isin(sex_filter)]
        
        tab1, tab2, tab3 = st.tabs(["การกระจายตัว", "การเปรียบเทียบ", "แนวโน้ม"])
        
        with tab1:
            dist_col = st.selectbox("เลือกคอลัมน์ที่เป็นตัวเลข", filtered_df.select_dtypes(include=['float64', 'int64']).columns)
            show_outliers = st.toggle("แสดงค่าผิดปกติ (Outliers)", value=True)
            st.plotly_chart(plot_distribution(filtered_df, dist_col, show_outliers), use_container_width=True)
            
        with tab2:
            cat_col = st.selectbox("เลือกคอลัมน์ประเภท", filtered_df.select_dtypes(include=['object']).columns)
            st.plotly_chart(plot_comparison(filtered_df, cat_col), use_container_width=True)
            
        with tab3:
            st.info("การวิเคราะห์แนวโน้มต้องใช้คอลัมน์วันที่ โปรดใช้ 'การทำความสะอาดข้อมูล' เพื่อปรับรูปแบบก่อนหากจำเป็น")
            # Placeholder if no date col
            st.plotly_chart(plot_scatter_sampled(filtered_df, "BMI", "PhysicalHealth"), use_container_width=True)

# Automated Insights
elif page == "คำแนะนำอัตโนมัติ":
    st.title("💡 ข้อมูลเชิงลึกจากระบบอัตโนมัติ")
    if st.session_state.data is None:
        st.warning("สถานะว่าง: ยังไม่ได้โหลดข้อมูล")
    else:
        audit_results = run_audit(st.session_state.data)
        insight = generate_key_insight(st.session_state.data, audit_results)
        st.markdown(insight)
