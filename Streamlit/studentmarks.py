import streamlit as st
import pandas as pd
from datetime import datetime

# 1. PAGE CONFIGURATION (Sabse pehle likhna zaroori hai)
# Isse page wide screen mein khulta hai aur browser tab par title/icon set hota hai
st.set_page_config(
    page_title="EduTrack Pro | Student Result Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. SESSION STATE INITIALIZATION
# Streamlit har click par page reload karta hai. Data delete na ho, isliye session_state mein list save karte hain
if "student_records" not in st.session_state:
    # Shuruat mein dashboard khali na dikhe, isliye 3 sample records pehle se daal rahe hain
    st.session_state.student_records = [
        {
            "Roll No": "CUH-101",
            "Student Name": "Aarav Sharma",
            "Department": "CSE",
            "Semester": "7th Sem",
            "Attendance (%)": 88,
            "Python": 85,
            "SQL": 90,
            "Machine Learning": 82,
            "Total": 257,
            "Percentage": 85.67,
            "Grade": "A+",
            "Status": "Pass",
            "Date": "2026-12-25"
        },
        {
            "Roll No": "CUH-102",
            "Student Name": "Priya Verma",
            "Department": "Data Science",
            "Semester": "7th Sem",
            "Attendance (%)": 92,
            "Python": 91,
            "SQL": 88,
            "Machine Learning": 94,
            "Total": 273,
            "Percentage": 91.00,
            "Grade": "O (Outstanding)",
            "Status": "Pass",
            "Date": "2026-12-25"
        },
        {
            "Roll No": "CUH-103",
            "Student Name": "Rohan Singh",
            "Department": "ECE",
            "Semester": "5th Sem",
            "Attendance (%)": 68,
            "Python": 42,
            "SQL": 38,
            "Machine Learning": 45,
            "Total": 125,
            "Percentage": 41.67,
            "Grade": "F",
            "Status": "Fail",
            "Date": "2026-12-25"
        }
    ]

# Helper Function: Percentage ke hisaab se Grade aur Pass/Fail decide karne ke liye
def evaluate_performance(pct, attendance, min_marks):
    if min_marks < 35 or pct < 40:
        return "F", "Fail"
    elif attendance < 75:
        return "D (Short Attendance)", "Detained"
    elif pct >= 90:
        return "O (Outstanding)", "Pass"
    elif pct >= 80:
        return "A+", "Pass"
    elif pct >= 70:
        return "A", "Pass"
    elif pct >= 60:
        return "B", "Pass"
    else:
        return "C", "Pass"

# 3. SIDEBAR: STUDENT DATA ENTRY FORM
with st.sidebar:
    st.header("📝 Add New Student Result")
    st.caption("Saari details bharne ke baad hi submit button active hoga.")
    
    # st.form use karne se har input par page baar-baar reload nahi hota
    with st.form("result_entry_form", clear_on_submit=True):
        roll_no = st.text_input("Roll Number *", placeholder="e.g., CUH-104")
        name = st.text_input("Student Full Name *", placeholder="e.g., Sagar Bairwa")
        
        # Dropdowns aur Radio buttons
        dept = st.selectbox("Department", ["CSE", "Data Science", "ECE", "Mechanical", "Civil"])
        sem = st.radio("Semester", ["5th Sem", "6th Sem", "7th Sem", "8th Sem"], horizontal=True)
        
        # Slider for Attendance
        attendance = st.slider("Attendance Percentage (%)", min_value=0, max_value=100, value=80)
        
        st.markdown("---")
        st.subheader("Subject Marks (Out of 100)")
        
        # 3 Columns mein teeno subjects ke marks input
        c1, c2, c3 = st.columns(3)
        with c1:
            m_python = st.number_input("Python", min_value=0, max_value=100, value=None, placeholder="0-100")
        with c2:
            m_sql = st.number_input("SQL", min_value=0, max_value=100, value=None, placeholder="0-100")
        with c3:
            m_ml = st.number_input("ML", min_value=0, max_value=100, value=None, placeholder="0-100")
            
        submitted = st.form_submit_button("Calculate & Save Record", use_container_width=True, type="primary")
        
        if submitted:
            clean_name = name.strip()
            clean_roll = roll_no.strip().upper()
            
            # Strict Validation (Test Cases)
            if not clean_roll or not clean_name:
                st.error("❌ Roll Number aur Student Name bharna zaroori hai!")
            elif not clean_name.replace(" ", "").isalpha():
                st.error("❌ Naam mein sirf alphabets allowed hain!")
            elif any(m is None for m in [m_python, m_sql, m_ml]):
                st.error("❌ Teeno subjects ke marks enter karein!")
            elif any(r["Roll No"] == clean_roll for r in st.session_state.student_records):
                st.warning(f"⚠️ Roll No '{clean_roll}' pehle se database mein maujood hai!")
            else:
                # Calculations
                total = m_python + m_sql + m_ml
                pct = round((total / 300) * 100, 2)
                min_sub_marks = min(m_python, m_sql, m_ml)
                grade, status = evaluate_performance(pct, attendance, min_sub_marks)
                
                # Naya record list mein add karna
                new_record = {
                    "Roll No": clean_roll,
                    "Student Name": clean_name,
                    "Department": dept,
                    "Semester": sem,
                    "Attendance (%)": attendance,
                    "Python": m_python,
                    "SQL": m_sql,
                    "Machine Learning": m_ml,
                    "Total": total,
                    "Percentage": pct,
                    "Grade": grade,
                    "Status": status,
                    "Date": datetime.now().strftime("%Y-%m-%d")
                }
                st.session_state.student_records.append(new_record)
                st.success(f"✅ {clean_name} ka result save ho gaya! ({status} - {pct}%)")

# 4. MAIN DASHBOARD HEADER
st.title("🎓 EduTrack Pro — Student Performance & Result Dashboard")
st.markdown("Real-time academic analytics, result evaluation, aur student record management system.")
st.markdown("---")

# Records ko Pandas DataFrame mein convert karna
df = pd.DataFrame(st.session_state.student_records)

# 5. TOP KPI METRIC CARDS (Executive Summary)
col1, col2, col3, col4 = st.columns(4)

total_students = len(df)
pass_count = len(df[df["Status"] == "Pass"])
pass_rate = round((pass_count / total_students) * 100, 1) if total_students > 0 else 0
avg_pct = round(df["Percentage"].mean(), 2) if total_students > 0 else 0
topper_name = df.loc[df["Percentage"].idxmax(), "Student Name"] if total_students > 0 else "N/A"
topper_pct = df["Percentage"].max() if total_students > 0 else 0

col1.metric("Total Students", f"{total_students} Students", "Active Batch")
col2.metric("Pass Percentage", f"{pass_rate}%", f"{pass_count} Passed")
col3.metric("Class Average", f"{avg_pct}%", "Across 3 Subjects")
col4.metric("Batch Topper", topper_name, f"{topper_pct}% Score")

st.markdown("---")

# 6. TABS FOR CLEAN NAVIGATION
tab1, tab2, tab3 = st.tabs(["📊 Analytics & Charts", "📋 Student Database & Export", "🔍 Individual Report Card"])

# --- TAB 1: VISUAL ANALYTICS ---
with tab1:
    st.subheader("Subject-Wise & Student Performance Visuals")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.markdown("**Student-Wise Marks Comparison**")
        # Bar chart ke liye Student Name ko index banakar teeno subjects plot karna
        chart_df = df.set_index("Student Name")[["Python", "SQL", "Machine Learning"]]
        st.bar_chart(chart_df, height=350)
        
    with chart_col2:
        st.markdown("**Department-Wise Average Percentage**")
        dept_avg = df.groupby("Department")["Percentage"].mean()
        st.bar_chart(dept_avg, color="#2E86C1", height=350)

# --- TAB 2: DATA TABLE, FILTERS & CSV DOWNLOAD ---
with tab2:
    st.subheader("Complete Student Records")
    
    # Filter controls
    f1, f2 = st.columns([2, 1])
    with f1:
        search_query = st.text_input("Search by Student Name or Roll No:", placeholder="Type to filter...")
    with f2:
        status_filter = st.selectbox("Filter by Status:", ["All", "Pass", "Fail", "Detained"])
        
    # Filtering logic apply karna
    filtered_df = df.copy()
    if search_query:
        filtered_df = filtered_df[
            filtered_df["Student Name"].str.contains(search_query, case=False) |
            filtered_df["Roll No"].str.contains(search_query, case=False)
        ]
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df["Status"] == status_filter]
        
    # Dataframe render karna with progress bar column configuration
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Percentage": st.column_config.ProgressColumn(
                "Percentage (%)",
                format="%.2f%%",
                min_value=0,
                max_value=100,
            ),
            "Attendance (%)": st.column_config.NumberColumn(
                "Attendance",
                format="%d%%"
            )
        }
    )
    
    # Download CSV Button & Clear Data Button
    btn_col1, btn_col2, _ = st.columns([1.5, 1.5, 5])
    with btn_col1:
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download CSV Report",
            data=csv_data,
            file_name="student_results_2026.csv",
            mime="text/csv",
            use_container_width=True
        )
    with btn_col2:
        if st.button("🗑️ Reset All Data", use_container_width=True):
            st.session_state.student_records = []
            st.rerun()

# --- TAB 3: INDIVIDUAL MARKSHEET GENERATOR ---
with tab3:
    st.subheader("Official Student Marksheet Preview")
    if len(df) > 0:
        selected_student = st.selectbox("Select Student to View Marksheet:", df["Student Name"].tolist())
        student_row = df[df["Student Name"] == selected_student].iloc[0]
        
        # Ek bordered container mein marksheet card banana
        with st.container(border=True):
            st.markdown(f"### 🏛️ Academic Transcript — {student_row['Student Name']}")
            m1, m2, m3, m4 = st.columns(4)
            m1.write(f"**Roll No:** {student_row['Roll No']}")
            m2.write(f"**Department:** {student_row['Department']}")
            m3.write(f"**Semester:** {student_row['Semester']}")
            m4.write(f"**Attendance:** {student_row['Attendance (%)']}%")
            
            st.divider()
            
            # Marks table
            marks_summary = pd.DataFrame({
                "Subject": ["Python Programming", "Database & SQL", "Machine Learning"],
                "Max Marks": [100, 100, 100],
                "Passing Marks": [35, 35, 35],
                "Marks Obtained": [student_row["Python"], student_row["SQL"], student_row["Machine Learning"]]
            })
            st.table(marks_summary)
            
            # Final Result Banner
            if student_row["Status"] == "Pass":
                st.success(f"**FINAL RESULT: {student_row['Status'].upper()}** | Total: {student_row['Total']}/300 | Percentage: {student_row['Percentage']}% | Grade: **{student_row['Grade']}**")
            elif student_row["Status"] == "Detained":
                st.warning(f"**FINAL RESULT: DETAINED (Low Attendance)** | Attendance: {student_row['Attendance (%)']}% (Minimum 75% required)")
            else:
                st.error(f"**FINAL RESULT: {student_row['Status'].upper()}** | Total: {student_row['Total']}/300 | Percentage: {student_row['Percentage']}% | Grade: **{student_row['Grade']}**")
    else:
        st.info("Koi student record available nahi hai. Left sidebar se naya record add karein.")