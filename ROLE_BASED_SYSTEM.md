# Role-Based System Implementation
**EduSupport AI - Teacher & Student Separation with Messaging**

---

## 📋 Overview

The application has been completely refactored to support two distinct user experiences:
- **👨‍🏫 Teachers/Admin**: Full student management, analytics, and communication tools
- **👨‍🎓 Students**: Learning resources, progress tracking, and teacher communication

---

## 👨‍🏫 TEACHER INTERFACE

### Navigation Menu
Teachers have access to:
1. **📊 Overview** - Dashboard with analytics and student metrics
2. **➕ Add Student** - Add new students and predict dropout risk
3. **✅ Low Risk** - View and manage low-risk students
4. **⚠️ Medium Risk** - Monitor students needing mild intervention
5. **🚨 High Risk** - Critical alerts for at-risk students
6. **💰 Financial Aid** - Scholarship and financial assistance resources
7. **🎓 Academic Intervention** - AI-powered learning modules for students
8. **💬 Messages** - Send/receive messages with students
9. **🔔 Alerts** - System notifications about critical student issues

### Teacher Features

#### 1. Student Management
- Add new students with demographic and academic data
- Predict dropout probability using ML model
- Categorize students by risk level
- View detailed student profiles
- Delete/archive student records

#### 2. Messages System
- **Send messages** to individual students
- **Receive replies** from students
- **Conversation history** - View all messages with a student
- **Draft interface** - Compose and schedule messages
- **Inbox view** - See all active conversations
- Subject lines for organized communication

#### 3. Alert System
- Real-time notifications for high-risk students
- Automatic alerts when students require intervention
- Risk score and primary factors displayed
- Quick action buttons for interventions

#### 4. Financial Aid Resources
- View list of students with financial challenges
- Access to 6 government scholarship portals
- Access to 8 NGO and private scholarship opportunities
- Direct links to apply for financial aid

#### 5. Academic Intervention
- AI-powered lesson generation for struggling students
- Customizable difficulty levels (basic, medium, advanced)
- Practice quiz generation
- Student progress tracking

---

## 👨‍🎓 STUDENT INTERFACE

### Navigation Menu
Students have access to:
1. **📚 My Dashboard** - Quick access hub for all resources
2. **📖 Learning** - AI-powered personalized lessons
3. **💬 Messages** - Communication with instructors
4. **🎯 Progress** - Track learning and academic development
5. **⚙️ Settings** - Account management and preferences

### Student Features

#### 1. Dashboard
- Quick access to all resources
- Navigation buttons to learning modules
- Personalized welcome message
- Overview of available features

#### 2. Learning Modules
- **Lesson Generation** - Request AI-generated study materials
- **Subject Selection** - Choose from available domains
- **Difficulty Levels** - Select appropriate learning level
  - 🟢 Basic - Beginner-friendly explanations
  - 🟡 Medium - Intermediate with examples
  - 🔴 Advanced - Complex concepts and applications
- **Instant Content** - AI generates lessons on demand

#### 3. Messaging System
- **View Messages** - Read messages from teachers
- **Message Status** - See which messages are new/read
- **Automatic Mark as Read** - Messages marked read when viewed
- **Send Replies** - Compose responses to teacher messages
- **Subject Support** - Messages include subject lines

#### 4. Progress Tracking
- View completed lessons and quizzes
- Track average scores
- Monitor study hours
- See learning analytics

#### 5. Account Settings
- View profile information (name, email, role)
- Update account details
- Change password securely
- Account help and support options

---

## 💬 MESSAGING SYSTEM

### Database Schema
```sql
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    sender_role VARCHAR(50) NOT NULL,
    recipient_id INT NOT NULL,
    student_id INT,
    subject VARCHAR(255),
    message_text LONGTEXT NOT NULL,
    is_read TINYINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(id),
    FOREIGN KEY (recipient_id) REFERENCES users(id)
)
```

### Message Functions

#### Teacher-Side Functions
- `send_message()` - Send message to student
- `get_conversation()` - Retrieve full conversation history
- `get_inbox()` - List all conversations with unread counts
- `get_teacher_messages()` - Get all messages sent to teacher
- `get_unread_messages()` - Count unread messages

#### Student-Side Functions
- `get_student_messages()` - Retrieve all messages from teachers
- `mark_as_read()` - Mark message as read
- `send_message()` - Reply to teacher messages

### Message Features
✅ **Conversation Threading** - All messages with one user grouped
✅ **Unread Indicators** - Badge showing unread message count
✅ **Timestamps** - Automatic timestamps on all messages
✅ **Subject Lines** - Support for message subjects
✅ **Role Tracking** - System knows who's sending (teacher/student)
✅ **Read Status** - Track which messages have been read

---

## 🔐 Authentication & Roles

### User Roles
1. **teacher** - Full administrative access, student management
2. **student** - Limited access, learning-focused features
3. **admin** - System-wide administrative access
4. **counselor** - Counseling/support role access

### Role-Based Access Control
The app automatically:
- Detects user role on login
- Shows appropriate navigation menu
- Displays relevant features and data
- Restricts sensitive operations to authorized roles

---

## 📊 Message Flow Examples

### Teacher Sends Message to Student
1. Teacher navigates to **💬 Messages**
2. Selects student from conversation list
3. Types message in compose area
4. Clicks "📤 Send Message"
5. Message appears in conversation thread
6. Student receives notification

### Student Receives & Replies
1. Student logs in → sees message notification
2. Student navigates to **💬 Messages**
3. Views messages from teachers
4. Reads message (auto-marked as read)
5. Composes reply
6. Clicks "📤 Send Message"
7. Teacher receives response

---

## 📁 File Structure

```
backend/
├── auth.py                  # User authentication & roles
├── students.py             # Student management
├── intervention.py         # AI learning modules
├── messages.py             # NEW: Messaging system
└── __init__.py

app.py
├── dashboard()             # Main routing based on role
├── render_overview()       # Teacher analytics
├── render_add_student()    # Student entry
├── render_low/med/high_risk()  # Risk management
├── render_financial_aid()  # Scholarship resources
├── render_academic_intervention()  # AI tutor
├── render_teacher_messages()  # NEW: Teacher messaging
├── render_alerts()         # NEW: Alert system
├── render_student_dashboard()  # NEW: Student home
├── render_student_learning()   # NEW: Student lessons
├── render_student_messages()   # NEW: Student messaging
├── render_student_progress()   # NEW: Progress tracking
└── render_student_settings()   # NEW: Account settings
```

---

## 🚀 How to Use

### For Teachers
1. **Login** with teacher/admin account
2. **Add students** using the "➕ Add Student" section
3. **Monitor students** through Overview and Risk levels
4. **Send messages** via the "💬 Messages" section
5. **View alerts** in the "🔔 Alerts" section
6. **Create interventions** using Academic Intervention

### For Students
1. **Login** with student account
2. **View dashboard** to see available features
3. **Request lessons** from the "📖 Learning" section
4. **Check messages** from teachers
5. **Track progress** in the "🎯 Progress" section
6. **Update profile** in the "⚙️ Settings" section

---

## ✨ Key Improvements

✅ **Separation of Concerns** - Different UIs for different roles
✅ **Personalized Experience** - Each role sees relevant features
✅ **Direct Communication** - Teachers and students can message
✅ **Privacy** - Students can't access full student database
✅ **Scalability** - System can easily add new roles
✅ **User-Friendly** - Intuitive navigation for both roles

---

## 🔄 Future Enhancements

Potential additions:
- Real-time notifications for new messages
- Message search functionality
- Scheduled message delivery
- Message templates for common scenarios
- Message attachments/file sharing
- Group messaging for classes
- Student-to-student peer messaging
- Automatic message translations
- Email notification integration

---

## 📞 Support

For issues or questions:
- Teachers: Contact system administrator
- Students: Contact your course instructor via Messages
