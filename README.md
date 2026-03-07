# 🎓 AI-Based Adaptive Student Support System

An intelligent student dropout prediction system built with Streamlit and Machine Learning.

## 📁 Project Structure

```
CodeCrafters/
├── app.py                      # Main application entry point
├── .env                        # Environment variables (credentials)
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Python dependencies
│
├── config/                     # Configuration management
│   ├── __init__.py
│   └── config.py               # Database, App, and Model configs
│
├── backend/                    # Backend logic
│   ├── __init__.py
│   ├── auth.py                 # User authentication (MySQL)
│   └── students.py             # Student CRUD operations
│
├── frontend/                   # Frontend components
│   ├── __init__.py
│   └── styles.py               # Custom CSS styles
│
├── model/                      # ML model files
│   ├── __init__.py
│   ├── dropout_model.pkl       # Trained Logistic Regression model
│   └── features.pkl            # Model feature list
│
├── data/                       # Data files
│   └── risk_output.csv         # Sample data
│
└── docs/                       # Documentation
    ├── PROJECT_DOCUMENTATION.docx
    └── PROJECT_DOCUMENTATION.txt
```

## 🚀 Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Edit `.env` file with your MySQL credentials

3. **Run Application**
   ```bash
   streamlit run app.py
   ```

4. **Access**
   - Open http://localhost:8501 in your browser

## 💻 Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **Database**: MySQL
- **ML Model**: Scikit-learn (Logistic Regression)
- **Security**: SHA-256 password hashing

## 📊 Features

- ✅ User Authentication (Sign In / Sign Up)
- ✅ Real-time Dropout Prediction
- ✅ Student Risk Categorization (Low/Medium/High)
- ✅ Interactive Dashboard
- ✅ Dynamic Student Management (Add/Delete)
- ✅ Risk-based Intervention Recommendations

## 📝 Environment Variables

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=user_auth
DB_PORT=3306
```

## 🔧 Requirements

- Python 3.8+
- MySQL 8.0+
- Streamlit
- Scikit-learn
- mysql-connector-python
- python-dotenv
