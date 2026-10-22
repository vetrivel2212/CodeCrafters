"""
Student management module for CRUD operations.
Handles student data storage and retrieval.
"""
import mysql.connector
from .auth import get_connection

def init_students_table():
    """Initialize the students table in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_name VARCHAR(255) NOT NULL,
            student_id VARCHAR(50) UNIQUE NOT NULL,
            age_at_enrollment INT,
            mothers_qualification INT,
            fathers_qualification INT,
            debtor TINYINT DEFAULT 0,
            tuition_fees_up_to_date TINYINT DEFAULT 1,
            scholarship_holder TINYINT DEFAULT 0,
            cu_1st_sem_enrolled INT DEFAULT 0,
            cu_1st_sem_approved INT DEFAULT 0,
            cu_1st_sem_grade FLOAT DEFAULT 0,
            cu_1st_sem_without_eval INT DEFAULT 0,
            cu_2nd_sem_enrolled INT DEFAULT 0,
            cu_2nd_sem_approved INT DEFAULT 0,
            cu_2nd_sem_grade FLOAT DEFAULT 0,
            cu_2nd_sem_without_eval INT DEFAULT 0,
            probability FLOAT,
            risk_level VARCHAR(50),
            reason VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_student(student_data, probability, risk_level, reason):
    """Add a new student with prediction results."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO students (
                student_name, student_id, age_at_enrollment,
                mothers_qualification, fathers_qualification,
                debtor, tuition_fees_up_to_date, scholarship_holder,
                cu_1st_sem_enrolled, cu_1st_sem_approved, cu_1st_sem_grade, cu_1st_sem_without_eval,
                cu_2nd_sem_enrolled, cu_2nd_sem_approved, cu_2nd_sem_grade, cu_2nd_sem_without_eval,
                probability, risk_level, reason
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            student_data['student_name'], student_data['student_id'], student_data['age_at_enrollment'],
            student_data['mothers_qualification'], student_data['fathers_qualification'],
            student_data['debtor'], student_data['tuition_fees_up_to_date'], student_data['scholarship_holder'],
            student_data['cu_1st_sem_enrolled'], student_data['cu_1st_sem_approved'], 
            student_data['cu_1st_sem_grade'], student_data['cu_1st_sem_without_eval'],
            student_data['cu_2nd_sem_enrolled'], student_data['cu_2nd_sem_approved'],
            student_data['cu_2nd_sem_grade'], student_data['cu_2nd_sem_without_eval'],
            probability, risk_level, reason
        ))
        conn.commit()
        return True, "Student added successfully!"
    except mysql.connector.IntegrityError:
        return False, "Student ID already exists!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def update_student(student_id, student_data, probability, risk_level, reason):
    """Update an existing student's data and prediction."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE students SET
                student_name = %s, age_at_enrollment = %s,
                mothers_qualification = %s, fathers_qualification = %s,
                debtor = %s, tuition_fees_up_to_date = %s, scholarship_holder = %s,
                cu_1st_sem_enrolled = %s, cu_1st_sem_approved = %s, 
                cu_1st_sem_grade = %s, cu_1st_sem_without_eval = %s,
                cu_2nd_sem_enrolled = %s, cu_2nd_sem_approved = %s,
                cu_2nd_sem_grade = %s, cu_2nd_sem_without_eval = %s,
                probability = %s, risk_level = %s, reason = %s
            WHERE student_id = %s
        ''', (
            student_data['student_name'], student_data['age_at_enrollment'],
            student_data['mothers_qualification'], student_data['fathers_qualification'],
            student_data['debtor'], student_data['tuition_fees_up_to_date'], student_data['scholarship_holder'],
            student_data['cu_1st_sem_enrolled'], student_data['cu_1st_sem_approved'],
            student_data['cu_1st_sem_grade'], student_data['cu_1st_sem_without_eval'],
            student_data['cu_2nd_sem_enrolled'], student_data['cu_2nd_sem_approved'],
            student_data['cu_2nd_sem_grade'], student_data['cu_2nd_sem_without_eval'],
            probability, risk_level, reason, student_id
        ))
        conn.commit()
        return True, "Student updated successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def delete_student(student_id):
    """Delete a student by student_id and remove associated user accounts."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # First, delete the user account(s) associated with this student_id
        cursor.execute('DELETE FROM users WHERE student_id = %s', (student_id,))
        
        # Then, delete the student record
        cursor.execute('DELETE FROM students WHERE student_id = %s', (student_id,))
        
        conn.commit()
        return True, "Student and associated user account(s) deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_all_students():
    """Get all students from the database."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM students ORDER BY created_at DESC')
    students = cursor.fetchall()
    conn.close()
    return students

def get_students_by_risk(risk_level):
    """Get students filtered by risk level."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM students WHERE risk_level = %s ORDER BY probability DESC', (risk_level,))
    students = cursor.fetchall()
    conn.close()
    return students

def get_student_by_id(student_id):
    """Get a single student by student_id."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM students WHERE student_id = %s', (student_id,))
    student = cursor.fetchone()
    conn.close()
    return student

def get_risk_counts():
    """Get count of students by risk level."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT risk_level, COUNT(*) as count 
        FROM students 
        GROUP BY risk_level
    ''')
    results = cursor.fetchall()
    conn.close()
    return {r['risk_level']: r['count'] for r in results}

def get_total_students():
    """Get total number of students."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM students')
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_student_by_student_id(student_id):
    """Get student data by student_id (used for student login)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM students WHERE student_id = %s', (student_id,))
    student = cursor.fetchone()
    conn.close()
    return student

def update_student_profile(student_id, student_data):
    """Allow a student to update their own profile information."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE students SET
                age_at_enrollment = %s,
                mothers_qualification = %s,
                fathers_qualification = %s,
                debtor = %s,
                tuition_fees_up_to_date = %s,
                scholarship_holder = %s,
                cu_1st_sem_enrolled = %s,
                cu_1st_sem_approved = %s,
                cu_1st_sem_grade = %s,
                cu_1st_sem_without_eval = %s,
                cu_2nd_sem_enrolled = %s,
                cu_2nd_sem_approved = %s,
                cu_2nd_sem_grade = %s,
                cu_2nd_sem_without_eval = %s
            WHERE student_id = %s
        ''', (
            student_data.get('age_at_enrollment'),
            student_data.get('mothers_qualification'),
            student_data.get('fathers_qualification'),
            student_data.get('debtor'),
            student_data.get('tuition_fees_up_to_date'),
            student_data.get('scholarship_holder'),
            student_data.get('cu_1st_sem_enrolled'),
            student_data.get('cu_1st_sem_approved'),
            student_data.get('cu_1st_sem_grade'),
            student_data.get('cu_1st_sem_without_eval'),
            student_data.get('cu_2nd_sem_enrolled'),
            student_data.get('cu_2nd_sem_approved'),
            student_data.get('cu_2nd_sem_grade'),
            student_data.get('cu_2nd_sem_without_eval'),
            student_id
        ))
        conn.commit()
        conn.close()
        return True, "Profile updated successfully!"
    except Exception as e:
        conn.close()
        return False, str(e)

# ===============================================
# PROGRESS & INTERVENTION TRACKING FUNCTIONS
# ===============================================

def init_progress_and_intervention_tables():
    """Initialize tables for progress and intervention tracking."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Student Progress Table - Track learning journey
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_progress (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(50) NOT NULL,
            domain VARCHAR(100),
            lessons_completed INT DEFAULT 0,
            quizzes_taken INT DEFAULT 0,
            avg_quiz_score FLOAT DEFAULT 0,
            total_study_hours FLOAT DEFAULT 0,
            last_activity TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            UNIQUE KEY unique_student_domain (student_id, domain)
        )
    ''')
    
    # Student Interventions Table - Main intervention tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_interventions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(50) NOT NULL,
            intervention_type VARCHAR(50),
            risk_level VARCHAR(50),
            reason VARCHAR(255),
            status VARCHAR(50) DEFAULT 'pending',
            assigned_teacher_id INT,
            start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completion_date TIMESTAMP NULL,
            target_completion_date TIMESTAMP NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (assigned_teacher_id) REFERENCES users(id) ON DELETE SET NULL,
            INDEX idx_student_status (student_id, status),
            INDEX idx_risk_level (risk_level)
        )
    ''')
    
    # Intervention Activities Table - Track specific actions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS intervention_activities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            intervention_id INT NOT NULL,
            activity_type VARCHAR(100),
            activity_description TEXT,
            activity_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status VARCHAR(50) DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (intervention_id) REFERENCES student_interventions(id) ON DELETE CASCADE,
            INDEX idx_intervention_id (intervention_id)
        )
    ''')
    
    # Intervention Follow-ups Table - Teacher notes and actions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS intervention_follow_ups (
            id INT AUTO_INCREMENT PRIMARY KEY,
            intervention_id INT NOT NULL,
            teacher_id INT NOT NULL,
            notes TEXT,
            follow_up_date TIMESTAMP,
            next_action VARCHAR(255),
            attachment_path VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (intervention_id) REFERENCES student_interventions(id) ON DELETE CASCADE,
            FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_intervention_id (intervention_id),
            INDEX idx_teacher_id (teacher_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def create_or_update_student_progress(student_id, domain, lessons=None, quizzes=None, score=None, hours=None):
    """Create or update student progress for a domain."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Check if record exists
        cursor.execute('SELECT id FROM student_progress WHERE student_id = %s AND domain = %s', 
                      (student_id, domain))
        exists = cursor.fetchone()
        
        if exists:
            # Update existing record
            updates = []
            params = []
            if lessons is not None:
                updates.append('lessons_completed = %s')
                params.append(lessons)
            if quizzes is not None:
                updates.append('quizzes_taken = %s')
                params.append(quizzes)
            if score is not None:
                updates.append('avg_quiz_score = %s')
                params.append(score)
            if hours is not None:
                updates.append('total_study_hours = %s')
                params.append(hours)
            
            updates.append('last_activity = NOW()')
            params.extend([student_id, domain])
            
            query = f"UPDATE student_progress SET {', '.join(updates)} WHERE student_id = %s AND domain = %s"
            cursor.execute(query, params)
        else:
            # Create new record
            cursor.execute('''
                INSERT INTO student_progress 
                (student_id, domain, lessons_completed, quizzes_taken, avg_quiz_score, total_study_hours, last_activity)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            ''', (student_id, domain, lessons or 0, quizzes or 0, score or 0, hours or 0))
        
        conn.commit()
        return True, "Progress updated!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_student_progress(student_id):
    """Get all progress records for a student."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM student_progress WHERE student_id = %s ORDER BY domain', (student_id,))
    progress = cursor.fetchall()
    conn.close()
    return progress

def create_intervention(student_id, intervention_type, risk_level, reason, teacher_id=None, target_days=30):
    """Create a new intervention for a high-risk student."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Set target completion date (default 30 days from now)
        target_date = f"DATE_ADD(NOW(), INTERVAL {target_days} DAY)"
        
        cursor.execute('''
            INSERT INTO student_interventions 
            (student_id, intervention_type, risk_level, reason, assigned_teacher_id, 
             status, target_completion_date)
            VALUES (%s, %s, %s, %s, %s, 'pending', {})
        '''.format(target_date), (student_id, intervention_type, risk_level, reason, teacher_id))
        
        intervention_id = cursor.lastrowid
        conn.commit()
        return True, {"intervention_id": intervention_id, "status": "pending"}
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_student_interventions(student_id):
    """Get all interventions for a student."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT si.*, u.full_name as teacher_name
        FROM student_interventions si
        LEFT JOIN users u ON si.assigned_teacher_id = u.id
        WHERE si.student_id = %s
        ORDER BY si.created_at DESC
    ''', (student_id,))
    interventions = cursor.fetchall()
    conn.close()
    return interventions

def update_intervention_status(intervention_id, new_status, notes=None):
    """Update intervention status (pending → in_progress → completed)."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        completion_date = "NOW()" if new_status == "completed" else "NULL"
        cursor.execute(f'''
            UPDATE student_interventions 
            SET status = %s, notes = %s, updated_at = NOW(),
                completion_date = {completion_date}
            WHERE id = %s
        ''', (new_status, notes, intervention_id))
        
        conn.commit()
        return True, f"Intervention marked as {new_status}!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def add_intervention_follow_up(intervention_id, teacher_id, notes, next_action=None):
    """Add a follow-up note by teacher."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO intervention_follow_ups 
            (intervention_id, teacher_id, notes, next_action, follow_up_date)
            VALUES (%s, %s, %s, %s, NOW())
        ''', (intervention_id, teacher_id, notes, next_action))
        
        conn.commit()
        return True, "Follow-up added!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_intervention_follow_ups(intervention_id):
    """Get all follow-ups for an intervention."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT ifu.*, u.full_name as teacher_name
        FROM intervention_follow_ups ifu
        JOIN users u ON ifu.teacher_id = u.id
        WHERE ifu.intervention_id = %s
        ORDER BY ifu.follow_up_date DESC
    ''', (intervention_id,))
    follow_ups = cursor.fetchall()
    conn.close()
    return follow_ups

def get_high_risk_students_needing_intervention():
    """Get all high-risk students who don't have pending/active interventions."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT s.* FROM students s
        LEFT JOIN student_interventions si 
            ON s.student_id = si.student_id 
            AND si.status IN ('pending', 'in_progress')
        WHERE s.risk_level = 'High Risk' AND si.id IS NULL
        ORDER BY s.probability DESC
    ''')
    students = cursor.fetchall()
    conn.close()
    return students

def get_interventions_by_status(status):
    """Get interventions filtered by status."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT si.*, s.student_name, u.full_name as teacher_name
        FROM student_interventions si
        JOIN students s ON si.student_id = s.student_id
        LEFT JOIN users u ON si.assigned_teacher_id = u.id
        WHERE si.status = %s
        ORDER BY si.created_at DESC
    ''', (status,))
    interventions = cursor.fetchall()
    conn.close()
    return interventions
