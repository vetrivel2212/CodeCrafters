"""
AI-Based Adaptive Student Support System
Main Application Entry Point

This is the main entry point for the Streamlit application.
Run with: streamlit run app.py
"""

import streamlit as st
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import from reorganized modules
from backend.auth import create_user, authenticate_user, init_db
from backend.students import (
    init_students_table, add_student, update_student, delete_student,
    get_all_students, get_students_by_risk, get_student_by_id,
    get_risk_counts, get_total_students
)
from frontend.styles import get_custom_css
from config import ModelConfig, AppConfig

# Initialize database tables
init_db()
init_students_table()

# -------------------------
# Load Model & Features
# -------------------------
model = joblib.load(ModelConfig.MODEL_PATH)
features = joblib.load(ModelConfig.FEATURES_PATH)

# -------------------------
# Page Configuration
# -------------------------
st.set_page_config(
    layout="wide", 
    page_title=AppConfig.NAME,
    page_icon="🎓",
    initial_sidebar_state="expanded"
)

# -------------------------
# Load Custom CSS
# -------------------------
def load_css():
    st.markdown(get_custom_css(), unsafe_allow_html=True)

# -------------------------
# Prediction Helper Functions
# -------------------------
def predict_dropout(student_data):
    """Predict dropout probability and risk level."""
    feature_values = [
        student_data['age_at_enrollment'],
        student_data['mothers_qualification'],
        student_data['fathers_qualification'],
        student_data['debtor'],
        student_data['tuition_fees_up_to_date'],
        student_data['scholarship_holder'],
        student_data['cu_1st_sem_enrolled'],
        student_data['cu_1st_sem_approved'],
        student_data['cu_1st_sem_grade'],
        student_data['cu_1st_sem_without_eval'],
        student_data['cu_2nd_sem_enrolled'],
        student_data['cu_2nd_sem_approved'],
        student_data['cu_2nd_sem_grade'],
        student_data['cu_2nd_sem_without_eval']
    ]
    
    X = np.array(feature_values).reshape(1, -1)
    probability = model.predict_proba(X)[0][1]
    
    if probability < 0.3:
        risk_level = "Low Risk"
    elif probability < 0.6:
        risk_level = "Medium Risk"
    else:
        risk_level = "High Risk"
    
    reason = determine_reason(student_data)
    return probability, risk_level, reason

def determine_reason(student_data):
    """Determine the main reason for dropout risk."""
    reasons = []
    
    if student_data['cu_1st_sem_approved'] < student_data['cu_1st_sem_enrolled'] * 0.5:
        reasons.append("Academic Issue")
    if student_data['cu_2nd_sem_approved'] < student_data['cu_2nd_sem_enrolled'] * 0.5:
        reasons.append("Academic Issue")
    if student_data['cu_1st_sem_grade'] < 10 or student_data['cu_2nd_sem_grade'] < 10:
        reasons.append("Academic Issue")
    
    if student_data['debtor'] == 1:
        reasons.append("Financial Issue")
    if student_data['tuition_fees_up_to_date'] == 0:
        reasons.append("Financial Issue")
        
    
    if student_data['mothers_qualification'] < 10 or student_data['fathers_qualification'] < 10:
        reasons.append("Demographic Influence")
    
    if "Academic Issue" in reasons:
        return "Academic Issue"
    elif "Financial Issue" in reasons:
        return "Financial Issue"
    elif "Demographic Influence" in reasons:
        return "Demographic Influence"
    else:
        return "Demographic Influence"

# -------------------------
# Sign In Function
# -------------------------
def sign_in():
    load_css()
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("""
        <div class="auth-card">
            <div class="auth-title">🎓 Student Support System</div>
            <div class="auth-subtitle">Sign in to access your dashboard</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.container():
            st.markdown('<div class="card-gradient">', unsafe_allow_html=True)
            
            username = st.text_input("👤 Username", key="signin_username", placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", key="signin_password", placeholder="Enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("🚀 Sign In", use_container_width=True, type="primary"):
                    if username and password:
                        success, user_data = authenticate_user(username, password)
                        if success:
                            st.session_state["logged_in"] = True
                            st.session_state["user"] = user_data
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Invalid username or password!")
                    else:
                        st.warning("⚠️ Please enter both username and password.")
            
            with col_btn2:
                if st.button("📝 Create Account", use_container_width=True):
                    st.session_state["page"] = "signup"
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Sign Up Function
# -------------------------
def sign_up():
    load_css()
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("""
        <div class="auth-card">
            <div class="auth-title">📝 Create Account</div>
            <div class="auth-subtitle">Join us to manage student success</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.container():
            st.markdown('<div class="card-gradient">', unsafe_allow_html=True)
            
            full_name = st.text_input("👤 Full Name", key="signup_fullname", placeholder="Enter your full name")
            email = st.text_input("📧 Email", key="signup_email", placeholder="Enter your email")
            username = st.text_input("🆔 Username", key="signup_username", placeholder="Choose a username")
            
            col_pass1, col_pass2 = st.columns(2)
            with col_pass1:
                password = st.text_input("🔒 Password", type="password", key="signup_password", placeholder="Create password")
            with col_pass2:
                confirm_password = st.text_input("🔒 Confirm", type="password", key="signup_confirm", placeholder="Confirm password")
            
            role = st.selectbox("🎭 Role", ["teacher", "admin", "counselor"], 
                              format_func=lambda x: f"{'👨‍🏫' if x=='teacher' else '👨‍💼' if x=='admin' else '🧑‍⚕️'} {x.title()}")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("✨ Sign Up", use_container_width=True, type="primary"):
                    if not all([full_name, email, username, password, confirm_password]):
                        st.warning("⚠️ Please fill in all fields.")
                    elif password != confirm_password:
                        st.error("❌ Passwords do not match!")
                    elif len(password) < 4:
                        st.error("❌ Password must be at least 4 characters.")
                    elif "@" not in email or "." not in email:
                        st.error("❌ Please enter a valid email address.")
                    else:
                        success, message = create_user(username, email, password, full_name, role)
                        if success:
                            st.success(f"✅ {message}")
                            st.balloons()
                            st.session_state["page"] = "signin"
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
            
            with col_btn2:
                if st.button("⬅️ Back to Sign In", use_container_width=True):
                    st.session_state["page"] = "signin"
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Dashboard Function
# -------------------------
def dashboard():
    load_css()
    
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 20px;">
            <h2 style="color: white;">🎓 EduSupport AI</h2>
        </div>
        """, unsafe_allow_html=True)
        
        user = st.session_state.get("user", {})
        st.markdown(f"""
        <div style="background: rgba(255,255,255,0.1); border-radius: 15px; padding: 20px; margin: 10px 0;">
            <h3 style="color: white; margin: 0;">👤 {user.get('full_name', 'User')}</h3>
            <p style="color: rgba(255,255,255,0.7); margin: 5px 0;">
                {'👨‍🏫' if user.get('role')=='teacher' else '👨‍💼' if user.get('role')=='admin' else '🧑‍⚕️'} {user.get('role', 'teacher').title()}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("<p style='color: rgba(255,255,255,0.7); font-size: 12px;'>NAVIGATION</p>", unsafe_allow_html=True)
        
        selected_section = st.radio(
            "",
            ["📊 Overview", "➕ Add Student", "✅ Low Risk", "⚠️ Medium Risk", "🚨 High Risk"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["user"] = None
            st.session_state["page"] = "signin"
            st.rerun()
    
    # Main Content
    st.markdown(f"""
    <div style="background: white; border-radius: 20px; padding: 20px 30px; margin-bottom: 20px; box-shadow: 0 5px 20px rgba(0,0,0,0.1); text-align: center;">
        <h1 style="margin: 0; color: #1a1a2e; font-size: 2.1rem; font-weight: 700; line-height: 1.2;">🎓 AI-Based Early Warning and Intervention System<br><span style='font-size:1.2rem; font-weight:400;'>to Identify Students Needing Attention and Dropout Risk</span></h1>
        <p style="color: #666; margin: 5px 0 0 0;">Welcome back, <strong>{user.get('full_name', 'User')}</strong>! Here's your student analytics dashboard.</p>
    </div>
    """, unsafe_allow_html=True)

    # ---------------- Overview Section ----------------
    if selected_section == "📊 Overview":
        render_overview()
    elif selected_section == "➕ Add Student":
        render_add_student()
    elif selected_section == "✅ Low Risk":
        render_low_risk()
    elif selected_section == "⚠️ Medium Risk":
        render_medium_risk()
    elif selected_section == "🚨 High Risk":
        render_high_risk()

# -------------------------
# Dashboard Sections
# -------------------------
def render_overview():
    """Render the overview section."""
    risk_counts = get_risk_counts()
    total = get_total_students()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📚 Total Students</div>
            <div class="metric-number">{total}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card-green">
            <div class="metric-label">✅ Low Risk</div>
            <div class="metric-number">{risk_counts.get("Low Risk", 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card-yellow">
            <div class="metric-label">⚠️ Medium Risk</div>
            <div class="metric-number">{risk_counts.get("Medium Risk", 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card-red">
            <div class="metric-label">🚨 High Risk</div>
            <div class="metric-number">{risk_counts.get("High Risk", 0)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if total == 0:
        st.markdown("""
        <div class="info-box">
            <h3>📝 No Students Yet</h3>
            <p>Add students using the "➕ Add Student" section to see analytics and predictions.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        col1, col2 = st.columns([1, 1.5])
        
        with col1:
            st.markdown("""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e; margin-bottom: 15px;">📈 Risk Distribution</h3>
            </div>
            """, unsafe_allow_html=True)
            
            if risk_counts:
                fig, ax = plt.subplots(figsize=(8, 8))
                labels = list(risk_counts.keys())
                sizes = list(risk_counts.values())
                colors = ['#38ef7d', '#F2C94C', '#eb3349']
                explode = [0.05] * len(labels)
                
                wedges, texts, autotexts = ax.pie(
                    sizes, labels=labels, autopct="%1.1f%%", 
                    colors=colors[:len(labels)], explode=explode[:len(labels)],
                    shadow=True, startangle=90
                )
                
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
                    autotext.set_fontsize(12)
                
                ax.axis('equal')
                fig.patch.set_alpha(0)
                st.pyplot(fig)
        
        with col2:
            st.markdown("""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e; margin-bottom: 15px;">📋 Recent Students</h3>
            </div>
            """, unsafe_allow_html=True)
            
            students = get_all_students()
            if students:
                df = pd.DataFrame(students)[['student_id', 'student_name', 'probability', 'risk_level', 'reason']]
                df['probability'] = (df['probability'] * 100).round(1).astype(str) + '%'
                df.columns = ['ID', 'Name', 'Risk %', 'Status', 'Factor']
                st.dataframe(df, use_container_width=True, height=350)

def render_add_student():
    """Render the add student form."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">➕ Add New Student</h2>
        <p style="color: #666;">Enter student details to predict dropout risk using AI</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    with st.form("add_student_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""<div class="info-box"><h4 style="margin: 0 0 15px 0;">👤 Basic Information</h4></div>""", unsafe_allow_html=True)
            student_name = st.text_input("Student Name *", placeholder="Enter full name")
            student_id = st.text_input("Student ID *", placeholder="Enter unique ID")
            age = st.slider("Age at Enrollment", min_value=16, max_value=60, value=18)
            
            st.markdown("""<div class="info-box"><h4 style="margin: 0 0 15px 0;">👨‍👩‍👧 Parent Qualifications</h4></div>""", unsafe_allow_html=True)
            mothers_qual = st.slider("Mother's Qualification", min_value=1, max_value=40, value=20)
            fathers_qual = st.slider("Father's Qualification", min_value=1, max_value=40, value=20)
            
            st.markdown("""<div class="info-box"><h4 style="margin: 0 0 15px 0;">💰 Financial Status</h4></div>""", unsafe_allow_html=True)
            debtor = st.selectbox("Is Debtor?", [("No", 0), ("Yes", 1)], format_func=lambda x: f"{'✅' if x[1]==0 else '❌'} {x[0]}")
            fees_updated = st.selectbox("Tuition Fees Up to Date?", [("Yes", 1), ("No", 0)], format_func=lambda x: f"{'✅' if x[1]==1 else '❌'} {x[0]}")
            scholarship = st.selectbox("Scholarship Holder?", [("No", 0), ("Yes", 1)], format_func=lambda x: f"{'🎓' if x[1]==1 else '➖'} {x[0]}")
        
        with col2:
            st.markdown("""<div class="success-box"><h4 style="margin: 0 0 15px 0;">📚 1st Semester Performance</h4></div>""", unsafe_allow_html=True)
            cu_1_enrolled = st.number_input("Units Enrolled", min_value=0, max_value=30, value=6, key="cu1_e")
            cu_1_approved = st.number_input("Units Approved", min_value=0, max_value=30, value=5, key="cu1_a")
            cu_1_grade = st.slider("Average Grade", min_value=0.0, max_value=20.0, value=12.0, key="cu1_g")
            cu_1_without_eval = st.number_input("Units Without Evaluation", min_value=0, max_value=30, value=0, key="cu1_w")
            
            st.markdown("""<div class="warning-box"><h4 style="margin: 0 0 15px 0;">📖 2nd Semester Performance</h4></div>""", unsafe_allow_html=True)
            cu_2_enrolled = st.number_input("Units Enrolled", min_value=0, max_value=30, value=6, key="cu2_e")
            cu_2_approved = st.number_input("Units Approved", min_value=0, max_value=30, value=5, key="cu2_a")
            cu_2_grade = st.slider("Average Grade", min_value=0.0, max_value=20.0, value=12.0, key="cu2_g")
            cu_2_without_eval = st.number_input("Units Without Evaluation", min_value=0, max_value=30, value=0, key="cu2_w")
        
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🔮 Predict & Add Student", use_container_width=True, type="primary")
        
        if submitted:
            if not student_name or not student_id:
                st.error("❌ Please fill in Student Name and Student ID!")
            else:
                student_data = {
                    'student_name': student_name,
                    'student_id': student_id,
                    'age_at_enrollment': age,
                    'mothers_qualification': mothers_qual,
                    'fathers_qualification': fathers_qual,
                    'debtor': debtor[1],
                    'tuition_fees_up_to_date': fees_updated[1],
                    'scholarship_holder': scholarship[1],
                    'cu_1st_sem_enrolled': cu_1_enrolled,
                    'cu_1st_sem_approved': cu_1_approved,
                    'cu_1st_sem_grade': cu_1_grade,
                    'cu_1st_sem_without_eval': cu_1_without_eval,
                    'cu_2nd_sem_enrolled': cu_2_enrolled,
                    'cu_2nd_sem_approved': cu_2_approved,
                    'cu_2nd_sem_grade': cu_2_grade,
                    'cu_2nd_sem_without_eval': cu_2_without_eval
                }
                
                probability, risk_level, reason = predict_dropout(student_data)
                success, message = add_student(student_data, probability, risk_level, reason)
                
                if success:
                    st.balloons()
                    st.success(f"✅ {message}")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">🎯 Dropout Probability</div>
                            <div class="metric-number">{probability:.1%}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        card_type = 'green' if risk_level == 'Low Risk' else 'yellow' if risk_level == 'Medium Risk' else 'red'
                        st.markdown(f"""
                        <div class="metric-card-{card_type}">
                            <div class="metric-label">⚡ Risk Level</div>
                            <div class="metric-number" style="font-size: 24px;">{risk_level}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col3:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">📋 Main Factor</div>
                            <div class="metric-number" style="font-size: 20px;">{reason}</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.error(f"❌ {message}")

def render_low_risk():
    """Render the low risk students section."""
    students = get_students_by_risk("Low Risk")
    
    st.markdown(f"""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">✅ Low Risk Students</h2>
        <p style="color: #666;">Growth & Placement Focus | Total: <strong>{len(students)}</strong> students</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not students:
        st.markdown("""
        <div class="success-box">
            <h3>🎉 No Low Risk Students</h3>
            <p>Add students to see them categorized by risk level.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<br>", unsafe_allow_html=True)
        student_options = {f"{s['student_id']} - {s['student_name']}": s for s in students}
        selected = st.selectbox("🔍 Select Student", list(student_options.keys()))
        student = student_options[selected]
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="student-card student-card-low">
                <h3 style="color: #1a1a2e; margin-top: 0;">👤 {student['student_name']}</h3>
                <p><strong>🆔 ID:</strong> {student['student_id']}</p>
                <p><strong>📊 Risk Score:</strong> {student['probability']:.1%}</p>
                <p><span class="risk-badge risk-low">{student['risk_level']}</span></p>
                <p><strong>📋 Factor:</strong> {student['reason']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="success-box">
                <h3 style="margin-top: 0;">🚀 Recommended Growth Plan</h3>
                <ul style="color: #333;">
                    <li>✅ Eligible for <strong>Placement Preparation Program</strong></li>
                    <li>✅ Recommend <strong>Advanced Skill Courses</strong></li>
                    <li>✅ Encourage <strong>Competitive Exam / Certification</strong></li>
                    <li>✅ Consider for <strong>Leadership Roles</strong></li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("✅ Mark Reviewed", use_container_width=True, type="primary"):
                st.success("✅ Student marked as reviewed!")
        with col2:
            if st.button("🗑️ Delete", use_container_width=True):
                success, msg = delete_student(student['student_id'])
                if success:
                    st.success(msg)
                    st.rerun()

def render_medium_risk():
    """Render the medium risk students section."""
    students = get_students_by_risk("Medium Risk")
    
    st.markdown(f"""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">⚠️ Medium Risk Students</h2>
        <p style="color: #666;">Needs Attention | Total: <strong>{len(students)}</strong> students</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not students:
        st.markdown("""
        <div class="warning-box">
            <h3>📝 No Medium Risk Students</h3>
            <p>Currently no students are in the medium risk category.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<br>", unsafe_allow_html=True)
        student_options = {f"{s['student_id']} - {s['student_name']}": s for s in students}
        selected = st.selectbox("🔍 Select Student", list(student_options.keys()))
        student = student_options[selected]
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="student-card student-card-medium">
                <h3 style="color: #1a1a2e; margin-top: 0;">👤 {student['student_name']}</h3>
                <p><strong>🆔 ID:</strong> {student['student_id']}</p>
                <p><strong>📊 Risk Score:</strong> {student['probability']:.1%}</p>
                <p><span class="risk-badge risk-medium">{student['risk_level']}</span></p>
                <p><strong>📋 Factor:</strong> {student['reason']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            reason = student['reason']
            if reason == "Academic Issue":
                intervention = "<h3>📚 Academic Support</h3><ul><li>📖 Academic Mentor</li><li>📝 Weekly AI Assessment</li><li>👥 Study Groups</li></ul>"
            elif reason == "Financial Issue":
                intervention = "<h3>💰 Financial Support</h3><ul><li>📋 Fee Payment Review</li><li>🎓 Scholarship Check</li><li>💼 Part-time Options</li></ul>"
            else:
                intervention = "<h3>🤝 General Support</h3><ul><li>🗣️ Counseling</li><li>👥 Peer Mentor</li><li>📱 Regular Check-ins</li></ul>"
            st.markdown(f'<div class="warning-box">{intervention}</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("✅ Intervention Done", use_container_width=True, type="primary"):
                st.success("✅ Intervention marked as completed!")
        with col2:
            if st.button("🗑️ Delete", use_container_width=True):
                success, msg = delete_student(student['student_id'])
                if success:
                    st.success(msg)
                    st.rerun()

def render_high_risk():
    """Render the high risk students section."""
    students = get_students_by_risk("High Risk")
    
    st.markdown(f"""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🚨 High Risk Students</h2>
        <p style="color: #666;">Immediate Action Required | Total: <strong>{len(students)}</strong> students</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not students:
        st.markdown("""
        <div class="danger-box">
            <h3>✅ No High Risk Students</h3>
            <p>Great! Currently no students require immediate intervention.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div class="danger-box">
            <h3 style="margin: 0;">⚠️ ATTENTION REQUIRED</h3>
            <p style="margin: 5px 0 0 0;">These students need immediate intervention to prevent dropout.</p>
        </div>
        """, unsafe_allow_html=True)
        
        student_options = {f"{s['student_id']} - {s['student_name']}": s for s in students}
        selected = st.selectbox("🔍 Select Student", list(student_options.keys()))
        student = student_options[selected]
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="student-card student-card-high">
                <h3 style="color: #1a1a2e; margin-top: 0;">🚨 {student['student_name']}</h3>
                <p><strong>🆔 ID:</strong> {student['student_id']}</p>
                <p><strong>📊 Risk Score:</strong> <span style="color: #eb3349; font-weight: bold;">{student['probability']:.1%}</span></p>
                <p><span class="risk-badge risk-high">{student['risk_level']}</span></p>
                <p><strong>📋 Factor:</strong> {student['reason']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            reason = student['reason']
            if "Academic" in reason:
                intervention = "<h3>🎓 URGENT: Academic</h3><ul><li>🆘 1-on-1 Tutoring</li><li>📚 AI Learning Platform</li><li>📞 Parent Meeting</li></ul>"
            elif "Financial" in reason:
                intervention = "<h3>💵 URGENT: Financial</h3><ul><li>🆘 Financial Aid Review</li><li>🎓 Scholarship Help</li><li>💼 Work-Study Program</li></ul>"
            else:
                intervention = "<h3>🏠 URGENT: Support</h3><ul><li>🆘 Counseling Session</li><li>👥 Mentor Assignment</li><li>📞 Family Outreach</li></ul>"
            st.markdown(f'<div class="danger-box">{intervention}</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("✅ Intervention Done", use_container_width=True, type="primary"):
                st.success("✅ Intervention marked as completed!")
        with col2:
            if st.button("🗑️ Delete", use_container_width=True):
                success, msg = delete_student(student['student_id'])
                if success:
                    st.success(msg)
                    st.rerun()

# -------------------------
# Main Application Entry
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "page" not in st.session_state:
    st.session_state["page"] = "signin"

if "user" not in st.session_state:
    st.session_state["user"] = None

if st.session_state["logged_in"]:
    dashboard()
else:
    if st.session_state["page"] == "signup":
        sign_up()
    else:
        sign_in()
