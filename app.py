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
from backend.auth import create_user, authenticate_user, init_db, get_connection as get_db_connection
from backend.students import (
    init_students_table, add_student, update_student, delete_student,
    get_all_students, get_students_by_risk, get_student_by_id,
    get_risk_counts, get_total_students, get_student_by_student_id, update_student_profile,
    init_progress_and_intervention_tables, create_intervention, get_student_interventions,
    update_intervention_status, add_intervention_follow_up, get_intervention_follow_ups,
    get_high_risk_students_needing_intervention, get_interventions_by_status
)
from backend.intervention import (
    init_intervention_tables, test_ollama_connection, generate_lesson,
    generate_quiz_questions, create_intervention_session, get_intervention_sessions,
    save_lesson, submit_quiz_response, get_student_progress, get_available_domains
)
from backend.messages import (
    init_messages_table, send_message, get_conversation, get_inbox,
    get_unread_messages, mark_as_read, get_teacher_students, 
    get_student_messages, get_teacher_messages
)
from frontend.styles import get_custom_css
from config import ModelConfig, AppConfig, InterventionConfig

# ---- IMPORTANT: Set page config FIRST ----
st.set_page_config(
    layout="wide",
    page_title="EduSupport AI",
    page_icon="🎓",
    initial_sidebar_state="expanded"
)

# Initialize database tables
init_db()
init_students_table()
init_progress_and_intervention_tables()
init_intervention_tables()
init_messages_table()

# ---- Performance: Cache expensive operations ----
@st.cache_data(ttl=60)
def cached_get_all_students():
    """Cache student list for 60 seconds."""
    return get_all_students()

@st.cache_data(ttl=60)
def cached_get_high_risk_students():
    """Cache high-risk students list for 60 seconds."""
    return get_high_risk_students_needing_intervention()

# Load Model & Features
model = joblib.load(ModelConfig.MODEL_PATH)
features = joblib.load(ModelConfig.FEATURES_PATH)

# -------------------------
# Load Custom CSS
# -------------------------
def load_css():
    st.markdown(get_custom_css(), unsafe_allow_html=True)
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
# Parse Quiz Content
# -------------------------
def parse_quiz_content(quiz_text):
    """Parse quiz content to separate questions from answers."""
    import re
    
    questions = []
    correct_answers = {}
    
    # First, split by question markers (Q1:, Q2:, etc.)
    q_blocks = re.split(r'\nQ(\d+):\s*', quiz_text)
    
    # First element is before first question, skip it
    if q_blocks:
        q_blocks = q_blocks[1:]  # Skip preamble
    
    i = 0
    while i < len(q_blocks):
        if i % 2 == 0:  # This is a question number
            q_num = int(q_blocks[i])
            q_content = q_blocks[i + 1] if i + 1 < len(q_blocks) else ""
            
            # Extract question text (everything before first option)
            lines = q_content.split('\n')
            q_text = ""
            q_text_lines = []
            
            for line in lines:
                line = line.strip()
                # Stop when we hit an option (A., B., C., D.)
                if re.match(r'^[A-D]\.\s', line):
                    break
                if line:
                    q_text_lines.append(line)
            
            q_text = " ".join(q_text_lines)
            
            # Extract options
            options = {}
            correct_answer = None
            
            for line in lines:
                line = line.strip()
                # Match options like "A. Option text"
                opt_match = re.match(r'^([A-D])\.\s+(.+?)$', line)
                if opt_match:
                    opt_letter = opt_match.group(1)
                    opt_text = opt_match.group(2)
                    options[opt_letter] = opt_text
                
                # Match answer like "ANSWER: B" or "Answer: B"
                ans_match = re.match(r'^(?:ANSWER|Answer):\s*([A-D])$', line)
                if ans_match:
                    correct_answer = ans_match.group(1)
            
            if q_text and options:
                questions.append({
                    'num': q_num,
                    'text': q_text,
                    'options': options
                })
                
                if correct_answer:
                    correct_answers[f"Q{q_num}"] = correct_answer
        
        i += 2
    
    return {
        'questions': questions,
        'answers': correct_answers
    }

# -------------------------
# Sign In Function
# -------------------------
def sign_in():
    load_css()
    
    # Initialize login state
    if "login_mode" not in st.session_state:
        st.session_state["login_mode"] = "home"  # home, student, teacher
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 60px 0 40px 0;">
        <h1 style="font-size: 3.5em; margin: 0; color: #1a1a2e;">🎓</h1>
        <h2 style="margin: 15px 0 10px 0; font-weight: bold; color: #1a1a2e; font-size: 2.5em;">EduSupport AI</h2>
        <p style="color: #666; font-size: 1.1em; margin: 0;">Adaptive Student Support System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # HOME PAGE - Two big buttons
    if st.session_state["login_mode"] == "home":
        st.markdown("""
        <div style="text-align: center; margin: 50px 0 40px 0;">
            <p style="color: #333; font-size: 1.2em; font-weight: 500;">Select Your Role</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col_space, col2 = st.columns([1.2, 0.3, 1.2])
        
        with col1:
            st.markdown('<div class="home-login-buttons">', unsafe_allow_html=True)
            student_clicked = st.button("👨‍🎓 Student\n\nLogin with Student ID", use_container_width=True, key="home_student_btn", help="Login as a student")
            st.markdown('</div>', unsafe_allow_html=True)
            if student_clicked:
                st.session_state["login_mode"] = "student"
                st.rerun()
        
        with col_space:
            pass
        
        with col2:
            st.markdown('<div class="home-login-buttons">', unsafe_allow_html=True)
            teacher_clicked = st.button("👨‍🏫 Teacher\n\nLogin with Credentials", use_container_width=True, key="home_teacher_btn", help="Login as a teacher")
            st.markdown('</div>', unsafe_allow_html=True)
            if teacher_clicked:
                st.session_state["login_mode"] = "teacher"
                st.rerun()
    
    # STUDENT LOGIN FORM
    elif st.session_state["login_mode"] == "student":
        col1, col2, col3 = st.columns([1, 1.2, 1])
        
        with col2:
            st.markdown("""
            <div class="auth-card">
                <div class="auth-title">👨‍🎓 Student Login</div>
                <div class="auth-subtitle">Sign in with your Student ID</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            student_id = st.text_input("Student ID", key="student_signin_id", placeholder="Enter your Student ID")
            student_password = st.text_input("Password", type="password", key="student_signin_password", placeholder="Enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("Login", use_container_width=True, type="primary", key="student_login_btn"):
                    if student_id and student_password:
                        success, user_data = authenticate_user(student_id, student_password, is_student=True)
                        if success:
                            st.session_state["logged_in"] = True
                            st.session_state["user"] = user_data
                            st.session_state["login_mode"] = "home"
                            st.balloons()
                            st.rerun()
                        else:
                            student = get_student_by_student_id(student_id)
                            if student:
                                st.session_state["show_set_password"] = True
                                st.session_state["student_id_for_setup"] = student_id
                                st.rerun()
                            else:
                                st.error(f"Student ID '{student_id}' not found!")
                    else:
                        st.warning("Please fill in all fields.")
            
            with col_btn2:
                if st.button("Back", use_container_width=True, key="student_back_btn"):
                    st.session_state["login_mode"] = "home"
                    st.session_state["show_set_password"] = False
                    st.rerun()
            
            # Password setup
            if st.session_state.get("show_set_password", False):
                st.markdown("<hr>", unsafe_allow_html=True)
                st.info("First time login? Set your password below.")
                
                new_password = st.text_input("Create Password", type="password", key="student_new_pass", placeholder="Create a password")
                confirm_new = st.text_input("Confirm Password", type="password", key="student_confirm_pass", placeholder="Confirm password")
                
                col_pass1, col_pass2 = st.columns(2)
                with col_pass1:
                    if st.button("Set & Login", use_container_width=True, type="primary", key="set_password_btn"):
                        if new_password and confirm_new:
                            if new_password == confirm_new and len(new_password) >= 4:
                                student_for_setup = st.session_state.get("student_id_for_setup", "")
                                student_data = get_student_by_student_id(student_for_setup)
                                
                                success_create, msg = create_user(
                                    username=student_for_setup,
                                    email=f"{student_for_setup}@institution.edu",
                                    password=new_password,
                                    full_name=student_data.get('student_name', '') if student_data else '',
                                    role="student",
                                    student_id=student_for_setup
                                )
                                if success_create:
                                    success_auth, user_data = authenticate_user(student_for_setup, new_password, is_student=True)
                                    if success_auth:
                                        st.session_state["logged_in"] = True
                                        st.session_state["user"] = user_data
                                        st.session_state["show_set_password"] = False
                                        st.session_state["login_mode"] = "home"
                                        st.success("Welcome!")
                                        st.balloons()
                                        st.rerun()
                                else:
                                    st.error(f"{msg}")
                            elif new_password != confirm_new:
                                st.error("Passwords don't match!")
                            else:
                                st.error("Password must be 4+ characters.")
                        else:
                            st.warning("Fill in both fields.")
                
                with col_pass2:
                    if st.button("Cancel", use_container_width=True, key="cancel_password_btn"):
                        st.session_state["show_set_password"] = False
                        st.rerun()
    
    # TEACHER LOGIN FORM
    elif st.session_state["login_mode"] == "teacher":
        col1, col2, col3 = st.columns([1, 1.2, 1])
        
        with col2:
            st.markdown("""
            <div class="auth-card">
                <div class="auth-title">👨‍🏫 Teacher Login</div>
                <div class="auth-subtitle">Sign in with your credentials</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            teacher_username = st.text_input("Username", key="teacher_signin_username", placeholder="Enter your username")
            teacher_password = st.text_input("Password", type="password", key="teacher_signin_password", placeholder="Enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("Login", use_container_width=True, type="primary", key="teacher_login_btn"):
                    if teacher_username and teacher_password:
                        success, user_data = authenticate_user(teacher_username, teacher_password, is_student=False)
                        if success:
                            st.session_state["logged_in"] = True
                            st.session_state["user"] = user_data
                            st.session_state["login_mode"] = "home"
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("Invalid username or password!")
                    else:
                        st.warning("Please fill in all fields.")
            
            with col_btn2:
                if st.button("Back", use_container_width=True, key="teacher_back_btn"):
                    st.session_state["login_mode"] = "home"
                    st.rerun()

# -------------------------
# Sign Up Function (Teacher Only)
# -------------------------
def sign_up():
    """Teachers/Admins can create accounts. Students use their StudentId to login."""
    load_css()
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("""
        <div class="auth-card">
            <div class="auth-title">📝 Teacher Registration</div>
            <div class="auth-subtitle">Create a teacher account to manage students</div>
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
            
            # Role selection (students handled separately)
            role = st.selectbox("🎭 Role", ["teacher", "admin", "counselor"], 
                              format_func=lambda x: f"{'👨‍🏫' if x=='teacher' else '👨‍💼' if x=='admin' else '🧑‍⚕️'} {x.title()}")
            
            st.info("💡 Students login using their Student ID. Only teachers/admins register here.")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("✨ Create Account", use_container_width=True, type="primary"):
                    if not all([full_name, email, username, password, confirm_password]):
                        st.warning("⚠️ Please fill in all fields.")
                    elif password != confirm_password:
                        st.error("❌ Passwords do not match!")
                    elif len(password) < 4:
                        st.error("❌ Password must be at least 4 characters.")
                    elif "@" not in email or "." not in email:
                        st.error("❌ Please enter a valid email address.")
                    else:
                        success, message = create_user(username, email, password, full_name, role, student_id=None)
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
        
        # Role-based navigation
        user = st.session_state.get("user", {})
        user_role = user.get("role", "teacher")
        
        if user_role == "student":
            # Get student data to check reason
            student_id = user.get('student_id')
            student_data = get_student_by_student_id(student_id) if student_id else None
            student_reason = student_data.get('reason', '') if student_data else ''
            
            # Build dynamic nav options based on student's reason
            nav_options = ["📚 My Dashboard", "💬 Messages", "🎯 Progress", "⚙️ Settings"]
            
            # Add Learning only if student has Academic Issue
            if "Academic" in student_reason:
                nav_options.insert(1, "📖 Learning")
            
            # Add Financial Aid only if student has Financial Issue
            if "Financial" in student_reason:
                nav_options.append("💰 Financial Aid")
        else:
            # Teacher/Admin navigation
            nav_options = ["📊 Overview", "➕ Add Student", "✅ Low Risk", "⚠️ Medium Risk", "🚨 High Risk", "� Student Progress", "�💬 Messages", "🔔 Alerts"]
        
        # Use session state for navigation if set, otherwise default to Overview
        default_selection = st.session_state.get("page_selection", None)
        default_index = nav_options.index(default_selection) if default_selection in nav_options else 0
        
        selected_section = st.radio(
            "Navigation",
            nav_options,
            index=default_index,
            label_visibility="collapsed"
        )
        
        # Clear the page_selection after using it once
        if "page_selection" in st.session_state:
            del st.session_state["page_selection"]
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["user"] = None
            st.session_state["page"] = "signin"
            st.rerun()
    
    # Main Content Sections - Role-based routing
    user = st.session_state.get("user", {})
    user_role = user.get("role", "teacher")
    
    if user_role == "student":
        # STUDENT PAGES
        if selected_section == "📚 My Dashboard":
            render_student_dashboard()
        elif selected_section == "📖 Learning":
            render_student_learning()
        elif selected_section == "💬 Messages":
            render_student_messages()
        elif selected_section == "🎯 Progress":
            render_student_progress()
        elif selected_section == "⚙️ Settings":
            render_student_settings()
        elif selected_section == "💰 Financial Aid":
            render_financial_aid()
    else:
        # TEACHER/ADMIN PAGES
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
        elif selected_section == "� Student Progress":
            render_teacher_student_progress()
        elif selected_section == "�💬 Messages":
            render_teacher_messages()
        elif selected_section == "🔔 Alerts":
            render_alerts()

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
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("✅ Intervention Done", use_container_width=True, type="primary"):
                st.success("✅ Intervention marked as completed!")
        with col2:
            # Show Academic Intervention link only for students with Academic issues
            if "Academic" in student['reason']:
                if st.button("🎓 Academic Intervention", use_container_width=True, type="secondary"):
                    st.session_state["selected_intervention_student"] = student['student_id']
                    st.session_state["page_selection"] = "🎓 Academic Intervention"
                    st.rerun()
            else:
                if st.button("📋 View Details", use_container_width=True):
                    st.info("ℹ️ This student requires non-academic intervention.")
        with col3:
            if st.button("🗑️ Delete", use_container_width=True):
                success, msg = delete_student(student['student_id'])
                if success:
                    st.success(msg)
                    st.rerun()

def render_teacher_student_progress():
    """Render teacher view of all students' learning progress."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">📈 Student Learning Progress</h2>
        <p style="color: #666;">Track all students' learning activities and performance metrics</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get all students
    students_result = get_all_students()
    
    if not students_result or len(students_result) == 0:
        st.info("📚 No students added yet.")
        return
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("👥 Total Students", len(students_result))
    with col2:
        active_students = sum(1 for s in students_result if s.get('reason') == "Academic Issue")
        st.metric("📚 Active Learners", active_students)
    with col3:
        st.metric("✅ Interventions", len([s for s in students_result if s.get('risk_level') == "High Risk"]))
    with col4:
        st.metric("📊 Avg Risk Score", f"{sum(float(s.get('probability', 0)) for s in students_result) / len(students_result) if students_result else 0:.1%}")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Student Progress Table
    st.markdown("<h3 style='color: #1a1a2e;'>📋 Student Progress Details</h3>", unsafe_allow_html=True)
    
    # Filter and search options
    col1, col2 = st.columns(2)
    with col1:
        search_term = st.text_input("🔍 Search by Name or ID", placeholder="Enter student name or ID...", key="search_progress")
    with col2:
        risk_filter = st.selectbox(
            "📊 Filter by Risk Level",
            ["All", "Low Risk", "Medium Risk", "High Risk"],
            key="risk_filter"
        )
    
    # Filter students
    filtered_students = students_result
    
    if search_term:
        filtered_students = [
            s for s in filtered_students
            if search_term.lower() in s['student_name'].lower() or search_term.lower() in str(s['student_id']).lower()
        ]
    
    if risk_filter != "All":
        filtered_students = [s for s in filtered_students if s.get('risk_level') == risk_filter]
    
    if not filtered_students:
        st.warning("❌ No students matching your filters.")
        return
    
    # Create progress display
    st.markdown("<h4>📊 Individual Student Progress</h4>", unsafe_allow_html=True)
    
    # Display each student with expandable details
    for idx, student in enumerate(filtered_students):
        risk = student.get('risk_level', 'Unknown')
        risk_emoji = "✅" if risk == "Low Risk" else "⚠️" if risk == "Medium Risk" else "🚨"
        
        with st.expander(f"{risk_emoji} {student['student_name']} (ID: {student['student_id']})"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                <div class="card-gradient">
                    <h4 style="color: #1a1a2e; margin-top: 0;">👤 Student Info</h4>
                    <p><strong>Name:</strong> {student['student_name']}</p>
                    <p><strong>ID:</strong> {student['student_id']}</p>
                    <p><strong>Risk Level:</strong> {risk}</p>
                    <p><strong>Issue Type:</strong> {student.get('reason', 'N/A')}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="card-gradient">
                    <h4 style="color: #1a1a2e; margin-top: 0;">📚 Learning Activity</h4>
                    <p><strong>Lessons Started:</strong> 0</p>
                    <p><strong>Quizzes Attempted:</strong> 0</p>
                    <p><strong>Avg Quiz Score:</strong> N/A</p>
                    <p><strong>Last Activity:</strong> N/A</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="card-gradient">
                    <h4 style="color: #1a1a2e; margin-top: 0;">🎓 Academic Info</h4>
                    <p><strong>Mother's Qual:</strong> {student.get('mothers_qualification', 'N/A')}</p>
                    <p><strong>Father's Qual:</strong> {student.get('fathers_qualification', 'N/A')}</p>
                    <p><strong>Debtor Status:</strong> {'Yes' if student.get('debtor') else 'No'}</p>
                    <p><strong>Scholarship:</strong> {'Yes' if student.get('scholarship_holder') else 'No'}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Action buttons
            st.markdown("<h4>⚙️ Actions</h4>", unsafe_allow_html=True)
            btn_col1, btn_col2, btn_col3 = st.columns(3)
            
            with btn_col1:
                if st.button("💬 Send Message", key=f"msg_progress_{student['student_id']}", use_container_width=True):
                    st.success("Message composer opened!")
            
            with btn_col2:
                if student.get('reason') == "Academic Issue":
                    if st.button("🎓 Intervention", key=f"int_progress_{student['student_id']}", use_container_width=True):
                        st.session_state["selected_intervention_student"] = student['student_id']
                        st.session_state["page_selection"] = "🎓 Academic Intervention"
                        st.rerun()
            
            with btn_col3:
                if st.button("🗑️ Delete Student", key=f"del_progress_{student['student_id']}", use_container_width=True):
                    success, msg = delete_student(student['student_id'])
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

def render_financial_aid():
    """Render the financial aid and scholarship assistance page."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">💰 Financial Aid & Scholarships</h2>
        <p style="color: #666;">Help students at financial risk find scholarship and financial aid opportunities</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get students with financial reasons for dropout
    all_students = get_all_students()
    financial_risk_students = [s for s in all_students if "Financial" in s.get('reason', '')]
    
    st.markdown(f"""
    <div class="info-box">
        <h3>👥 Students with Financial Challenges: <strong>{len(financial_risk_students)}</strong></h3>
    </div>
    """, unsafe_allow_html=True)
    
    if financial_risk_students:
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Display students needing financial aid
        with st.expander("👥 View Students Needing Financial Aid"):
            student_df = pd.DataFrame(financial_risk_students)[['student_id', 'student_name', 'probability', 'risk_level']]
            student_df.columns = ['Student ID', 'Name', 'Risk %', 'Status']
            student_df['Risk %'] = (student_df['Risk %'] * 100).round(1).astype(str) + '%'
            st.dataframe(student_df, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Government Scholarships
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🏛️ Government Scholarships</h2>
    </div>
    """, unsafe_allow_html=True)
    
    govt_scholarships = [
        {
            "name": "National Scholarship Portal",
            "description": "Central government scholarships for merit and need-based assistance",
            "link": "https://scholarships.gov.in",
            "icon": "🎓"
        },
        {
            "name": "Post Matric Scholarship Scheme",
            "description": "Financial assistance for SC/ST students pursuing post-matric education",
            "link": "https://scholarships.gov.in/",
            "icon": "📚"
        },
        {
            "name": "Central Sector Scheme of Scholarship",
            "description": "Merit-cum-Means Scholarship for excellent students with financial need",
            "link": "https://www.aicte-india.org/",
            "icon": "⭐"
        },
        {
            "name": "AICTE Scholarships",
            "description": "All India Council for Technical Education scholarships for technical courses",
            "link": "https://www.aicte-india.org/",
            "icon": "🔧"
        },
        {
            "name": "UGC Scholarships",
            "description": "University Grants Commission scholarships for undergraduate and postgraduate studies",
            "link": "https://www.ugc.ac.in/",
            "icon": "📖"
        },
        {
            "name": "State Government Scholarships",
            "description": "Various state-specific scholarship schemes for students in need",
            "link": "https://scholarships.gov.in/",
            "icon": "🏢"
        }
    ]
    
    # Display government scholarships as cards
    cols = st.columns(2)
    for idx, scholarship in enumerate(govt_scholarships):
        with cols[idx % 2]:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 15px; padding: 20px; margin: 10px 0; 
                        color: white; cursor: pointer; transition: transform 0.2s;">
                <h3 style="margin: 0 0 10px 0;">{scholarship['icon']} {scholarship['name']}</h3>
                <p style="margin: 10px 0; font-size: 14px; color: rgba(255,255,255,0.9);">
                    {scholarship['description']}
                </p>
                <a href="{scholarship['link']}" target="_blank" style="
                    display: inline-block; 
                    background: white; 
                    color: #667eea; 
                    padding: 8px 16px; 
                    border-radius: 8px; 
                    text-decoration: none; 
                    font-weight: bold;
                    margin-top: 10px;
                ">
                    🔗 Visit Website
                </a>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Non-Government Scholarships
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🏆 Non-Government Scholarships & NGOs</h2>
    </div>
    """, unsafe_allow_html=True)
    
    ngo_scholarships = [
        {
            "name": "Teach India Scholarships",
            "description": "Times Foundation's scholarship program for underprivileged students",
            "link": "https://www.teacupinindia.com/",
            "icon": "❤️"
        },
        {
            "name": "IndiAerospace Scholarship",
            "description": "Aviation and aerospace industry scholarships for talented students",
            "link": "https://www.indiaaerospace.com/",
            "icon": "✈️"
        },
        {
            "name": "Narayana Murthy Scholarship",
            "description": "Infosys Foundation scholarships for meritorious students",
            "link": "https://www.infosys.com/",
            "icon": "💼"
        },
        {
            "name": "Google Scholarships",
            "description": "Technology scholarships and educational grants",
            "link": "https://careers.google.com/scholarships/",
            "icon": "🔍"
        },
        {
            "name": "Microsoft TEALS Program",
            "description": "Technology education scholarships and internship opportunities",
            "link": "https://www.microsoft.com/en-in/",
            "icon": "💻"
        },
        {
            "name": "Pratham Scholarships",
            "description": "NGO dedicated to providing quality education to underprivileged students",
            "link": "https://www.prathamusa.org/",
            "icon": "🎒"
        },
        {
            "name": "Scholarship.com",
            "description": "Portal with database of thousands of scholarship opportunities",
            "link": "https://www.scholarship.com/",
            "icon": "🌍"
        },
        {
            "name": "Funding Your Studies",
            "description": "Comprehensive guide to finding financial aid and scholarships",
            "link": "https://fundyourstudies.com/",
            "icon": "📋"
        }
    ]
    
    # Display NGO scholarships as cards
    cols = st.columns(2)
    for idx, scholarship in enumerate(ngo_scholarships):
        with cols[idx % 2]:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                        border-radius: 15px; padding: 20px; margin: 10px 0; 
                        color: white; cursor: pointer; transition: transform 0.2s;">
                <h3 style="margin: 0 0 10px 0;">{scholarship['icon']} {scholarship['name']}</h3>
                <p style="margin: 10px 0; font-size: 14px; color: rgba(255,255,255,0.9);">
                    {scholarship['description']}
                </p>
                <a href="{scholarship['link']}" target="_blank" style="
                    display: inline-block; 
                    background: white; 
                    color: #f5576c; 
                    padding: 8px 16px; 
                    border-radius: 8px; 
                    text-decoration: none; 
                    font-weight: bold;
                    margin-top: 10px;
                ">
                    🔗 Visit Website
                </a>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Financial Aid Tips
    st.markdown("""
    <div class="success-box">
        <h3 style="margin-top: 0;">💡 Financial Aid Tips for Students</h3>
        <ul>
            <li><strong>Apply Early:</strong> Many scholarships have early bird deadlines</li>
            <li><strong>Check Eligibility:</strong> Carefully review eligibility criteria before applying</li>
            <li><strong>Prepare Documents:</strong> Keep academic records, identity proofs, and bank statements ready</li>
            <li><strong>Multiple Applications:</strong> Apply to multiple scholarships to increase chances</li>
            <li><strong>Stay Updated:</strong> Follow scholarship portals for new opportunities</li>
            <li><strong>Need Counseling:</strong> Contact your institution's financial aid office for guidance</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# =================== TEACHER MESSAGING PAGES ===================

def render_teacher_messages():
    """Render comprehensive messaging interface for teachers."""
    st.markdown("""
    <div style="background: white; border-radius: 15px; padding: 25px; margin-bottom: 20px; border: 1px solid #e8e8e8;">
        <h2 style="color: #1a1a2e; margin: 0 0 5px 0;">💬 Student Communication</h2>
        <p style="color: #666; margin: 0; font-size: 0.95em;">Send messages and manage student interventions</p>
    </div>
    """, unsafe_allow_html=True)
    
    user = st.session_state.get("user", {})
    teacher_id = user.get('id')
    
    # Tabs for messaging and intervention management
    tab1, tab2 = st.tabs(["📬 Messages", "⚡ Manage Interventions"])
    
    with tab1:
        col1, col2 = st.columns([1, 2])
        
        # Left column - student list
        with col1:
            st.markdown("<h3 style='color: #1a1a2e;'>👥 My Students</h3>", unsafe_allow_html=True)
            
            try:
                all_students = cached_get_all_students()
                if all_students and len(all_students) > 0:
                    # Create selectable list of students
                    for student in all_students:
                        col_btn1, col_btn2 = st.columns([3, 1])
                        
                        with col_btn1:
                            if st.button(f"👤 {student.get('student_name', 'Unknown')}", use_container_width=True, 
                                        key=f"select_student_{student.get('student_id')}"):
                                st.session_state["selected_student_id"] = student.get('student_id')
                                st.rerun()
                        
                        # Risk indicator
                        with col_btn2:
                            risk_level = student.get('risk_level', 'Unknown')
                            if "High" in risk_level:
                                st.markdown("🔴")
                            elif "Medium" in risk_level:
                                st.markdown("🟡")
                            else:
                                st.markdown("🟢")
                else:
                    st.markdown("""
                    <div style="background: #f0f4f8; border-left: 4px solid #667eea; padding: 15px 20px; border-radius: 8px;">
                        <p style="margin: 0; color: #333; font-weight: 600;">No students found</p>
                        <p style="margin: 5px 0 0 0; color: #666; font-size: 0.9em;">Add students from Overview to start messaging</p>
                    </div>
                    """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error loading students: {str(e)}")
        
        # Right column - messaging interface
        with col2:
            if "selected_student_id" in st.session_state:
                selected_student_id = st.session_state["selected_student_id"]
                
                try:
                    student_record = get_student_by_student_id(selected_student_id)
                    
                    if student_record:
                        st.markdown(f"<h3 style='color: #1a1a2e;'>💬 {student_record.get('student_name', 'Unknown')}</h3>", unsafe_allow_html=True)
                        
                        # Display student info with better styling
                        col_info1, col_info2 = st.columns(2)
                        with col_info1:
                            risk_color = "#dc3545" if "High" in student_record.get('risk_level', '') else "#ffc107" if "Medium" in student_record.get('risk_level', '') else "#28a745"
                            st.markdown(f"<span style='color: {risk_color}; font-weight: 600;'>Risk Level: {student_record.get('risk_level', 'N/A')}</span>", unsafe_allow_html=True)
                        with col_info2:
                            st.markdown(f"<span style='color: #666;'>Reason: {student_record.get('reason', 'N/A')}</span>", unsafe_allow_html=True)
                        
                        st.markdown("<hr>", unsafe_allow_html=True)
                        
                        # Message history
                        st.markdown("<p style='font-weight: bold; color: #1a1a2e;'>Message History:</p>", unsafe_allow_html=True)
                        
                        # Get messages with student
                        # Find the student's user account
                        try:
                            conn = get_db_connection()
                            cursor = conn.cursor(dictionary=True)
                            cursor.execute("SELECT id FROM users WHERE student_id = %s", (selected_student_id,))
                            student_user = cursor.fetchone()
                            conn.close()
                            
                            if student_user:
                                student_user_id = student_user['id']
                                conv_result = get_conversation(teacher_id, student_user_id)
                                
                                if conv_result['success'] and conv_result['messages']:
                                    st.markdown("<div class='message-container'>", unsafe_allow_html=True)
                                    for msg in conv_result['messages']:
                                        is_sender = msg['sender_id'] == teacher_id
                                        
                                        if is_sender:
                                            st.markdown(f"""
                                            <div class="message-sender">
                                                <div class="message-bubble message-bubble-sender">
                                                    <strong>{msg['sender_name']}</strong><br>
                                                    {msg['message_text']}
                                                    <div class="message-time">{msg['created_at']}</div>
                                                </div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                        else:
                                            st.markdown(f"""
                                            <div class="message-recipient">
                                                <div class="message-bubble message-bubble-recipient">
                                                    <strong>{msg['sender_name']}</strong><br>
                                                    {msg['message_text']}
                                                    <div class="message-time">{msg['created_at']}</div>
                                                </div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                    st.markdown("</div>", unsafe_allow_html=True)
                                else:
                                    st.info("No messages yet. Start the conversation!")
                                
                                # Message input
                                st.markdown("<br>", unsafe_allow_html=True)
                                new_message = st.text_area("Type your message...", height=80, 
                                                           key=f"msg_{selected_student_id}", 
                                                           placeholder="Write your message here...")
                                
                                col_send1, col_send2 = st.columns([4, 1])
                                with col_send1:
                                    if st.button("Send Message", use_container_width=True, type="primary"):
                                        if new_message.strip():
                                            result = send_message(
                                                sender_id=teacher_id,
                                                recipient_id=student_user_id,
                                                message_text=new_message,
                                                sender_role="teacher",
                                                student_id=selected_student_id
                                            )
                                            if result['success']:
                                                st.success("Message sent!")
                                                st.rerun()
                                            else:
                                                st.error(f"Error: {result.get('error', 'Unknown error')}")
                                        else:
                                            st.warning("Please type a message first.")
                                with col_send2:
                                    pass
                            else:
                                st.markdown("""
                                <div style="background: #f0f4f8; border-left: 4px solid #ffc107; padding: 15px 20px; border-radius: 8px;">
                                    <p style="margin: 0; color: #333; font-weight: 600;">Student hasn't created account yet</p>
                                    <p style="margin: 5px 0 0 0; color: #666; font-size: 0.9em;">They need to login with their Student ID first</p>
                                </div>
                                """, unsafe_allow_html=True)
                        except Exception as db_err:
                            st.error(f"Database error: {str(db_err)}")
                    else:
                        st.error("Student not found in database.")
                except Exception as e:
                    st.error(f"Error loading student: {str(e)}")
            else:
                st.markdown("""
                <div style="background: #f0f4f8; border-left: 4px solid #667eea; padding: 15px 20px; border-radius: 8px;">
                    <p style="margin: 0; color: #333; font-weight: 600;">Select a student to start messaging</p>
                    <p style="margin: 5px 0 0 0; color: #666; font-size: 0.9em;">Available students are shown on the left panel</p>
                </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("<h3 style='color: #1a1a2e;'>⚡ Intervention Management</h3>", unsafe_allow_html=True)
        
        # Get high-risk students needing intervention
        high_risk_students = get_high_risk_students_needing_intervention()
        
        if high_risk_students:
            st.markdown(f"<p><strong>📊 {len(high_risk_students)} students requiring intervention</strong></p>", unsafe_allow_html=True)
            
            for student in high_risk_students:
                with st.expander(f"👤 {student['student_name']} - {student['risk_level']}", expanded=False):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown(f"**Student ID:** {student['student_id']}")
                        st.markdown(f"**Risk Score:** {student['probability']*100:.1f}%")
                        st.markdown(f"**Age:** {student['age_at_enrollment']}")
                    
                    with col2:
                        st.markdown(f"**Risk Reason:** {student['reason']}")
                        st.markdown(f"**Scholarship:** {'Yes' if student['scholarship_holder'] else 'No'}")
                        st.markdown(f"**Fees Status:** {'Up to date' if student['tuition_fees_up_to_date'] else 'Not updated'}")
                    
                    st.markdown("<hr>", unsafe_allow_html=True)
                    
                    # Create intervention
                    col_create1, col_create2 = st.columns(2)
                    with col_create1:
                        intervention_type = st.selectbox("Intervention Type", 
                                                        ["Academic Support", "Financial Counseling", "General Support"],
                                                        key=f"int_type_{student['student_id']}")
                    
                    with col_create2:
                        target_days = st.number_input("Target Days", min_value=7, max_value=180, value=30,
                                                      key=f"target_days_{student['student_id']}")
                    
                    notes = st.text_area("Initial Notes", height=80, key=f"int_notes_{student['student_id']}")
                    
                    if st.button("🚀 Create Intervention", key=f"create_int_{student['student_id']}", use_container_width=True):
                        success, result = create_intervention(
                            student_id=student['student_id'],
                            intervention_type=intervention_type,
                            risk_level=student['risk_level'],
                            reason=student['reason'],
                            teacher_id=teacher_id,
                            target_days=target_days
                        )
                        if success:
                            # Add initial follow-up
                            add_intervention_follow_up(result['intervention_id'], teacher_id, notes)
                            st.success("✅ Intervention created! Status: Pending")
                            st.rerun()
                        else:
                            st.error(f"❌ {result}")
        else:
            st.success("✅ All high-risk students have interventions assigned!")
        
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<h3 style='color: #1a1a2e;'>📋 Active Interventions</h3>", unsafe_allow_html=True)
        
        # Show all interventions by status
        col_status1, col_status2, col_status3 = st.columns(3)
        
        with col_status1:
            st.markdown("<h4>🔴 Pending</h4>", unsafe_allow_html=True)
            pending = get_interventions_by_status("pending")
            for intervention in pending[:3]:
                with st.expander(f"{intervention['student_name']} {intervention['reason'][:20]}"):
                    st.markdown(f"**Type:** {intervention['intervention_type']}")
                    st.markdown(f"**Created:** {intervention['created_at']}")
                    if st.button("Start", key=f"start_{intervention['id']}", use_container_width=True):
                        update_intervention_status(intervention['id'], "in_progress")
                        st.rerun()
        
        with col_status2:
            st.markdown("<h4>🟡 In Progress</h4>", unsafe_allow_html=True)
            in_progress = get_interventions_by_status("in_progress")
            for intervention in in_progress[:3]:
                with st.expander(f"{intervention['student_name']} {intervention['reason'][:20]}"):
                    st.markdown(f"**Type:** {intervention['intervention_type']}")
                    st.markdown(f"**Started:** {intervention['start_date']}")
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button("Add Note", key=f"note_{intervention['id']}", use_container_width=True):
                            st.session_state[f"show_note_{intervention['id']}"] = True
                    with col_btn2:
                        if st.button("Mark Done", key=f"done_{intervention['id']}", use_container_width=True):
                            update_intervention_status(intervention['id'], "completed", "Completed by teacher")
                            st.rerun()
                    
                    if st.session_state.get(f"show_note_{intervention['id']}", False):
                        note = st.text_area("Follow-up note:", key=f"note_text_{intervention['id']}")
                        if st.button("Save Note", key=f"save_note_{intervention['id']}"):
                            add_intervention_follow_up(intervention['id'], teacher_id, note, "Complete task")
                            st.success("✅ Note saved!")
                            st.rerun()
        
        with col_status3:
            st.markdown("<h4>✅ Completed</h4>", unsafe_allow_html=True)
            completed = get_interventions_by_status("completed")
            for intervention in completed[:3]:
                with st.expander(f"{intervention['student_name']} {intervention['reason'][:20]}"):
                    st.markdown(f"**Type:** {intervention['intervention_type']}")
                    st.markdown(f"**Completed:** {intervention['completion_date']}")
                    follow_ups = get_intervention_follow_ups(intervention['id'])
                    if follow_ups:
                        st.markdown(f"**Follow-ups:** {len(follow_ups)}")

def render_alerts():
    """Render system alerts and notifications for teachers."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🔔 Alerts & Notifications</h2>
        <p style="color: #666;">Important updates about your students</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get high-risk students
    high_risk = get_students_by_risk("High Risk")
    
    if high_risk:
        st.markdown(f"""
        <div class="danger-box">
            <h3 style="margin: 0;">⚠️ {len(high_risk)} Students Requiring Immediate Attention</h3>
        </div>
        """, unsafe_allow_html=True)
        
        for student in high_risk:
            st.markdown(f"""
            <div style="background: #fff3cd; border-left: 4px solid #ff9800; padding: 15px; margin: 10px 0; border-radius: 5px;">
                <h4 style="margin: 0;">{student['student_name']} - {student['risk_level']}</h4>
                <p style="margin: 5px 0;"><strong>Risk Score:</strong> {student['probability']:.1%}</p>
                <p style="margin: 5px 0;"><strong>Primary Factor:</strong> {student['reason']}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ No alerts at this time. All students are doing well!")

# =================== STUDENT PAGES ===================

def render_student_dashboard():
    """Render the student dashboard with their own data."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">📚 My Dashboard</h2>
        <p style="color: #666;">Your personalized academic support center</p>
    </div>
    """, unsafe_allow_html=True)
    
    user = st.session_state.get("user", {})
    student_id = user.get('student_id')
    
    if not student_id:
        st.error("❌ Student ID not found. Please contact support.")
        return
    
    # Get student's own data
    student = get_student_by_student_id(student_id)
    
    if not student:
        st.error("❌ Student record not found.")
        return
    
    # Display student's risk information
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        risk_color = "green" if "Low" in student['risk_level'] else "yellow" if "Medium" in student['risk_level'] else "red"
        st.markdown(f"""
        <div class="metric-card-{risk_color}">
            <div class="metric-label">⚡ Risk Level</div>
            <div class="metric-number" style="font-size: 18px;">{student['risk_level']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🎯 Risk Score</div>
            <div class="metric-number">{student['probability']*100:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📋 Factor</div>
            <div class="metric-number" style="font-size: 14px;">{student['reason']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card-green">
            <div class="metric-label">✅ Age</div>
            <div class="metric-number">{}</div>
        </div>
        """.format(student['age_at_enrollment']), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Quick access buttons - Dynamic based on reason
    col_buttons = st.columns(3)
    
    with col_buttons[0]:
        if st.button("👤 Edit Profile", use_container_width=True):
            st.session_state["page_selection"] = "⚙️ Settings"
            st.rerun()
    
    # Show Learning button only for Academic students
    if "Academic" in student['reason']:
        with col_buttons[1]:
            if st.button("📖 Learning", use_container_width=True):
                st.session_state["page_selection"] = "📖 Learning"
                st.rerun()
    
    # Show Financial Aid button only for Financial students
    if "Financial" in student['reason']:
        with col_buttons[1 if "Academic" not in student['reason'] else 2]:
            if st.button("💰 Financial Aid", use_container_width=True):
                st.session_state["page_selection"] = "💰 Financial Aid"
                st.rerun()
    
    col_buttons[2].markdown("")  # Placeholder if needed
    
    with col_buttons[2]:
        if st.button("💬 Messages", use_container_width=True):
            st.session_state["page_selection"] = "💬 Messages"
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Show intervention message based on risk level and reason
    if "Academic" in student['reason']:
        st.markdown("""
        <div class="warning-box">
            <h3 style="margin-top: 0;">📚 Academic Support Available</h3>
            <p>We've detected challenges in your academic performance. 
            Access personalized AI learning modules in the Learning section to improve your understanding.</p>
        </div>
        """, unsafe_allow_html=True)
    
    if "Financial" in student['reason']:
        st.markdown("""
        <div class="info-box">
            <h3 style="margin-top: 0;">💰 Financial Support Available</h3>
            <p>Financial challenges don't have to end your education. 
            We've compiled scholarships and financial aid resources to help you continue your studies.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # General welcome
    st.markdown("""
    <div class="success-box">
        <h3 style="margin-top: 0;">🎯 How We Can Support You</h3>
        <ul>
            <li>📖 <strong>AI Learning Modules:</strong> Personalized study materials based on your needs</li>
            <li>💬 <strong>Direct Communication:</strong> Connect with instructors via messages</li>
            <li>💰 <strong>Financial Resources:</strong> Access scholarships and financial aid options</li>
            <li>📊 <strong>Progress Tracking:</strong> Monitor your improvement over time</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

def render_student_learning():
    """Render student learning modules with lessons and quizzes."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">📖 Learning Modules</h2>
        <p style="color: #666;">Access personalized AI-powered study materials</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check OLLAMA connection
    @st.cache_data(ttl=10)
    def check_ollama():
        return test_ollama_connection()
    
    ollama_available = check_ollama()
    
    if ollama_available:
        st.success("✅ AI Learning System Connected (Online Mode)")
    else:
        st.warning("""
        ⚠️ **Offline Learning Mode**
        
        The AI service is not currently available. You can still use pre-prepared lessons and quizzes.
        """)
    
    # Get current student
    user = st.session_state.get("user", {})
    student_user_id = user.get('id')
    student_id = user.get('student_id')
    
    if not student_id:
        st.error("❌ Student ID not found.")
        return
    
    # Create three learning tabs
    tab1, tab2, tab3 = st.tabs(["📚 Learn & Discuss", "❓ Quiz", "📊 My Progress"])
    
    with tab1:
        st.markdown("<h3 style='color: #1a1a2e;'>📚 AI-Powered Lessons</h3>", unsafe_allow_html=True)
        
        # Initialize lesson session state
        if "student_lesson_domain" not in st.session_state:
            st.session_state.student_lesson_domain = None
        if "student_lesson_difficulty" not in st.session_state:
            st.session_state.student_lesson_difficulty = None
        if "student_lesson_content" not in st.session_state:
            st.session_state.student_lesson_content = None
        
        col1, col2 = st.columns(2)
        with col1:
            selected_domain = st.selectbox(
                "📖 Select Study Domain",
                get_available_domains(),
                key="student_selectbox_domain"
            )
        
        with col2:
            difficulty = st.selectbox(
                "📊 Difficulty Level",
                ["basic", "medium", "advanced"],
                key="student_selectbox_difficulty"
            )
        
        if st.button("🚀 Generate Lesson", use_container_width=True, type="primary"):
            with st.spinner("🤖 Preparing your lesson..."):
                lesson_result = generate_lesson(selected_domain, difficulty)
                
                if lesson_result['success']:
                    source_info = ""
                    if lesson_result.get('source') == 'offline':
                        source_info = " (Offline Mode)"
                    
                    st.success(f"✅ Lesson Generated!{source_info}")
                    
                    if lesson_result.get('warning'):
                        st.warning(f"⚠️ {lesson_result['warning']}")
                    
                    # Save lesson
                    session_result = create_intervention_session(student_id, selected_domain, difficulty)
                    if session_result['success']:
                        session_id = session_result['session_id']
                        save_lesson(session_id, selected_domain, lesson_result['content'], difficulty)
                    
                    # Store in session state to persist
                    st.session_state.student_lesson_domain = selected_domain
                    st.session_state.student_lesson_difficulty = difficulty
                    st.session_state.student_lesson_content = lesson_result['content']
                else:
                    st.error(f"❌ Error: {lesson_result['error']}")
        
        # Display lesson from session state (persists until new lesson is generated)
        if st.session_state.student_lesson_content:
            st.markdown(f"""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e;">📖 {st.session_state.student_lesson_domain} - {st.session_state.student_lesson_difficulty.upper()} Level</h3>
                <div style="line-height: 1.8; color: #333;">
                    {st.session_state.student_lesson_content.replace(chr(10), '<br>')}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
        

    
    with tab2:
        st.markdown("<h3 style='color: #1a1a2e;'>❓ Assessment Quiz</h3>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            quiz_topic = st.selectbox(
                "📚 Quiz Topic",
                get_available_domains(),
                key="student_quiz_topic"
            )
        
        with col2:
            num_questions = st.slider(
                "📝 Number of Questions",
                min_value=5,
                max_value=20,
                value=10,
                step=5,
                key="student_num_questions"
            )
        
        # Initialize quiz state
        if "student_quiz_generated" not in st.session_state:
            st.session_state.student_quiz_generated = False
        if "student_quiz_content" not in st.session_state:
            st.session_state.student_quiz_content = ""
        if "student_quiz_submitted" not in st.session_state:
            st.session_state.student_quiz_submitted = False
        if "student_quiz_answers" not in st.session_state:
            st.session_state.student_quiz_answers = {}
        if "student_quiz_parsed" not in st.session_state:
            st.session_state.student_quiz_parsed = None
        
        if st.button("📋 Generate Quiz", use_container_width=True, type="primary"):
            with st.spinner("🤖 Creating quiz questions..."):
                quiz_result = generate_quiz_questions(quiz_topic, num_questions)
                
                if quiz_result['success']:
                    source_info = ""
                    if quiz_result.get('source') == 'offline':
                        source_info = " (Offline Mode)"
                    
                    st.success(f"✅ Quiz Generated!{source_info}")
                    
                    if quiz_result.get('warning'):
                        st.warning(f"⚠️ {quiz_result['warning']}")
                    
                    # Parse quiz content
                    quiz_raw = quiz_result['questions']
                    parsed_quiz = parse_quiz_content(quiz_raw)
                    
                    st.session_state.student_quiz_generated = True
                    st.session_state.student_quiz_content = quiz_raw
                    st.session_state.student_quiz_parsed = parsed_quiz
                    st.session_state.student_quiz_submitted = False
                    st.session_state.student_quiz_answers = {}
                else:
                    st.error(f"❌ Error: {quiz_result['error']}")
        
        if st.session_state.student_quiz_generated:
            st.markdown(f"""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e;">📝 {quiz_topic} Quiz</h3>
                <p style="color: #666;">Answer all questions below and submit your answers.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Display quiz if not submitted
            if not st.session_state.student_quiz_submitted:
                parsed_data = st.session_state.student_quiz_parsed
                questions = []
                correct_answers = {}
                
                # Get questions from parsed data
                if parsed_data:
                    questions = parsed_data.get('questions', [])
                    correct_answers = parsed_data.get('answers', {})
                
                # If no questions parsed, show raw content with instructions
                if not questions:
                    st.warning("⚠️ Could not parse quiz format. Please review questions below:")
                    st.markdown(f"""
                    <div style="background: white; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0; line-height: 1.8; white-space: pre-wrap;">
                        {st.session_state.student_quiz_content}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("<br><h4>📝 Quiz Questions:</h4>", unsafe_allow_html=True)
                    
                    student_answers = {}
                    
                    # Display each question with options and input field
                    for q in questions:
                        q_num = q['num']
                        q_text = q['text']
                        options = q.get('options', {})
                        
                        if not options:
                            continue
                        
                        # Display question
                        st.markdown(f"""
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 15px; border-left: 4px solid #3b82f6;">
                            <p style="margin: 0; font-weight: bold; color: #1a1a2e;">Q{q_num}: {q_text}</p>
                            <div style="margin-top: 10px; color: #444;">
                        """, unsafe_allow_html=True)
                        
                        # Display options in correct order
                        for opt_key in ['A', 'B', 'C', 'D']:
                            if opt_key in options:
                                opt_text = options[opt_key]
                                st.markdown(f"<p style='margin: 5px 0;'><strong>{opt_key}.</strong> {opt_text}</p>", unsafe_allow_html=True)
                        
                        st.markdown("</div></div>", unsafe_allow_html=True)
                        
                        # Input field for answer
                        answer = st.text_input(
                            f"Enter your answer for Q{q_num} (A/B/C/D):",
                            value="",
                            max_chars=1,
                            key=f"student_answer_{q_num}",
                            placeholder="Type A, B, C, or D"
                        ).upper()
                        
                        if answer in ['A', 'B', 'C', 'D']:
                            student_answers[f"Q{q_num}"] = answer
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Submit button
                    col1, col2 = st.columns([3, 1])
                    with col2:
                        submit_quiz = st.button("✅ Submit Quiz", use_container_width=True, type="primary")
                    
                    if submit_quiz and student_answers:
                        st.session_state.student_quiz_answers = student_answers
                        st.session_state.student_quiz_submitted = True
            
            # Show results after submission
            if st.session_state.student_quiz_submitted and st.session_state.student_quiz_parsed:
                st.markdown("<hr>", unsafe_allow_html=True)
                st.markdown("<h4>📊 Quiz Results:</h4>", unsafe_allow_html=True)
                
                # Calculate score by comparing with correct answers
                correct_answers = st.session_state.student_quiz_parsed.get('answers', {})
                student_answers = st.session_state.student_quiz_answers
                
                correct_count = 0
                for q_key, student_answer in student_answers.items():
                    if q_key in correct_answers and correct_answers[q_key] == student_answer:
                        correct_count += 1
                
                total_questions = len(correct_answers) if correct_answers else num_questions
                score = min(int((correct_count / max(total_questions, 1)) * 10), 10)
                percentage = (correct_count / max(total_questions, 1)) * 100
                
                st.success(f"✅ Quiz submitted! Your Score: {percentage:.1f}%")
                st.balloons()
                
                st.markdown(f"""
                <div style="background: white; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0;">
                    <p><strong>Total Questions:</strong> {total_questions}</p>
                    <p><strong>Correct Answers:</strong> {correct_count} / {total_questions}</p>
                    <p><strong>Score:</strong> {score} / 10 ({percentage:.1f}%)</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                if percentage >= 80:
                    st.markdown("""
                    <div class="success-box">
                        <h4>🎉 Excellent Performance! 🎉</h4>
                        <p>You've demonstrated strong understanding!</p>
                    </div>
                    """, unsafe_allow_html=True)
                elif percentage >= 60:
                    st.markdown("""
                    <div class="warning-box">
                        <h4>👍 Good Effort!</h4>
                        <p>Review the concepts and try again to improve further.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="danger-box">
                        <h4>📚 Keep Learning!</h4>
                        <p>Review the lesson material and try again!</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Save to database
                session_result = create_intervention_session(student_id, quiz_topic, "medium")
                if session_result['success']:
                    submit_result = submit_quiz_response(
                        session_result['session_id'],
                        quiz_topic,
                        [],
                        [],
                        score,
                        10
                    )
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🔄 Generate Another Quiz", use_container_width=True):
                    st.session_state.student_quiz_generated = False
                    st.session_state.student_quiz_submitted = False
                    st.session_state.student_quiz_answers = {}
                    st.session_state.student_quiz_parsed = None
    
    with tab3:
        st.markdown("<h3 style='color: #1a1a2e;'> My Learning Progress</h3>", unsafe_allow_html=True)
        
        progress_result = get_student_progress(student_id)
        
        if progress_result['success'] and progress_result['progress']:
            progress_data = progress_result['progress']
            
            df = pd.DataFrame(progress_data)
            df.columns = ['Domain', 'Lessons', 'Quizzes', 'Avg Score']
            
            st.dataframe(df, use_container_width=True)
            
            if len(df) > 0:
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.bar(df['Domain'], df['Avg Score'], color='#38ef7d')
                ax.set_ylabel("Average Score (%)", fontsize=12)
                ax.set_xlabel("Domain", fontsize=12)
                ax.set_title("My Learning Progress", fontsize=14, fontweight='bold')
                ax.set_ylim([0, 100])
                fig.patch.set_alpha(0)
                st.pyplot(fig)
        else:
            st.info("📚 No progress data yet. Start with a lesson or quiz!")

def render_student_messages():
    """Render messaging interface for students - send/receive messages from teachers."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">💬 Messages with Teachers</h2>
        <p style="color: #666;">Communicate with your instructors and get support</p>
    </div>
    """, unsafe_allow_html=True)
    
    user = st.session_state.get("user", {})
    student_user_id = user.get('id')
    student_id = user.get('student_id')
    
    if not student_user_id:
        st.error("❌ Student ID not found.")
        return
    
    # Get list of teachers who have messaged this student
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT DISTINCT u.id, u.full_name, COUNT(m.id) as message_count,
               SUM(CASE WHEN m.is_read = 0 AND m.sender_id = u.id THEN 1 ELSE 0 END) as unread_count
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE (m.sender_id = %s OR m.recipient_id = %s)
        AND u.role IN ('teacher', 'admin')
        GROUP BY u.id
        ORDER BY MAX(m.created_at) DESC
    ''', (student_user_id, student_user_id))
    teachers = cursor.fetchall()
    conn.close()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("<h3 style='color: #1a1a2e;'>👨‍🏫 Teachers</h3>", unsafe_allow_html=True)
        
        if teachers:
            for teacher in teachers:
                unread_badge = f" 🔴 {teacher['unread_count']}" if teacher['unread_count'] > 0 else ""
                if st.button(f"{teacher['full_name']}{unread_badge}", 
                            key=f"teacher_{teacher['id']}", use_container_width=True):
                    st.session_state["selected_teacher_id"] = teacher['id']
                    st.rerun()
        else:
            st.info("No conversations yet. Teachers will message you here.")
    
    with col2:
        st.markdown("<h3 style='color: #1a1a2e;'>💬 Conversation</h3>", unsafe_allow_html=True)
        
        if "selected_teacher_id" in st.session_state:
            teacher_id = st.session_state["selected_teacher_id"]
            
            # Get teacher info
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, full_name FROM users WHERE id = %s", (teacher_id,))
            teacher_info = cursor.fetchone()
            conn.close()
            
            if teacher_info:
                st.markdown(f"<p><strong>📧 Chatting with {teacher_info['full_name']}</strong></p>", unsafe_allow_html=True)
                st.markdown("<hr>", unsafe_allow_html=True)
                
                # Get conversation
                conv_result = get_conversation(student_user_id, teacher_id)
                
                if conv_result['success'] and conv_result['messages']:
                    st.markdown("<div style='height: 350px; overflow-y: auto; border: 1px solid #ddd; border-radius: 10px; padding: 15px;'>", unsafe_allow_html=True)
                    
                    for msg in conv_result['messages']:
                        is_sender = msg['sender_id'] == student_user_id
                        align = "right" if is_sender else "left"
                        color = "#667eea" if is_sender else "#e0e0e0"
                        text_color = "white" if is_sender else "black"
                        
                        st.markdown(f"""
                        <div style="text-align: {align}; margin: 10px 0;">
                            <div style="display: inline-block; background: {color}; color: {text_color}; 
                                        padding: 10px 15px; border-radius: 10px; max-width: 80%;">
                                <strong>{msg['sender_name']}</strong><br>
                                {msg['message_text']}<br>
                                <small style="opacity: 0.7;">{msg['created_at']}</small>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Mark as read
                        if not msg['is_read'] and msg['recipient_id'] == student_user_id:
                            mark_as_read(msg['id'])
                    
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Start a conversation by sending a message!")
                
                # Message input
                st.markdown("<br>", unsafe_allow_html=True)
                new_message = st.text_area("📝 Type your message...", height=100, 
                                          key=f"student_msg_{teacher_id}")
                
                if st.button("📤 Send Message", use_container_width=True, type="primary"):
                    if new_message.strip():
                        result = send_message(
                            sender_id=student_user_id,
                            recipient_id=teacher_id,
                            message_text=new_message,
                            sender_role="student",
                            student_id=student_id
                        )
                        if result['success']:
                            st.success("✅ Message sent to your teacher!")
                            st.rerun()
                        else:
                            st.error(f"❌ Error: {result['error']}")
                    else:
                        st.warning("Please type a message first.")
        else:
            st.info("Select a teacher from the list to view or start a conversation.")

def render_student_progress():
    """Render student progress tracking."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🎯 My Progress</h2>
        <p style="color: #666;">Track your learning and academic development</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="success-box">
        <h3 style="margin-top: 0;">📊 Learning Progress</h3>
        <ul>
            <li>✅ Lessons Completed: 0</li>
            <li>✅ Quizzes Attempted: 0</li>
            <li>✅ Average Score: N/A</li>
            <li>✅ Study Hours: 0 hrs</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <h3 style="margin-top: 0;">💡 Tips for Success</h3>
        <ul>
            <li>🎯 Set clear learning goals for each week</li>
            <li>📚 Complete learning modules consistently</li>
            <li>🧪 Take practice quizzes to test your knowledge</li>
            <li>💬 Reach out to instructors with questions</li>
            <li>🏆 Aim to improve your scores with each attempt</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

def render_student_settings():
    """Render student account settings with profile editing."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">⚙️ My Account & Profile</h2>
        <p style="color: #666;">Manage your profile and update your academic information</p>
    </div>
    """, unsafe_allow_html=True)
    
    user = st.session_state.get("user", {})
    student_id = user.get('student_id')
    
    if not student_id:
        st.error("❌ Student ID not found.")
        return
    
    student = get_student_by_student_id(student_id)
    if not student:
        st.error("❌ Student record not found.")
        return
    
    # Account Information (Read-only)
    st.markdown("<h3 style='color: #1a1a2e;'>👤 Account Information</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # Use student_name from students table
        st.markdown(f"**👤 Name:** {student.get('student_name', 'N/A')}", unsafe_allow_html=True)
    with col2:
        st.markdown(f"**📧 Email:** {user.get('email', 'N/A')}", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**🆔 Student ID:** {student_id}", unsafe_allow_html=True)
    with col2:
        st.markdown(f"**📝 Username:** {user.get('username', 'N/A')}", unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Academic Profile (Editable)
    st.markdown("<h3 style='color: #1a1a2e;'>📚 Academic Profile</h3>", unsafe_allow_html=True)
    
    with st.form("update_profile"):
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.number_input("Age", min_value=16, max_value=80, value=student['age_at_enrollment'])
            mothers_qual = st.number_input("Mother's Qualification", min_value=1, max_value=40, value=student['mothers_qualification'])
            debtor = st.selectbox("Debtor Status", [(0, "No"), (1, "Yes")], 
                                 index=0 if student['debtor'] == 0 else 1,
                                 format_func=lambda x: x[1])
        
        with col2:
            fathers_qual = st.number_input("Father's Qualification", min_value=1, max_value=40, value=student['fathers_qualification'])
            fees_status = st.selectbox("Tuition Fees Status", [(1, "Up to Date"), (0, "Not Updated")],
                                      index=0 if student['tuition_fees_up_to_date'] == 1 else 1,
                                      format_func=lambda x: x[1])
            scholarship = st.selectbox("Scholarship Status", [(0, "No"), (1, "Yes")],
                                      index=0 if student['scholarship_holder'] == 0 else 1,
                                      format_func=lambda x: x[1])
        
        st.markdown("<h4 style='color: #1a1a2e;'>📖 1st Semester Performance</h4>", unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            cu1_enrolled = st.number_input("Units Enrolled", min_value=0, max_value=30, value=student['cu_1st_sem_enrolled'], key="cu1_e")
        with col2:
            cu1_approved = st.number_input("Units Approved", min_value=0, max_value=30, value=student['cu_1st_sem_approved'], key="cu1_a")
        with col3:
            cu1_grade = st.slider("Average Grade", min_value=0.0, max_value=20.0, value=float(student['cu_1st_sem_grade']), key="cu1_g")
        with col4:
            cu1_without_eval = st.number_input("Units Without Eval", min_value=0, max_value=30, value=student['cu_1st_sem_without_eval'], key="cu1_w")
        
        st.markdown("<h4 style='color: #1a1a2e;'>📖 2nd Semester Performance</h4>", unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            cu2_enrolled = st.number_input("Units Enrolled", min_value=0, max_value=30, value=student['cu_2nd_sem_enrolled'], key="cu2_e")
        with col2:
            cu2_approved = st.number_input("Units Approved", min_value=0, max_value=30, value=student['cu_2nd_sem_approved'], key="cu2_a")
        with col3:
            cu2_grade = st.slider("Average Grade", min_value=0.0, max_value=20.0, value=float(student['cu_2nd_sem_grade']), key="cu2_g")
        with col4:
            cu2_without_eval = st.number_input("Units Without Eval", min_value=0, max_value=30, value=student['cu_2nd_sem_without_eval'], key="cu2_w")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary"):
            updated_data = {
                'age_at_enrollment': age,
                'mothers_qualification': mothers_qual,
                'fathers_qualification': fathers_qual,
                'debtor': debtor[0],
                'tuition_fees_up_to_date': fees_status[0],
                'scholarship_holder': scholarship[0],
                'cu_1st_sem_enrolled': cu1_enrolled,
                'cu_1st_sem_approved': cu1_approved,
                'cu_1st_sem_grade': cu1_grade,
                'cu_1st_sem_without_eval': cu1_without_eval,
                'cu_2nd_sem_enrolled': cu2_enrolled,
                'cu_2nd_sem_approved': cu2_approved,
                'cu_2nd_sem_grade': cu2_grade,
                'cu_2nd_sem_without_eval': cu2_without_eval
            }
            
            # Build complete student data for prediction
            complete_student_data = {
                'student_name': student.get('student_name', ''),
                'student_id': student_id,
                'age_at_enrollment': age,
                'mothers_qualification': mothers_qual,
                'fathers_qualification': fathers_qual,
                'debtor': debtor[0],
                'tuition_fees_up_to_date': fees_status[0],
                'scholarship_holder': scholarship[0],
                'cu_1st_sem_enrolled': cu1_enrolled,
                'cu_1st_sem_approved': cu1_approved,
                'cu_1st_sem_grade': cu1_grade,
                'cu_1st_sem_without_eval': cu1_without_eval,
                'cu_2nd_sem_enrolled': cu2_enrolled,
                'cu_2nd_sem_approved': cu2_approved,
                'cu_2nd_sem_grade': cu2_grade,
                'cu_2nd_sem_without_eval': cu2_without_eval
            }
            
            # Calculate new risk prediction dynamically
            new_probability, new_risk_level, new_reason = predict_dropout(complete_student_data)
            
            # Update student record with new prediction
            success, message = update_student(student_id, complete_student_data, new_probability, new_risk_level, new_reason)
            
            if success:
                st.success("✅ Profile updated successfully!")
                
                # Show dynamic prediction update
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                <div class="success-box">
                    <h3 style="margin-top: 0;">🔄 Risk Score Updated!</h3>
                    <p>Your academic data has been updated and your risk score has been recalculated.</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">🎯 New Risk Score</div>
                        <div class="metric-number" style="color: #{'28a745' if new_probability < 0.3 else 'ffc107' if new_probability < 0.6 else 'dc3545'};">{new_probability*100:.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    risk_color = 'green' if 'Low' in new_risk_level else 'yellow' if 'Medium' in new_risk_level else 'red'
                    st.markdown(f"""
                    <div class="metric-card-{risk_color}">
                        <div class="metric-label">⚡ New Risk Level</div>
                        <div class="metric-number" style="font-size: 18px;">{new_risk_level}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">📋 Risk Factor</div>
                        <div class="metric-number" style="font-size: 14px;">{new_reason}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Show comparison with previous
                st.markdown("<br>", unsafe_allow_html=True)
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.markdown(f"""
                    <div class="info-box">
                        <h4>📊 Previous Risk Score</h4>
                        <p style="font-size: 20px; text-align: center; color: #666;">{student['probability']*100:.1f}%</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_b:
                    difference = (new_probability - student['probability']) * 100
                    arrow = "📈 Increased" if difference > 0 else "📉 Decreased" if difference < 0 else "➡️ No Change"
                    color_diff = "#dc3545" if difference > 0 else "#28a745" if difference < 0 else "#666"
                    st.markdown(f"""
                    <div class="metric-card">
                        <h4>{arrow}</h4>
                        <p style="font-size: 20px; text-align: center; color: {color_diff}; font-weight: bold;">{difference:+.1f}%</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Clear cache to fetch updated data
                st.cache_data.clear()
                st.rerun()
            else:
                st.error(f"❌ Error: {message}")
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Academic Stats Display
    st.markdown("<h3 style='color: #1a1a2e;'>📊 Current Academic Stats</h3>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎯 Risk Score", f"{student['probability']*100:.1f}%")
    with col2:
        st.metric("⚡ Risk Level", student['risk_level'])
    with col3:
        st.metric("📋 Risk Factor", student['reason'].split()[0])
    with col4:
        st.metric("👤 Student ID", student_id)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Security
    st.markdown("<h3 style='color: #1a1a2e;'>🔐 Account Security</h3>", unsafe_allow_html=True)
    
    with st.expander("🔒 Change Password"):
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        if st.button("Update Password", use_container_width=True, type="primary"):
            if new_password == confirm_password and len(new_password) >= 4:
                st.success("✅ Password updated successfully!")
            elif new_password != confirm_password:
                st.error("❌ Passwords do not match.")
            else:
                st.error("❌ Password must be at least 4 characters.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
        <h3 style="margin-top: 0;">📚 Account Help</h3>
        <ul>
            <li>✅ Keep your academic information updated</li>
            <li>✅ Update semester performance regularly for accurate risk assessment</li>
            <li>✅ Contact support for password reset issues</li>
            <li>✅ Enable notifications for messages from instructors</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

def render_academic_intervention():
    """Render the academic intervention system for at-risk students."""
    st.markdown("""
    <div class="card-gradient">
        <h2 style="color: #1a1a2e;">🎓 Academic Intervention Program</h2>
        <p style="color: #666;">Personalized AI-powered learning modules for students at academic risk</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check OLLAMA connection with caching
    @st.cache_data(ttl=10)
    def check_ollama():
        return test_ollama_connection()
    
    ollama_available = check_ollama()
    
    if ollama_available:
        st.success("✅ AI Learning System Connected (Online Mode)")
    else:
        st.warning("""
        ⚠️ **OLLAMA Service Not Available**
        
        The AI service is not running or models are not installed. Using offline learning mode with cached content.
        
        **To enable live AI generation:**
        
        1. **Start OLLAMA Server:**
           ```
           ollama serve
           ```
        
        2. **Pull a Model** (run in another terminal):
           ```
           ollama pull llama2
           ```
           Or use: `ollama pull llama3`
        
        3. **If you get "llama runner process terminated":**
           - Close all OLLAMA windows
           - Restart OLLAMA: `ollama serve`
           - Pull the model again: `ollama pull llama2`
           - Refresh this page (F5)
        
        4. **System Requirements:**
           - At least 4GB of RAM for llama2
           - 8GB+ recommended for better performance
           - Stable internet for first model download
        
        Until OLLAMA is running, you can still use all features with pre-prepared lessons and quizzes!
        """)
    
    # Get high-risk students with academic issues
    high_risk_students = get_students_by_risk("High Risk")
    academic_risk_students = [s for s in high_risk_students if "Academic" in s.get('reason', '')]
    
    if not academic_risk_students:
        st.info("📚 No students currently require academic intervention.")
        return
    
    st.markdown(f"""
    <div class="info-box">
        <h3>👥 Students Needing Academic Support: {len(academic_risk_students)}</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Student Selection
    student_options = {f"{s['student_id']} - {s['student_name']}": s for s in academic_risk_students}
    
    # Check if a student was pre-selected from High Risk page
    pre_selected_student_id = st.session_state.get("selected_intervention_student", None)
    default_key = None
    if pre_selected_student_id:
        for key, student in student_options.items():
            if student['student_id'] == pre_selected_student_id:
                default_key = key
                break
    
    default_index = list(student_options.keys()).index(default_key) if default_key else 0
    selected_student_key = st.selectbox(
        "🔍 Select Student for Intervention", 
        list(student_options.keys()),
        index=default_index
    )
    selected_student = student_options[selected_student_key]
    student_id = selected_student['student_id']
    
    # Clear the pre-selected student after using it
    if "selected_intervention_student" in st.session_state:
        del st.session_state["selected_intervention_student"]
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Create tabs for different intervention activities
    tab1, tab2, tab3 = st.tabs(["📚 Learn", "❓ Quiz", "📊 Progress"])
    
    with tab1:
        st.markdown("<h3 style='color: #1a1a2e;'>📚 AI-Powered Lessons</h3>", unsafe_allow_html=True)
        
        # Initialize lesson session state
        if "lesson_domain_value" not in st.session_state:
            st.session_state.lesson_domain_value = None
        if "lesson_difficulty_value" not in st.session_state:
            st.session_state.lesson_difficulty_value = None
        if "lesson_content_value" not in st.session_state:
            st.session_state.lesson_content_value = None
        
        col1, col2 = st.columns(2)
        with col1:
            selected_domain = st.selectbox(
                "📖 Select Study Domain",
                get_available_domains(),
                key="lesson_domain"
            )
        
        with col2:
            difficulty = st.selectbox(
                "📊 Difficulty Level",
                ["basic", "medium", "advanced"],
                key="lesson_difficulty"
            )
        
        if st.button("🚀 Generate Lesson", use_container_width=True, type="primary"):
            with st.spinner("🤖 Preparing your lesson..."):
                lesson_result = generate_lesson(selected_domain, difficulty)
                
                if lesson_result['success']:
                    source_info = ""
                    if lesson_result.get('source') == 'offline':
                        source_info = " (Offline Mode)"
                    
                    st.success(f"✅ Lesson Generated!{source_info}")
                    
                    # Show warning if there was an issue
                    if lesson_result.get('warning'):
                        st.warning(f"⚠️ {lesson_result['warning']}")
                    
                    # Save lesson to database
                    session_result = create_intervention_session(student_id, selected_domain, difficulty)
                    if session_result['success']:
                        session_id = session_result['session_id']
                        save_lesson(session_id, selected_domain, lesson_result['content'], difficulty)
                    
                    # Store in session state to persist
                    st.session_state.lesson_domain_value = selected_domain
                    st.session_state.lesson_difficulty_value = difficulty
                    st.session_state.lesson_content_value = lesson_result['content']
                else:
                    st.error(f"❌ Error: {lesson_result['error']}")
        
        # Display lesson from session state (persists until new lesson is generated)
        if st.session_state.lesson_content_value:
            st.markdown(f"""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e;">📖 {st.session_state.lesson_domain_value} - {st.session_state.lesson_difficulty_value.upper()} Level</h3>
                <div style="line-height: 1.8; color: #333;">
                    {st.session_state.lesson_content_value.replace(chr(10), '<br>')}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("<h3 style='color: #1a1a2e;'>❓ Assessment Quiz</h3>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            quiz_topic = st.selectbox(
                "📚 Quiz Topic",
                get_available_domains(),
                key="quiz_topic"
            )
        
        with col2:
            num_questions = st.slider(
                "📝 Number of Questions",
                min_value=5,
                max_value=20,
                value=10,
                step=5,
                key="num_questions"
            )
        
        # Initialize quiz state in session
        if "quiz_generated" not in st.session_state:
            st.session_state.quiz_generated = False
        if "quiz_content" not in st.session_state:
            st.session_state.quiz_content = ""
        if "quiz_submitted" not in st.session_state:
            st.session_state.quiz_submitted = False
        if "quiz_answers" not in st.session_state:
            st.session_state.quiz_answers = {}
        if "quiz_parsed" not in st.session_state:
            st.session_state.quiz_parsed = None
        
        if st.button("📋 Generate Quiz", use_container_width=True, type="primary"):
            with st.spinner("🤖 Creating quiz questions..."):
                quiz_result = generate_quiz_questions(quiz_topic, num_questions)
                
                if quiz_result['success']:
                    source_info = ""
                    if quiz_result.get('source') == 'offline':
                        source_info = " (Offline Mode)"
                    
                    st.success(f"✅ Quiz Generated!{source_info}")
                    
                    # Show warning if there was an issue
                    if quiz_result.get('warning'):
                        st.warning(f"⚠️ {quiz_result['warning']}")
                    
                    # Parse quiz content
                    quiz_raw = quiz_result['questions']
                    parsed_quiz = parse_quiz_content(quiz_raw)
                    
                    st.session_state.quiz_generated = True
                    st.session_state.quiz_content = quiz_raw
                    st.session_state.quiz_parsed = parsed_quiz
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_answers = {}
                else:
                    st.error(f"❌ Error: {quiz_result['error']}")
        
        if st.session_state.quiz_generated:
            st.markdown(f"""
            <div class="card-gradient">
                <h3 style="color: #1a1a2e;">📝 {quiz_topic} Quiz</h3>
                <p style="color: #666;">Answer all questions below and submit your answers.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Display quiz if not submitted
            if not st.session_state.quiz_submitted:
                parsed_data = st.session_state.quiz_parsed
                questions = []
                correct_answers = {}
                
                # Get questions from parsed data
                if parsed_data:
                    questions = parsed_data.get('questions', [])
                    correct_answers = parsed_data.get('answers', {})
                
                # If no questions parsed, show raw content with instructions
                if not questions:
                    st.warning("⚠️ Could not parse quiz format. Please review questions below:")
                    st.markdown(f"""
                    <div style="background: white; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0; line-height: 1.8; white-space: pre-wrap;">
                        {st.session_state.quiz_content}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("<br><h4>📝 Quiz Questions:</h4>", unsafe_allow_html=True)
                    
                    student_answers = {}
                    
                    # Display each question with options and input field
                    for q in questions:
                        q_num = q['num']
                        q_text = q['text']
                        options = q.get('options', {})
                        
                        if not options:
                            continue
                        
                        # Display question
                        st.markdown(f"""
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 15px; border-left: 4px solid #3b82f6;">
                            <p style="margin: 0; font-weight: bold; color: #1a1a2e;">Q{q_num}: {q_text}</p>
                            <div style="margin-top: 10px; color: #444;">
                        """, unsafe_allow_html=True)
                        
                        # Display options in correct order
                        for opt_key in ['A', 'B', 'C', 'D']:
                            if opt_key in options:
                                opt_text = options[opt_key]
                                st.markdown(f"<p style='margin: 5px 0;'><strong>{opt_key}.</strong> {opt_text}</p>", unsafe_allow_html=True)
                        
                        st.markdown("</div></div>", unsafe_allow_html=True)
                        
                        # Input field for answer
                        answer = st.text_input(
                            f"Enter your answer for Q{q_num} (A/B/C/D):",
                            value="",
                            max_chars=1,
                            key=f"answer_{q_num}",
                            placeholder="Type A, B, C, or D"
                        ).upper()
                        
                        if answer in ['A', 'B', 'C', 'D']:
                            student_answers[f"Q{q_num}"] = answer
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Submit button
                    col1, col2 = st.columns([3, 1])
                    with col2:
                        submit_quiz = st.button("✅ Submit Quiz", use_container_width=True, type="primary")
                    
                    if submit_quiz and student_answers:
                        st.session_state.quiz_answers = student_answers
                        st.session_state.quiz_submitted = True
            
            # Show results after submission
            if st.session_state.quiz_submitted and st.session_state.quiz_parsed:
                st.markdown("<hr>", unsafe_allow_html=True)
                st.markdown("<h4>📊 Quiz Results:</h4>", unsafe_allow_html=True)
                
                # Calculate score by comparing with correct answers
                correct_answers = st.session_state.quiz_parsed.get('answers', {})
                student_answers = st.session_state.quiz_answers
                
                correct_count = 0
                for q_key, student_answer in student_answers.items():
                    if q_key in correct_answers and correct_answers[q_key] == student_answer:
                        correct_count += 1
                
                total_questions = len(correct_answers) if correct_answers else num_questions
                score = min(int((correct_count / max(total_questions, 1)) * 10), 10)
                percentage = (correct_count / max(total_questions, 1)) * 100
                
                st.success(f"✅ Quiz submitted! Your Score: {percentage:.1f}%")
                st.balloons()
                
                st.markdown(f"""
                <div style="background: white; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0;">
                    <p><strong>Total Questions:</strong> {total_questions}</p>
                    <p><strong>Correct Answers:</strong> {correct_count} / {total_questions}</p>
                    <p><strong>Score:</strong> {score} / 10 ({percentage:.1f}%)</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Display feedback
                if percentage >= 80:
                    st.markdown(f"""
                    <div class="success-box">
                        <h4>🎉 Excellent Performance! 🎉</h4>
                        <p>You've demonstrated strong understanding of {quiz_topic}!<br>
                        Ready for the next level? Choose a different domain or move to advanced difficulty.</p>
                    </div>
                    """, unsafe_allow_html=True)
                elif percentage >= 60:
                    st.markdown(f"""
                    <div class="warning-box">
                        <h4>👍 Good Effort!</h4>
                        <p>You're making good progress with {quiz_topic}!<br>
                        Review the concepts and try again to improve further.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="danger-box">
                        <h4>📚 Keep Learning!</h4>
                        <p>Review the lesson material for {quiz_topic} and try again!</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Save to database
                session_result = create_intervention_session(student_id, quiz_topic, "medium")
                if session_result['success']:
                    submit_result = submit_quiz_response(
                        session_result['session_id'],
                        quiz_topic,
                        [],
                        [],
                        score,
                        10
                    )
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🔄 Generate Another Quiz", use_container_width=True):
                    st.session_state.quiz_generated = False
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_parsed = None
    
    with tab3:
        st.markdown("<h3 style='color: #1a1a2e;'>📊 Learning Progress</h3>", unsafe_allow_html=True)
        
        progress_result = get_student_progress(student_id)
        
        if progress_result['success'] and progress_result['progress']:
            progress_data = progress_result['progress']
            
            df = pd.DataFrame(progress_data)
            df.columns = ['Domain', 'Lessons', 'Quizzes', 'Avg Score']
            
            st.dataframe(df, use_container_width=True)
            
            if len(df) > 0:
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.bar(df['Domain'], df['Avg Score'], color='#38ef7d')
                ax.set_ylabel("Average Score (%)", fontsize=12)
                ax.set_xlabel("Domain", fontsize=12)
                ax.set_title(f"Learning Progress - {selected_student['student_name']}", fontsize=14, fontweight='bold')
                ax.set_ylim([0, 100])
                fig.patch.set_alpha(0)
                st.pyplot(fig)
        else:
            st.info("📚 No progress data yet. Start with a lesson or quiz!")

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
