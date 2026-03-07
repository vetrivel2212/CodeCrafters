"""
CSS Styling module for the Streamlit application.
"""

def get_custom_css():
    """Return the complete custom CSS for the application."""
    return """
    <style>
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
    }
    
    /* Card Styling */
    .card {
        background: white;
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.15);
        margin: 10px 0;
    }
    
    .card-gradient {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 5px 20px rgba(102,126,234,0.4);
    }
    
    .metric-card-green {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 5px 20px rgba(17,153,142,0.4);
    }
    
    .metric-card-yellow {
        background: linear-gradient(135deg, #F2994A 0%, #F2C94C 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 5px 20px rgba(242,153,74,0.4);
    }
    
    .metric-card-red {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 5px 20px rgba(235,51,73,0.4);
    }
    
    .metric-number {
        font-size: 36px;
        font-weight: bold;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 14px;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Login/Signup Card */
    .auth-card {
        background: rgba(255,255,255,0.95);
        border-radius: 25px;
        padding: 40px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        backdrop-filter: blur(10px);
    }
    
    .auth-title {
        font-size: 32px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 10px;
    }
    
    .auth-subtitle {
        color: #666;
        text-align: center;
        margin-bottom: 30px;
        font-size: 16px;
    }
    
    /* Student Card */
    .student-card {
        background: white;
        border-radius: 15px;
        padding: 25px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        border-left: 5px solid #667eea;
        margin: 15px 0;
    }
    
    .student-card-low {
        border-left: 5px solid #38ef7d;
    }
    
    .student-card-medium {
        border-left: 5px solid #F2C94C;
    }
    
    .student-card-high {
        border-left: 5px solid #eb3349;
    }
    
    /* Risk Badge */
    .risk-badge {
        display: inline-block;
        padding: 8px 20px;
        border-radius: 25px;
        font-weight: 600;
        font-size: 14px;
    }
    
    .risk-low {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
    }
    
    .risk-medium {
        background: linear-gradient(135deg, #F2994A 0%, #F2C94C 100%);
        color: white;
    }
    
    .risk-high {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        color: white;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    /* Button Styling */
    .stButton > button {
        border-radius: 25px;
        padding: 10px 30px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.2);
    }
    
    /* Form Styling */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        padding: 10px 15px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102,126,234,0.2);
    }
    
    /* Section Headers */
    .section-header {
        font-size: 28px;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 20px;
        padding-bottom: 10px;
        border-bottom: 3px solid #667eea;
    }
    
    /* Info Box */
    .info-box {
        background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
        border-radius: 15px;
        padding: 20px;
        border-left: 4px solid #667eea;
        margin: 15px 0;
    }
    
    /* Success Box */
    .success-box {
        background: linear-gradient(135deg, #11998e20 0%, #38ef7d20 100%);
        border-radius: 15px;
        padding: 20px;
        border-left: 4px solid #38ef7d;
        margin: 15px 0;
    }
    
    /* Warning Box */
    .warning-box {
        background: linear-gradient(135deg, #F2994A20 0%, #F2C94C20 100%);
        border-radius: 15px;
        padding: 20px;
        border-left: 4px solid #F2C94C;
        margin: 15px 0;
    }
    
    /* Danger Box */
    .danger-box {
        background: linear-gradient(135deg, #eb334920 0%, #f45c4320 100%);
        border-radius: 15px;
        padding: 20px;
        border-left: 4px solid #eb3349;
        margin: 15px 0;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Table Styling */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    </style>
    """
