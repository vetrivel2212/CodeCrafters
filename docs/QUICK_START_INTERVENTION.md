# AI_Teacher Integration - Quick Start

## ⚡ 5-Minute Setup

### 1. Install OLLAMA (5 min)
- Download: https://ollama.ai
- Install & run: `ollama serve`
- Keep terminal open

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start Application
```bash
streamlit run app.py
```

### 4. Access Intervention
- Login to dashboard
- Click "🎓 Academic Intervention" tab
- Select high-risk student
- Start learning!

---

## 📱 User Journey

### For Teachers/Admins
```
1. Go to "🚨 High Risk" tab
   ↓
2. See academic dropout students
   ↓
3. Click "🎓 Academic Intervention"
   ↓
4. Select student to help
   ↓
5. Assign lesson or quiz
```

### For Students (if direct access)
```
1. Receive intervention link
   ↓
2. Login to system
   ↓
3. Select "Learn" or "Quiz"
   ↓
4. AI generates personalized content
   ↓
5. Track progress in real-time
```

---

## 🎓 Available Domains
- Data Structures
- Algorithms  
- Database Management Systems
- Operating Systems
- Web Development
- Object-Oriented Programming
- System Design
- Mathematics for CS

---

## 📊 What Gets Tracked

| Metric | Captured |
|--------|----------|
| Lessons Completed | ✅ Per domain |
| Quiz Attempts | ✅ Score & date |
| Average Score | ✅ By domain |
| Last Updated | ✅ Timestamp |
| Session Status | ✅ In progress/Complete |

---

## 🔧 System Requirements

| Component | Requirement |
|-----------|-------------|
| OLLAMA | Running on localhost:11434 |
| MySQL | Connected with credentials in .env |
| Python | 3.9+ installed |
| RAM | 4GB minimum (8GB recommended) |
| Storage | 10GB for OLLAMA models |

---

## ✅ Configuration Checklist

- [ ] OLLAMA downloaded & installed
- [ ] `ollama serve` running in background
- [ ] MySQL server running
- [ ] `.env` file configured correctly
- [ ] `pip install -r requirements.txt` completed
- [ ] No errors on `streamlit run app.py`
- [ ] Can see "🎓 Academic Intervention" tab
- [ ] Can select high-risk students

---

## 🚀 Core Features

### Lesson Generation
```
1. Teacher selects domain + difficulty
2. AI generates lesson via OLLAMA
3. Student reads personalized content
4. Saved to progress history
```

### Quiz System
```
1. Select topic + question count
2. AI creates adaptive quiz
3. Student takes quiz
4. Auto-scored & feedback provided
5. Score saved to progress
```

### Progress Tracking
```
1. View all completed lessons
2. See average domain scores
3. Track improvement over time
4. Visual analytics available
```

---

## 💡 Tips & Best Practices

1. **First Time Setup**
   - OLLAMA takes 5-10 min to download model
   - First lesson/quiz may take 30-60 seconds
   - This is normal! Subsequent requests are faster

2. **For Students**
   - Start with **Basic** level
   - Progress to **Advanced** as confidence builds
   - Retake quizzes to improve scores

3. **For Teachers**
   - Use lessons for **concept teaching**
   - Use quizzes for **knowledge verification**
   - Monitor progress dashboard weekly

4. **Performance Tips**
   - Keep OLLAMA service running
   - Ensure MySQL is accessible
   - Monitor system RAM usage
   - Use lighter OLLAMA models if slow

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "OLLAMA Not Available" | Check `ollama serve` is running on terminal |
| MySQL Connection Error | Verify username/password in .env |
| Slow Lesson Generation | Normal first time; restart app if frozen |
| Student Not Found | Go to "High Risk" tab to verify students exist |
| Quiz Not Saving | Check MySQL permissions & connection |

---

## 📞 Getting Help

### Check These First
1. OLLAMA terminal - Is it running?
2. MySQL status - Is database online?
3. .env file - Are all values correct?
4. Streamlit logs - Any error messages?

### Common Issues
- **"OLLAMA not found"**: Make sure `ollama serve` is running
- **"MySQL error"**: Verify credentials in `.env`
- **"No students"**: Add students in "➕ Add Student" tab first
- **"Page blank"**: Hard refresh browser (Ctrl+Shift+R)

---

## 📈 Next Steps

### Immediate (Today)
- [ ] Install OLLAMA
- [ ] Start OLLAMA service
- [ ] Run Streamlit app
- [ ] Test with sample student

### Short Term (This Week)
- [ ] Assign lessons to at-risk students
- [ ] Monitor first quiz attempts
- [ ] Verify score tracking
- [ ] Check database entries

### Long Term (This Month)
- [ ] Measure dropout rate change
- [ ] Collect student feedback
- [ ] Optimize domain/difficulty mix
- [ ] Plan expansion features

---

## 📚 Full Documentation

See `docs/INTERVENTION_GUIDE.md` for:
- Complete setup guide
- Architecture details
- API documentation
- Security guidelines
- Future roadmap

---

## 🎉 You're Ready!

All systems are integrated and ready to use.

**Next command to run:**
```bash
ollama serve
```

Then in another terminal:
```bash
streamlit run app.py
```

Enjoy the AI-powered intervention system! 🚀
