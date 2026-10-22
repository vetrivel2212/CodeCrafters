"""
Authentication module for user management.
Handles user registration, login, and password security.
"""
import mysql.connector
import hashlib
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DatabaseConfig

def get_connection():
    """Create a connection to the MySQL database."""
    config = DatabaseConfig.get_mysql_config()
    conn = mysql.connector.connect(**config)
    return conn

def init_db():
    """Initialize the database and create the users table if it doesn't exist."""
    config = DatabaseConfig.get_mysql_config()
    
    # First, create the database if it doesn't exist
    temp_config = config.copy()
    temp_config.pop("database")
    conn = mysql.connector.connect(**temp_config)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config['database']}")
    conn.close()
    
    # Now connect to the database and create the table
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            full_name VARCHAR(255),
            role VARCHAR(50) DEFAULT 'teacher',
            student_id VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_student_id (student_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE SET NULL
        )
    ''')
    
    # Add student_id column if it doesn't exist (for existing tables)
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN student_id VARCHAR(50) UNIQUE NULL")
    except mysql.connector.Error as e:
        # Column already exists - this is fine
        if "Duplicate column name" not in str(e):
            pass
    
    # Add foreign key if it doesn't exist
    try:
        cursor.execute('''
            ALTER TABLE users ADD CONSTRAINT fk_student_id 
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE SET NULL
        ''')
    except mysql.connector.Error as e:
        # Constraint already exists - this is fine
        if "Duplicate key name" not in str(e):
            pass
    
    conn.commit()
    conn.close()

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, email, password, full_name="", role="teacher", student_id=None):
    """
    Create a new user in the database.
    For students: student_id links to an existing student record
    Returns: (success: bool, message: str)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        hashed_password = hash_password(password)
        
        # If student, verify student_id exists
        if role == "student" and student_id:
            cursor.execute("SELECT id FROM students WHERE student_id = %s", (student_id,))
            if not cursor.fetchone():
                return False, f"Student ID {student_id} not found in the system!"
        
        cursor.execute('''
            INSERT INTO users (username, email, password, full_name, role, student_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (username, email, hashed_password, full_name, role, student_id if role == "student" else None))
        conn.commit()
        return True, "Account created successfully!"
    except mysql.connector.IntegrityError as e:
        if "username" in str(e) or "users.username" in str(e):
            return False, "Username already exists!"
        elif "email" in str(e) or "users.email" in str(e):
            return False, "Email already registered!"
        elif "student_id" in str(e):
            return False, "This Student ID is already linked to an account!"
        else:
            return False, "An error occurred during registration."
    finally:
        conn.close()

def authenticate_user(username, password, is_student=False):
    """
    Authenticate a user by username and password.
    For students: username should be student_id
    Returns: (success: bool, user_data: dict or None)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    hashed_password = hash_password(password)
    cursor.execute('''
        SELECT id, username, email, full_name, role, student_id FROM users
        WHERE username = %s AND password = %s
    ''', (username, hashed_password))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return True, {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "full_name": user[3],
            "role": user[4],
            "student_id": user[5]
        }
    return False, None

def user_exists(username):
    """Check if a username already exists."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM users WHERE username = %s', (username,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def email_exists(email):
    """Check if an email already exists."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM users WHERE email = %s', (email,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def get_user_by_username(username):
    """Get user details by username."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, username, email, full_name, role, created_at FROM users
        WHERE username = %s
    ''', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "full_name": user[3],
            "role": user[4],
            "created_at": user[5]
        }
    return None
