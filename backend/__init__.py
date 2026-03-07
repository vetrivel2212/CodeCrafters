"""
Backend package for the Student Support System.
Contains authentication and student management modules.
"""
from .auth import (
    get_connection, init_db, hash_password, 
    create_user, authenticate_user, 
    user_exists, email_exists, get_user_by_username
)
from .students import (
    init_students_table, add_student, update_student, delete_student,
    get_all_students, get_students_by_risk, get_student_by_id,
    get_risk_counts, get_total_students
)

__all__ = [
    # Auth functions
    'get_connection', 'init_db', 'hash_password',
    'create_user', 'authenticate_user',
    'user_exists', 'email_exists', 'get_user_by_username',
    # Student functions
    'init_students_table', 'add_student', 'update_student', 'delete_student',
    'get_all_students', 'get_students_by_risk', 'get_student_by_id',
    'get_risk_counts', 'get_total_students'
]
