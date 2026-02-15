import streamlit as st
import joblib
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# Load Model & Features
# -------------------------
model = joblib.load("dropout_model.pkl")
features = joblib.load("features.pkl")

st.set_page_config(layout="wide")

# -------------------------
# Login Function
# -------------------------
def login():
    st.title("Teacher Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "teacher" and password == "1234":
            st.session_state["logged_in"] = True
        else:
            st.error("Invalid Credentials")

# -------------------------
# Dashboard Function
# -------------------------
def dashboard():
    st.title("AI-Based Adaptive Student Support System")
    st.success("Login Successful")

    # Load risk data
    risk_df = pd.read_csv("risk_output.csv")

    # Sidebar Navigation
    st.sidebar.title("Navigation")
    selected_section = st.sidebar.radio(
        "Select Risk Category",
        ["Overview", "Low Risk", "Medium Risk", "High Risk"]
    )

    # ---------------- Overview Section ----------------
    if selected_section == "Overview":
        st.subheader("Student Risk Distribution")

        risk_counts = risk_df["Risk_Level"].value_counts()

        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        ax.pie(
            risk_counts,
            labels=risk_counts.index,
            autopct="%1.1f%%"
        )
        ax.set_title("Risk Level Distribution")

        st.pyplot(fig)
        st.write("Total Students:", len(risk_df))

    # ---------------- Low Risk ----------------
    elif selected_section == "Low Risk":
        st.subheader("Low Risk Students (Growth & Placement Focus)")

        low_df = risk_df[risk_df["Risk_Level"] == "Low Risk"]

        st.write("Total:", len(low_df))

        selected_index = st.selectbox(
            "Select Student Index",
            low_df.index
        )

        student_data = low_df.loc[selected_index]

        st.markdown("### Student Details")
        st.write("Probability:", round(student_data["Probability"], 3))
        st.write("Risk Level:", student_data["Risk_Level"])
        st.write("Reason:", student_data["Reason"])

        st.markdown("### Recommended Growth Plan")

        st.success("Eligible for Placement Preparation Program")
        st.success("Recommend Advanced Skill Courses")
        st.success("Encourage Competitive Exam / Certification Training")

    # ---------------- Medium Risk ----------------
    elif selected_section == "Medium Risk":
        st.subheader("Medium Risk Students (Needs Attention)")

        med_df = risk_df[risk_df["Risk_Level"] == "Medium Risk"]

        st.write("Total:", len(med_df))

        selected_index = st.selectbox(
            "Select Student Index",
            med_df.index
        )

        student_data = med_df.loc[selected_index]

        st.markdown("### Student Details")
        st.write("Probability:", round(student_data["Probability"], 3))
        st.write("Risk Level:", student_data["Risk_Level"])
        st.write("Reason:", student_data["Reason"])

        st.markdown("### Suggested Support")

        reason = student_data["Reason"]

        if reason == "Academic Issue":
            st.info("Recommend Academic Mentoring + Weekly AI Learning Assessment")
        elif reason == "Financial Issue":
            st.info("Monitor Fee Status + Suggest Scholarship Awareness")
        elif reason == "Demographic Influence":
            st.info("Recommend Counseling / Student Mentorship Program")
        else:
            st.info("Close Monitoring Recommended")
        if st.button("Mark Intervention Completed"):
            st.success("Teacher has reviewed and approved intervention.")
    # ---------------- High Risk ----------------
    elif selected_section == "High Risk":
        st.subheader("High Risk Students")

        high_df = risk_df[risk_df["Risk_Level"] == "High Risk"]

        st.write("Total:", len(high_df))

        # Select student
        selected_index = st.selectbox(
            "Select Student Index",
            high_df.index
        )

        student_data = high_df.loc[selected_index]

        st.markdown("### Student Details")
        st.write("Probability:", round(student_data["Probability"], 3))
        st.write("Risk Level:", student_data["Risk_Level"])
        st.write("Reason:", student_data.get("Reason", "Not Available"))
        if st.button("Mark Intervention Completed"):
            st.success("Teacher has reviewed and approved intervention.")

        # Suggestion Logic
        st.markdown("### Suggested Intervention")

        reason = student_data.get("Reason", "")

        if "Academic" in reason:
            st.info("Recommend Personalized Learning AI Platform")
        elif "Financial" in reason:
            st.info("Recommend Scholarship / Financial Aid Review")
        elif "Demographic" in reason:
            st.info("Recommend Counseling / Mentorship Support")
        else:
            st.info("General Monitoring Recommended")
# -------------------------
# Session Control
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    dashboard()
else:
    login()