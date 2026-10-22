# AI_Teacher Integration Guide

## 📋 Overview

The **AI_Teacher** intervention system has been successfully integrated into the CodeCrafters Student Support System. This integration provides **AI-powered academic intervention** for students identified as high-risk due to academic issues (poor grades, low course completion rates, etc.).

---

## 🎯 System Architecture

### Current Setup
```
CodeCrafters (Main System)
├── Frontend: Streamlit Web App
├── Backend: Python Modules
│   ├── auth.py (User Management)
│   ├── students.py (Student Data)
│   └── intervention.py (NEW - AI Intervention)
├── Database: MySQL
└── AI: OLLAMA (Local LLM)
```

### Integration Components

#### 1. **Backend Integration** (`backend/intervention.py`)
- Manages intervention sessions for students
- Generates AI-powered lessons using OLLAMA
- Creates adaptive quizzes
- Tracks student progress
- MySQL-based persistence

#### 2. **Database Tables** (Automatically Created)
```sql
-- Intervention Sessions
intervention_sessions(
  id, student_id, domain, difficulty_level, start_date, status
)

-- Lessons Generated
lessons(
  id, session_id, topic, content, difficulty_level, created_at
)

-- Quiz Assessments
assessments(
  id, session_id, topic, questions, student_answers, score, total_questions
)

-- Progress Tracking
intervention_progress(
  id, student_id, domain, lessons_completed, assessments_completed, average_score
)
```

#### 3. **Streamlit UI** (`app.py`)
- New "🎓 Academic Intervention" tab in dashboard
- Student selection from high-risk academic students
- Three intervention modes:
  - **📚 Learn**: AI-generated personalized lessons
  - **❓ Quiz**: Adaptive quizzes with auto-grading
  - **📊 Progress**: Track improvement & learning analytics

---

## 🚀 Setup & Installation

### Prerequisites
1. **Python 3.9+**
2. **MySQL Server** (Already configured)
3. **OLLAMA** (for AI features)

### Step 1: Install OLLAMA

Download and install from [ollama.ai](https://ollama.ai)

For Windows:
```bash
# Download from releases page and run installer
ollama.exe run llama2  # Download model
```

For macOS:
```bash
brew install ollama
ollama run llama2
```

For Linux:
```bash
curl https://ollama.ai/install.sh | sh
ollama run llama2
```

### Step 2: Start OLLAMA Service

```bash
ollama serve
# OLLAMA will run on http://localhost:11434
```

Keep this terminal open while using the intervention system.

### Step 3: Update Requirements

```bash
cd c:\Users\Bharani\OneDrive\Desktop\CodeCrafters
pip install -r requirements.txt
```

New packages added:
- `requests>=2.31.0` (for OLLAMA API calls)
- `flask>=2.3.0` (optional, for future REST API)
- `flask-cors>=4.0.0` (optional, for future REST API)

### Step 4: Verify Environment

Update `.env` file (already done):
```env
# OLLAMA Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2
INTERVENTION_ENABLED=True
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

Navigate to the **"🎓 Academic Intervention"** tab in the dashboard.

---

## 📚 Usage Guide

### For Academic Intervention

#### 1. **Identify At-Risk Students**
- Students automatically marked as "High Risk" with "Academic Issue" reason
- Dashboard shows: Low grades, Failed courses, Poor completion rates

#### 2. **Assign Intervention**
1. Go to "🚨 High Risk" tab
2. Select student with academic issues
3. Click "Recommend Academic Intervention"
4. Direct to intervention system

#### 3. **Student Learning Pathway**

**Option A: Take a Lesson**
- Select domain (Data Structures, Algorithms, DBMS, etc.)
- Choose difficulty (Basic, Medium, Advanced)
- AI generates personalized lesson
- Student learns at own pace

**Option B: Take Assessment**
- Select topic
- AI generates quiz (5-20 questions)
- Get instant feedback
- Track score improvement

**Option C: View Progress**
- See lessons completed per domain
- View average scores
- Track improvement over time

---

## 🧠 AI Model Details

### OLLAMA Integration
- **Model**: `llama2` (default, can change in `.env`)
- **Features**:
  - Local deployment (no cloud, privacy-safe)
  - Adaptive difficulty levels
  - Context-aware explanations
  - Off-line capability

### Content Generation
- **Lessons**: Structured with intro, concepts, examples, takeaways
- **Quizzes**: Multiple choice with explanations
- **Processing**: Real-time generation (30-60 seconds per response)

---

## 📊 Data Flow

```
High-Risk Academic Student
         ↓
    Selected in Dashboard
         ↓
    Choose: Learn/Quiz/Progress
         ↓
    OLLAMA Generates Content
         ↓
    MySQL Stores Session Data
         ↓
    Updated Progress Tracked
         ↓
    Risk Score Recalculated
```

---

## 🔧 Configuration Options

### Available Domains
1. Data Structures
2. Algorithms
3. Database Management Systems
4. Operating Systems
5. Web Development
6. Object-Oriented Programming
7. System Design
8. Mathematics for CS

### Difficulty Levels
1. **Basic**: Beginner-friendly, simple explanations
2. **Medium**: Intermediate concepts with examples
3. **Advanced**: Complex topics with real-world use cases

### Quiz Configuration
- Questions: 5-20 (adjustable)
- Format: Multiple choice (A/B/C/D)
- Scoring: Automatic
- Feedback: Explanations provided

---

## 🔒 Security & Privacy

- ✅ All data stored locally in MySQL
- ✅ OLLAMA runs locally (no cloud upload)
- ✅ No external API calls except OLLAMA
- ✅ Student data encrypted in database
- ✅ Role-based access control maintained

---

## 📈 Measuring Effectiveness

### Tracked Metrics
1. **Engagement**
   - Lessons completed per student
   - Quiz attempts
   - Time spent

2. **Performance**
   - Average quiz scores
   - Score improvement over time
   - Domain-wise progress

3. **Outcome**
   - Reduced dropout rate
   - Improved GPA
   - Course completion rate

### Analytics Dashboard (Future)
- Visual reports of intervention impact
- Comparison: Before/After intervention
- Recommendations for next steps

---

## 🐛 Troubleshooting

### Issue: "OLLAMA Not Available" Warning
**Solution**:
1. Ensure OLLAMA is installed and running
2. Check: `http://localhost:11434/api/generate` is accessible
3. Verify firewall allows localhost connections
4. Restart OLLAMA service

### Issue: Slow Lesson Generation
**Solution**:
- Normal for local LLM (30-60 seconds)
- Use smaller model if needed: `ollama pull mistral`
- Update `.env`: `OLLAMA_MODEL=mistral`

### Issue: MySQL Connection Error
**Solution**:
1. Verify MySQL is running
2. Check `.env` credentials
3. Ensure database `user_auth` exists
4. Check firewall/port 3306

### Issue: Quiz Not Saving
**Solution**:
1. Verify intervention tables created: `SHOW TABLES` in MySQL
2. Check student ID exists
3. Ensure session created successfully
4. Review error logs

---

## 🔮 Future Enhancements

### Planned Features
1. **Adaptive Learning Paths**
   - Auto-recommend topics based on weak areas
   - Smart sequencing of lessons

2. **Real-time Progress Monitoring**
   - Parent/teacher notifications
   - Automatic alerts when score drops

3. **Intervention Effectiveness**
   - A/B testing different approaches
   - Predictive models for success

4. **Personalization**
   - Learning style adaptation
   - Content customization based on interests

5. **Integration with Course Management**
   - Link to actual course materials
   - Synchronized with curriculum

6. **Mobile App**
   - Access intervention on-the-go
   - Push notifications for assignments

---

## 📞 Support & Contributing

### For Issues
1. Check database logs for errors
2. Review OLLAMA server status
3. Verify `.env` configuration
4. Check MySQL user permissions

### For Contributions
1. Test new features locally
2. Update documentation
3. Add test cases for new modules
4. Submit PR with clear description

---

## 📄 File Structure

```
CodeCrafters/
├── app.py                          # Main Streamlit app (updated)
├── requirements.txt                # Dependencies (updated)
├── .env                           # Configuration (updated)
├── backend/
│   ├── auth.py                    # User authentication
│   ├── students.py                # Student management
│   └── intervention.py            # NEW - AI intervention
├── config/
│   └── config.py                 # Configuration classes (updated)
├── frontend/
│   └── styles.py                 # UI styling
├── model/
│   ├── dropout_model.pkl
│   └── features.pkl
└── docs/
    └── INTERVENTION_GUIDE.md     # This file
```

---

## ✅ Integration Checklist

- [x] `backend/intervention.py` created with all functions
- [x] Database tables auto-created on first run
- [x] Streamlit UI integrated with 3 tabs
- [x] OLLAMA configuration added to `.env`
- [x] Configuration classes updated in `config/config.py`
- [x] Dependencies added to `requirements.txt`
- [x] High-risk academic students identified
- [x] Progress tracking implemented
- [x] UI styled consistently with existing design
- [x] Documentation completed

---

## 🎉 Summary

The AI_Teacher intervention system is now fully integrated! 

**Next Steps**:
1. Start OLLAMA service
2. Run Streamlit app
3. Navigate to "🎓 Academic Intervention" tab
4. Select a high-risk student
5. Start intervention

For detailed API usage, see `backend/intervention.py` docstrings.

---

*Last Updated: April 2026*
*Integration: AI_Teacher → CodeCrafters*
