"""
CSS Styling module for the Streamlit application.
Professional design with improved colors and contrast.
"""

def get_custom_css():
    """Return the complete custom CSS for the application."""
    return """
    <style>
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
    }
    
    /* Main Background - Clean White */
    .stApp {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        background-attachment: fixed;
    }
    
    /* Hide the black Streamlit header bar */
    [data-testid="stHeader"] {
        display: none !important;
    }
    
    .stDecoration {
        display: none !important;
    }
    
    /* Remove default Streamlit margins */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Smooth Scrolling */
    html {
        scroll-behavior: smooth;
    }
    
    /* Card Base Styling */
    .card {
        background: white;
        border-radius: 16px;
        padding: 28px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07), 0 10px 20px rgba(0, 0, 0, 0.05);
        margin: 16px 0;
        border: 1px solid #e2e8f0;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .card:hover {
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1), 0 12px 28px rgba(0, 0, 0, 0.08);
        transform: translateY(-2px);
    }
    
    .card-gradient {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
        border: 1px solid #e2e8f0;
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        color: white;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.25);
        border: none;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.35);
    }
    
    .metric-card-green {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
    }
    
    .metric-card-green:hover {
        box-shadow: 0 8px 20px rgba(16, 185, 129, 0.35);
    }
    
    .metric-card-yellow {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        box-shadow: 0 4px 12px rgba(245, 158, 11, 0.25);
    }
    
    .metric-card-yellow:hover {
        box-shadow: 0 8px 20px rgba(245, 158, 11, 0.35);
    }
    
    .metric-card-red {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.25);
    }
    
    .metric-card-red:hover {
        box-shadow: 0 8px 20px rgba(239, 68, 68, 0.35);
    }
    
    .metric-number {
        font-size: 36px;
        font-weight: 700;
        margin: 10px 0;
        color: white;
    }
    
    .metric-label {
        font-size: 14px;
        opacity: 0.95;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: white;
        font-weight: 600;
    }
    
    /* Message Box Styling */
    .message-container {
        background: white;
        border-radius: 16px;
        padding: 20px;
        border: 1px solid #e2e8f0;
        height: 400px;
        overflow-y: auto;
        scroll-behavior: smooth;
    }
    
    .message-sender {
        display: flex;
        justify-content: flex-end;
        margin: 12px 0;
    }
    
    .message-recipient {
        display: flex;
        justify-content: flex-start;
        margin: 12px 0;
    }
    
    .message-bubble {
        padding: 14px 18px;
        border-radius: 14px;
        max-width: 70%;
        word-wrap: break-word;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }
    
    .message-bubble-sender {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
    }
    
    .message-bubble-recipient {
        background: #f3f4f6;
        color: #1f2937;
    }
    
    .message-time {
        font-size: 12px;
        opacity: 0.7;
        margin-top: 6px;
        font-weight: 500;
    }
    
    /* Auth Card */
    .auth-card {
        background: white;
        border-radius: 20px;
        padding: 48px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
        border: 1px solid #e2e8f0;
    }
    
    .auth-title {
        font-size: 32px;
        font-weight: 700;
        color: #1e293b;
        text-align: center;
        margin-bottom: 12px;
    }
    
    .auth-subtitle {
        font-size: 16px;
        color: #64748b;
        text-align: center;
        margin-bottom: 28px;
        font-weight: 500;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #1e293b;
        font-weight: 700;
    }
    
    h1 { font-size: 32px; }
    h2 { font-size: 28px; }
    h3 { font-size: 24px; }
    
    /* Inputs */
    input, textarea, select {
        background: white !important;
        color: #1e293b !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 10px !important;
        padding: 12px 14px !important;
        font-size: 14px !important;
        transition: all 0.3s ease !important;
    }
    
    input:focus, textarea:focus, select:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.1) !important;
        background: white !important;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        padding: 8px 16px;
        font-weight: 600;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        font-size: 12px;
        letter-spacing: 0.3px;
        color: #1e293b !important;
        height: auto !important;
        background: white !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
    }
    
    /* All button text - black for white backgrounds */
    button {
        color: #1e293b !important;
    }
    
    button span {
        color: #1e293b !important;
        text-align: center !important;
    }
    
    button p {
        color: #1e293b !important;
    }
    
    button div {
        color: #1e293b !important;
    }
    
    .stButton > button span {
        color: #1e293b !important;
    }
    
    /* Selectbox styling for better visibility */
    [data-baseweb="select"] {
        background: white !important;
    }
    
    [data-baseweb="select"] span {
        color: #1e293b !important;
    }
    
    /* Fix text in dark elements */
    [data-baseweb="button"] {
        color: #1e293b !important;
    }
    
    [data-baseweb="button"] span {
        color: #1e293b !important;
    }
    
    /* Student Card */
    .student-card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.07);
        border-left: 5px solid #3b82f6;
        margin: 12px 0;
        transition: all 0.3s ease;
    }
    
    .student-card:hover {
        transform: translateX(4px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    }
    
    .student-card-low {
        border-left-color: #10b981;
    }
    
    .student-card-medium {
        border-left-color: #f59e0b;
    }
    
    .student-card-high {
        border-left-color: #ef4444;
    }
    
    /* Info Boxes */
    .info-box {
        background: #eff6ff;
        border-radius: 12px;
        padding: 16px 20px;
        border-left: 4px solid #3b82f6;
        margin: 16px 0;
    }
    
    .info-box p {
        color: #0c4a6e;
        margin: 0;
        font-weight: 500;
    }
    
    .success-box {
        background: #f0fdf4;
        border-left-color: #10b981;
    }
    
    .success-box p {
        color: #064e3b;
    }
    
    .warning-box {
        background: #fffbeb;
        border-left-color: #f59e0b;
    }
    
    .warning-box p {
        color: #78350f;
    }
    
    .danger-box {
        background: #fef2f2;
        border-left-color: #ef4444;
    }
    
    .danger-box p {
        color: #7f1d1d;
    }
    
    /* Text Colors */
    p, span, div, label, a {
        color: #1e293b !important;
    }
    
    /* Ensure link colors are visible */
    a {
        color: #3b82f6 !important;
    }
    
    a:hover {
        color: #2563eb !important;
    }
    
    /* Tab text visibility */
    [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 12px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
        color: #1e293b !important;
    }
    
    [data-baseweb="tab"] span {
        color: #1e293b !important;
    }
    
    [data-baseweb="tab"][aria-selected="true"] {
        color: #3b82f6 !important;
    }
    
    [data-baseweb="tab"][aria-selected="true"] span {
        color: #3b82f6 !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #1e293b;
    }
    
    /* Tab Styling */
    [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 12px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        margin: 24px 0;
    }
    
    /* Ensure all label text is visible */
    label {
        color: #1e293b !important;
        font-weight: 500;
    }
    
    /* Radio buttons and checkboxes */
    [role="radio"], [role="checkbox"] {
        color: #1e293b !important;
    }
    
    /* Form elements */
    .stSelectbox label {
        color: #1e293b !important;
    }
    
    .stRadio label {
        color: #1e293b !important;
    }
    
    .stCheckbox label {
        color: #1e293b !important;
    }
    
    /* Markdown content */
    .stMarkdown {
        color: #1e293b !important;
    }
    
    .stMarkdown p {
        color: #1e293b !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #1e293b !important;
    }
    
    /* Slider labels */
    .stSlider label {
        color: #1e293b !important;
    }
    
    /* Text input labels */
    .stTextInput label {
        color: #1e293b !important;
    }
    
    .stTextArea label {
        color: #1e293b !important;
    }
    
    /* Number input */
    .stNumberInput label {
        color: #1e293b !important;
    }
    
    /* Select box */
    .stSelectbox label {
        color: #1e293b !important;
    }
    
    /* Multiselect */
    .stMultiselect label {
        color: #1e293b !important;
    }
    
    /* Date input */
    .stDateInput label {
        color: #1e293b !important;
    }
    
    /* Time input */
    .stTimeInput label {
        color: #1e293b !important;
    }
    
    /* Ensure metric text is always white on colored backgrounds */
    .metric-card p, .metric-card span, .metric-card div {
        color: white !important;
    }
    
    /* Ensure button text is always visible */
    .stButton button, .stDownloadButton button {
        color: white !important;
        font-weight: 600;
    }
    
    /* Table Styling */
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Smooth Animations */
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .stApp > * {
        animation: slideIn 0.3s ease-out;
    }
    
    /* **CRITICAL: Black Box Text Visibility** */
    
    /* Dark/Black select boxes - ensure white text */
    [data-baseweb="select"] > div > div {
        background: white !important;
        color: #1e293b !important;
    }
    
    [data-baseweb="select__option"] {
        background: white !important;
        color: #1e293b !important;
    }
    
    [data-baseweb="select__option"]:hover {
        background: #f0f4f8 !important;
        color: #1e293b !important;
    }
    
    /* Dropdown menus - ensure white text */
    [data-baseweb="menu"]:not([role="listbox"]) {
        background: white !important;
    }
    
    [data-baseweb="menu"] [role="option"] {
        background: white !important;
        color: #1e293b !important;
    }
    
    [data-baseweb="menu"] [role="option"]:hover {
        background: #f0f4f8 !important;
        color: #1e293b !important;
    }
    
    /* All dark backgrounds get white text */
    [style*="background: rgb(26, 28, 46)"] {
        color: white !important;
    }
    
    [style*="background: rgb(40, 44, 52)"] {
        color: white !important;
    }
    
    [style*="background: #1a1c2e"] {
        color: white !important;
    }
    
    [style*="background-color: rgb(26, 28, 46)"] {
        color: white !important;
    }
    
    [style*="backgroundColor: rgb(26, 28, 46)"] {
        color: white !important;
    }
    
    /* Dark select/dropdown styling */
    .stSelectbox > div:first-child {
        background: white !important;
    }
    
    .stSelectbox [data-baseweb="select"] {
        background: white !important;
    }
    
    /* Combobox styling */
    [data-baseweb="combobox"] input {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* Ensure all input-like elements have dark text on light background */
    [data-baseweb="input"] {
        background: white !important;
        color: #1e293b !important;
    }
    
    [data-baseweb="input"] input {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* Spinner (number input) */
    .stNumberInput input {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* All input values must be dark text */
    input::placeholder {
        color: #94a3b8 !important;
    }
    
    /* Select dropdown value text */
    [data-baseweb="select"] span {
        color: #1e293b !important;
    }
    
    /* Ensure selectbox options are always visible */
    select, select > option {
        background: white !important;
        color: #1e293b !important;
    }
    
    /* Override any dark theme interference */
    .stApp [data-testid="selectbox-container"] {
        background: white !important;
    }
    
    .stApp [data-testid="selectbox-container"] [data-baseweb="select"] {
        background: white !important;
    }
    
    /* Ensure text is readable in all select states */
    [role="listbox"] {
        background: white !important;
        color: #1e293b !important;
    }
    
    [role="option"] {
        background: white !important;
        color: #1e293b !important;
    }
    
    [role="option"][aria-selected="true"] {
        background: #dbeafe !important;
        color: #1e293b !important;
    }
    
    [role="option"]:hover {
        background: #f0f4f8 !important;
        color: #1e293b !important;
    }
    
    /* Selectbox container */
    [data-baseweb="select__popup"] {
        background: white !important;
    }
    
    /* Ensure all text in any dark element is white */
    div[style*="rgb(26"] *, 
    div[style*="rgb(40"] *,
    div[style*="#1a1c"] *,
    div[style*="#28"] * {
        color: white !important;
    }
    
    /* Sidebar text visibility */
    [data-testid="stSidebar"] * {
        color: #1e293b !important;
    }
    
    [data-testid="stSidebar"] a {
        color: #3b82f6 !important;
    }
    
    /* Ensure button text is always visible regardless of background */
    button * {
        color: inherit !important;
    }
    
    /* Any element with dark background should have white text as fallback */
    *[style*="background-color: rgb("] {
        color: white !important;
    }
    
    /* Logout button specific styling */
    .stButton button[aria-label*="ogout"],
    .stButton button:contains("Logout"),
    button:contains("Logout") {
        color: white !important;
    }
    
    /* Make sure all button text is white */
    .stButton > button {
        color: white !important;
    }
    
    .stButton > button span {
        color: white !important;
    }
    
    /* Clickable card styling */
    .login-card, .role-card {
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .login-card:hover, .role-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.15);
    }
    
    /* Home page login buttons container */
    .home-login-buttons {
        width: 100%;
    }
    
    /* Direct button styling for home login */
    .home-login-buttons .stButton {
        width: 100% !important;
    }
    
    /* Override button styling - make it dominant */
    .home-login-buttons button {
        height: 180px !important;
        border-radius: 20px !important;
        font-size: 1.1em !important;
        line-height: 1.6 !important;
        border: none !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        text-align: center !important;
        padding: 20px !important;
        background-color: orange !important;
        background-image: none !important;
        color: white !important;
    }
    
    /* Ensure all text in button is white for colored buttons */
    .home-login-buttons button,
    .home-login-buttons button *,
    .home-login-buttons button span,
    .home-login-buttons button p,
    .home-login-buttons button div {
        color: white !important;
        font-weight: 700 !important;
    }
    
    /* Student button - first button (cyan) */
    .home-login-buttons:first-of-type button,
    .stColumn:first-child .home-login-buttons button {
        background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%) !important;
        box-shadow: 0 10px 40px rgba(0, 212, 255, 0.3) !important;
    }
    
    .home-login-buttons:first-of-type button:hover,
    .stColumn:first-child .home-login-buttons button:hover {
        transform: translateY(-5px) !important;
        box-shadow: 0 15px 50px rgba(0, 212, 255, 0.5) !important;
    }
    
    /* Teacher button - second button (coral/orange) */
    .home-login-buttons:last-of-type button,
    .stColumn:last-child .home-login-buttons button {
        background: linear-gradient(135deg, #ff6b6b 0%, #ffa726 100%) !important;
        box-shadow: 0 10px 40px rgba(255, 107, 107, 0.3) !important;
    }
    
    .home-login-buttons:last-of-type button:hover,
    .stColumn:last-child .home-login-buttons button:hover {
        transform: translateY(-5px) !important;
        box-shadow: 0 15px 50px rgba(255, 107, 107, 0.5) !important;
    }
    
    /* Remove any default button styling that might override */
    .home-login-buttons .stButton > button {
        background: inherit !important;
        color: inherit !important;
    }
    </style>
    """
