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
    """Delete a student by student_id."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM students WHERE student_id = %s', (student_id,))
        conn.commit()
        return True, "Student deleted successfully!"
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
