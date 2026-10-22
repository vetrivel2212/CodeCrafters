"""
Messaging module for teacher-student communication.
Handles message sending, retrieval, and conversation management.
"""
import mysql.connector
from datetime import datetime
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

def init_messages_table():
    """Initialize the messages table in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Messages Table
    cursor.execute('''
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
            FOREIGN KEY (recipient_id) REFERENCES users(id),
            INDEX idx_conversations (sender_id, recipient_id),
            INDEX idx_unread (recipient_id, is_read)
        )
    ''')
    
    conn.commit()
    conn.close()

def send_message(sender_id, recipient_id, message_text, subject="", sender_role="teacher", student_id=None):
    """Send a message from one user to another."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (sender_id, recipient_id, sender_role, message_text, subject, student_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (sender_id, recipient_id, sender_role, message_text, subject, student_id))
        
        message_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {"success": True, "message_id": message_id}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_conversation(user_id, other_user_id):
    """Get all messages in a conversation between two users."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT m.*, u.full_name as sender_name
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE (
                (m.sender_id = %s AND m.recipient_id = %s) OR
                (m.sender_id = %s AND m.recipient_id = %s)
            )
            ORDER BY m.created_at ASC
        ''', (user_id, other_user_id, other_user_id, user_id))
        
        messages = cursor.fetchall()
        conn.close()
        
        return {"success": True, "messages": messages}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_unread_messages(user_id):
    """Get count of unread messages for a user."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as unread_count
            FROM messages
            WHERE recipient_id = %s AND is_read = 0
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return {"success": True, "unread_count": result[0] if result else 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

def mark_as_read(message_id):
    """Mark a message as read."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE messages
            SET is_read = 1
            WHERE id = %s
        ''', (message_id,))
        
        conn.commit()
        conn.close()
        
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_inbox(user_id, limit=20):
    """Get all conversations for a user's inbox."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get unique conversations with the latest message
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN sender_id = %s THEN recipient_id 
                    ELSE sender_id 
                END as other_user_id,
                (SELECT full_name FROM users WHERE id = CASE 
                    WHEN sender_id = %s THEN recipient_id 
                    ELSE sender_id 
                END) as other_user_name,
                (SELECT message_text FROM messages m2 
                 WHERE (
                    (m2.sender_id = %s AND m2.recipient_id = CASE 
                        WHEN sender_id = %s THEN recipient_id 
                        ELSE sender_id 
                    END) OR
                    (m2.sender_id = CASE 
                        WHEN sender_id = %s THEN recipient_id 
                        ELSE sender_id 
                    END AND m2.recipient_id = %s)
                 )
                 ORDER BY m2.created_at DESC LIMIT 1) as last_message,
                (SELECT MAX(created_at) FROM messages m2 
                 WHERE (
                    (m2.sender_id = %s AND m2.recipient_id = CASE 
                        WHEN sender_id = %s THEN recipient_id 
                        ELSE sender_id 
                    END) OR
                    (m2.sender_id = CASE 
                        WHEN sender_id = %s THEN recipient_id 
                        ELSE sender_id 
                    END AND m2.recipient_id = %s)
                 )) as last_message_time,
                COUNT(CASE WHEN is_read = 0 AND recipient_id = %s THEN 1 END) as unread_count
            FROM messages
            WHERE sender_id = %s OR recipient_id = %s
            GROUP BY other_user_id
            ORDER BY last_message_time DESC
            LIMIT %s
        ''', (user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, user_id, limit))
        
        conversations = cursor.fetchall()
        conn.close()
        
        return {"success": True, "conversations": conversations}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_teacher_students(teacher_id):
    """Get list of students that a teacher has communicated with."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT DISTINCT s.id, s.student_id, s.student_name, s.risk_level
            FROM students s
            WHERE s.id IN (
                SELECT DISTINCT student_id FROM messages 
                WHERE (sender_id = %s OR recipient_id = %s) AND student_id IS NOT NULL
            )
            ORDER BY s.student_name
        ''', (teacher_id, teacher_id))
        
        students = cursor.fetchall()
        conn.close()
        
        return {"success": True, "students": students}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_student_messages(student_user_id):
    """Get all messages for a student from teachers."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT m.*, u.full_name as sender_name, u.role
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE m.recipient_id = %s
            ORDER BY m.created_at DESC
        ''', (student_user_id,))
        
        messages = cursor.fetchall()
        conn.close()
        
        return {"success": True, "messages": messages}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_teacher_messages(teacher_id):
    """Get all messages sent to a teacher from students."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT m.*, u.full_name as sender_name
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE m.recipient_id = %s
            ORDER BY m.created_at DESC
        ''', (teacher_id,))
        
        messages = cursor.fetchall()
        conn.close()
        
        return {"success": True, "messages": messages}
    except Exception as e:
        return {"success": False, "error": str(e)}
