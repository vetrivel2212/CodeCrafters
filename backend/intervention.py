"""
Academic Intervention System Module
Provides AI-powered lessons and assessments for students at risk of academic dropout.
Uses OLLAMA for local LLM-based content generation.
"""
import mysql.connector
import requests
import json
import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DatabaseConfig, InterventionConfig

def get_connection():
    """Create a connection to the MySQL database."""
    config = DatabaseConfig.get_mysql_config()
    conn = mysql.connector.connect(**config)
    return conn

def init_intervention_tables():
    """Initialize intervention-related tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Intervention Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS intervention_sessions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT NOT NULL,
        domain VARCHAR(100),
        difficulty_level VARCHAR(20),
        start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status VARCHAR(20) DEFAULT 'in_progress',
        FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """)
    
    # Lessons Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lessons (
        id INT AUTO_INCREMENT PRIMARY KEY,
        session_id INT NOT NULL,
        topic VARCHAR(255),
        content LONGTEXT,
        difficulty_level VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES intervention_sessions(id)
    )
    """)
    
    # Assessments Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS assessments (
        id INT AUTO_INCREMENT PRIMARY KEY,
        session_id INT NOT NULL,
        topic VARCHAR(255),
        questions LONGTEXT,
        student_answers LONGTEXT,
        score INT,
        total_questions INT,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES intervention_sessions(id)
    )
    """)
    
    # Intervention Progress Tracking
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS intervention_progress (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT NOT NULL,
        domain VARCHAR(100),
        lessons_completed INT DEFAULT 0,
        assessments_completed INT DEFAULT 0,
        average_score FLOAT DEFAULT 0,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """)
    
    conn.commit()
    conn.close()

# ==================== OLLAMA Endpoints ====================

def test_ollama_connection():
    """Test connection to OLLAMA server and check if model is available."""
    try:
        # First, do a quick health check
        response = requests.get(
            f"{InterventionConfig.OLLAMA_URL}/api/tags",
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', [])
            # Check if llama2 or any model is available
            available_models = [m.get('name', '') for m in models]
            return len(available_models) > 0
        return False
    except Exception as e:
        return False

def generate_lesson(topic, difficulty_level="medium"):
    """Generate a lesson using OLLAMA AI or fallback content."""
    try:
        if difficulty_level == "basic":
            difficulty_text = "basic beginner level with simple explanations"
        elif difficulty_level == "medium":
            difficulty_text = "intermediate level with examples and practical applications"
        else:
            difficulty_text = "advanced level with complex concepts and real-world use cases"

        prompt = f"""Create an educational lesson on {topic} at {difficulty_text}.

Structure your response as:
1. Introduction (2-3 sentences)
2. Key Concepts (3-5 bullet points)
3. Example or Use Case (practical example)
4. Key Takeaways (learning objectives)

Make it clear, concise, and suitable for a student learning this topic."""

        response = requests.post(
            f"{InterventionConfig.OLLAMA_URL}/api/generate",
            json={
                "model": InterventionConfig.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            return {"success": True, "content": result.get("response", "")}
        elif response.status_code == 500:
            # OLLAMA crashed - use fallback with diagnostic info
            fallback_content = generate_fallback_lesson(topic, difficulty_level)
            return {
                "success": True, 
                "content": fallback_content, 
                "source": "offline",
                "warning": "OLLAMA service error - using cached lessons"
            }
        else:
            # Other error - use fallback
            fallback_content = generate_fallback_lesson(topic, difficulty_level)
            return {"success": True, "content": fallback_content, "source": "offline"}
            
    except (requests.Timeout, requests.ConnectionError):
        # OLLAMA not running - use fallback
        fallback_content = generate_fallback_lesson(topic, difficulty_level)
        return {
            "success": True, 
            "content": fallback_content, 
            "source": "offline",
            "warning": "OLLAMA is not running - please ensure OLLAMA server is started"
        }
    except Exception as e:
        fallback_content = generate_fallback_lesson(topic, difficulty_level)
        return {"success": True, "content": fallback_content, "source": "offline"}

def generate_fallback_lesson(topic, difficulty_level):
    """Generate a fallback lesson when OLLAMA is not available."""
    fallback_lessons = {
        "Data Structures": {
            "basic": """📚 INTRODUCTION TO DATA STRUCTURES

Data structures are ways to organize and store data efficiently in a computer program.

🔑 KEY CONCEPTS:
• Arrays - Ordered collection of elements with fixed size
• Linked Lists - Elements connected with pointers/references
• Stacks - LIFO (Last-In-First-Out) data structure
• Queues - FIFO (First-In-First-Out) data structure
• Trees - Hierarchical structure with parent-child relationships

💡 PRACTICAL EXAMPLE:
Think of a library system:
- Arrays: Books on a shelf in order
- Stacks: Stack of trays in a cafeteria
- Queues: Line at a ticket counter
- Trees: Folder structure on your computer

✅ KEY TAKEAWAYS:
• Choose the right data structure for your problem
• Different structures optimize for different operations
• Understanding trade-offs between speed and memory is important""",
            "medium": """📚 DATA STRUCTURES - INTERMEDIATE LEVEL

Data structures are specialized formats for organizing and accessing data.

🔑 KEY CONCEPTS:
• Time & Space Complexity - Big O notation for efficiency
• Arrays vs Dynamic Arrays - Fixed vs flexible sizing
• Linked Lists - O(1) insertion/deletion with O(n) access
• Hash Tables - O(1) average case lookup with collision handling
• Binary Trees - O(log n) search with proper balancing

💡 PRACTICAL EXAMPLES:
• Hash Table: Dictionary lookup, database indexing
• Binary Tree: File systems, expression evaluation
• Linked List: Undo/Redo functionality in editors
• Queue: Print queue, breadth-first search algorithms

✅ KEY TAKEAWAYS:
• Each structure has strengths and weaknesses
• Selection depends on your access patterns
• Balancing complexity algorithms is crucial""",
            "advanced": """📚 ADVANCED DATA STRUCTURES & OPTIMIZATION

Deep dive into sophisticated data structure implementations and optimization techniques.

🔑 ADVANCED CONCEPTS:
• Self-Balancing Trees (AVL, Red-Black) - O(log n) guaranteed operations
• B-Trees & B+ Trees - Multi-way trees for database indexing
• Trie (Prefix Trees) - O(m) string search where m is string length
• Skip Lists - Probabilistic alternative to balanced trees
• Bloom Filters - Space-efficient probabilistic data structures

💡 ADVANCED APPLICATIONS:
• Lock-free data structures for concurrent programming
• Merkle Trees in blockchain and cryptography
• Fibonacci Heaps for network algorithms
• Disjoint Set Union (Union-Find) for graph problems

✅ KEY TAKEAWAYS:
• Advanced structures solve specific optimization problems
• Implementation complexity vs performance trade-offs
• Understanding cache locality and memory layout"""
        },
        "Algorithms": {
            "basic": """🔄 INTRODUCTION TO ALGORITHMS

An algorithm is a step-by-step procedure to solve a problem.

🔑 KEY CONCEPTS:
• Linear Search - Check each element sequentially
• Bubble Sort - Simple sorting by comparing adjacent elements
• Selection Sort - Find minimum and place in correct position
• Insertion Sort - Build sorted array one element at a time
• Time Complexity - How fast the algorithm runs

💡 PRACTICAL EXAMPLE:
Finding the maximum number in a list:
1. Assume first number is maximum
2. Compare with each remaining number
3. Update maximum if found larger
4. Return the maximum

✅ KEY TAKEAWAYS:
• Simple algorithms are easier to understand but slower
• Efficiency matters as data grows
• Different problems need different approaches""",
            "medium": """🔄 ALGORITHMS - INTERMEDIATE LEVEL

Efficient algorithm design and analysis techniques.

🔑 KEY CONCEPTS:
• Divide & Conquer - Break problem into subproblems
• Merge Sort - O(n log n) efficient sorting algorithm
• Quick Sort - O(n log n) average case partitioning
• Binary Search - O(log n) search in sorted arrays
• Dynamic Programming - Memoization and optimization

💡 PRACTICAL EXAMPLES:
• Merge Sort: Used in external sorting, database operations
• Quick Sort: Default choice in most programming languages
• Binary Search: Finding elements in billions of records
• DP: Fibonacci, Longest Common Subsequence

✅ KEY TAKEAWAYS:
• Divide and conquer reduces complexity
• Understanding pivot selection improves performance
• Memoization prevents redundant calculations""",
            "advanced": """🔄 ADVANCED ALGORITHMS & OPTIMIZATION

Complex problem-solving strategies and optimization techniques.

🔑 ADVANCED CONCEPTS:
• Greedy Algorithms - Optimal substructure solutions
• Graph Algorithms - DFS, BFS, Dijkstra, Floyd-Warshall
• NP-Complete Problems - Complexity theory boundaries
• Approximation Algorithms - Near-optimal solutions
• Randomized Algorithms - Probabilistic approaches

💡 ADVANCED APPLICATIONS:
• Network flow algorithms for resource allocation
• String matching: KMP, Boyer-Moore algorithms
• Computational geometry algorithms
• Cryptographic algorithms

✅ KEY TAKEAWAYS:
• Some problems don't have polynomial solutions
• Approximations often practical for NP-hard problems
• Algorithm selection critical for system performance"""
        },
        "DBMS": {
            "basic": """💾 DATABASE FUNDAMENTALS

Databases organize and manage large amounts of data efficiently.

🔑 KEY CONCEPTS:
• Tables/Relations - Organized data in rows and columns
• Primary Key - Unique identifier for each record
• Foreign Key - Link between tables
• SQL - Language to query databases
• ACID Properties - Atomicity, Consistency, Isolation, Durability

💡 PRACTICAL EXAMPLE:
Student Database:
- Students table: student_id, name, email
- Courses table: course_id, course_name
- Enrollments: Links students to courses

✅ KEY TAKEAWAYS:
• Databases prevent data redundancy
• Keys ensure data integrity
• SQL is essential for data retrieval""",
            "medium": """💾 DATABASE MANAGEMENT SYSTEMS - INTERMEDIATE

Advanced database concepts and optimization.

🔑 KEY CONCEPTS:
• Normalization - Eliminate data redundancy (1NF to 3NF)
• Indexing - Speed up queries with B-tree indexes
• Transactions - ACID compliance and deadlock prevention
• Query Optimization - Execution plans and cost analysis
• Joins - Inner, Left, Right, Full joins

💡 PRACTICAL APPLICATIONS:
• Denormalization for read-heavy workloads
• Composite indexes for multi-column queries
• Transaction isolation levels (Read Committed, Serializable)
• Query execution plan analysis

✅ KEY TAKEAWAYS:
• Balance between normalization and performance
• Indexes speed up reads but slow down writes
• Understanding query plans improves performance""",
            "advanced": """💾 ADVANCED DATABASE SYSTEMS

Distributed databases and modern data technologies.

🔑 ADVANCED CONCEPTS:
• Distributed Databases - Sharding and replication
• NoSQL Databases - Document, Key-value, Graph stores
• Full-text Search - Inverted indexes and relevance ranking
• Database Replication - Master-slave, multi-master
• CAP Theorem - Consistency, Availability, Partition tolerance

💡 ADVANCED APPLICATIONS:
• Horizontal scaling with database sharding
• MongoDB for flexible schema requirements
• Elasticsearch for full-text search
• Redis for caching and session management

✅ KEY TAKEAWAYS:
• Choose database type based on access patterns
• Replication improves availability but adds complexity
• CAP theorem guides consistency tradeoffs"""
        }
    }
    
    # Get fallback content or generic message
    if topic in fallback_lessons:
        if difficulty_level in fallback_lessons[topic]:
            return fallback_lessons[topic][difficulty_level]
    
    # Generic fallback if topic not found
    return f"""📚 LESSON: {topic.upper()} ({difficulty_level.upper()})

(This is an offline lesson because the AI service is currently unavailable)

🔑 KEY CONCEPTS:
• Understanding {topic} is important for your learning journey
• Focus on practical applications
• Connect theory to real-world problems

💡 PRACTICAL TIPS:
• Review fundamental concepts first
• Practice with real examples
• Apply knowledge to solve problems

✅ NEXT STEPS:
1. Study the basic concepts thoroughly
2. Work through practice problems
3. Build real projects to apply knowledge
4. Join study groups for discussion

Note: When the AI service is available, you'll get more detailed, conversational lessons.
For now, use these materials as a study guide."""


def generate_quiz_questions(topic, num_questions=10):
    """Generate multiple choice quiz questions using OLLAMA or fallback."""
    try:
        prompt = f"""Generate {num_questions} multiple choice questions about {topic}.

For each question format EXACTLY as:
Q1: [Question text?]
A. Option 1
B. Option 2
C. Option 3
D. Option 4
ANSWER: [A/B/C/D]"""

        response = requests.post(
            f"{InterventionConfig.OLLAMA_URL}/api/generate",
            json={
                "model": InterventionConfig.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return {"success": True, "questions": result.get("response", "")}
        elif response.status_code == 500:
            # OLLAMA crashed - use fallback with diagnostic info
            fallback = generate_fallback_quiz(topic, num_questions)
            return {
                "success": True, 
                "questions": fallback, 
                "source": "offline",
                "warning": "OLLAMA service error - using cached quizzes"
            }
        else:
            # Use fallback questions
            fallback = generate_fallback_quiz(topic, num_questions)
            return {"success": True, "questions": fallback, "source": "offline"}
            
    except (requests.Timeout, requests.ConnectionError, requests.exceptions.RequestException):
        # Use fallback questions
        fallback = generate_fallback_quiz(topic, num_questions)
        return {
            "success": True, 
            "questions": fallback, 
            "source": "offline",
            "warning": "OLLAMA is not running - please ensure OLLAMA server is started"
        }
    except Exception as e:
        fallback = generate_fallback_quiz(topic, num_questions)
        return {"success": True, "questions": fallback, "source": "offline"}

def generate_fallback_quiz(topic, num_questions):
    """Generate fallback quiz questions when OLLAMA is unavailable."""
    fallback_questions = {
        "Data Structures": f"""Q1: What is the time complexity of accessing an element in an array?
A. O(n)
B. O(1)
C. O(log n)
D. O(n²)
ANSWER: B

Q2: Which data structure follows LIFO principle?
A. Queue
B. Stack
C. Linked List
D. Array
ANSWER: B

Q3: What is the main advantage of linked lists?
A. Fast random access
B. Efficient insertion and deletion
C. Lower memory usage
D. Faster sorting
ANSWER: B

Q4: In a binary search tree, what is the time complexity of search operation?
A. O(1)
B. O(n)
C. O(log n)
D. O(n²)
ANSWER: C

Q5: Which data structure is used for implementing LRU cache?
A. Stack
B. Hash Map + Doubly Linked List
C. Queue
D. Tree
ANSWER: B""",
        "Algorithms": f"""Q1: What is the time complexity of merge sort?
A. O(n)
B. O(n²)
C. O(n log n)
D. O(log n)
ANSWER: C

Q2: Which algorithm uses divide and conquer strategy?
A. Linear Search
B. Bubble Sort
C. Merge Sort
D. All of above
ANSWER: C

Q3: What is the time complexity of binary search?
A. O(n)
B. O(log n)
C. O(n²)
D. O(1)
ANSWER: B

Q4: Greedy algorithms provide:
A. Optimal solutions always
B. Approximate or locally optimal solutions
C. No solution
D. Multiple solutions
ANSWER: B

Q5: What is dynamic programming?
A. Programming with dynamic variables
B. Solving problems by breaking into subproblems with memoization
C. Runtime optimization
D. Memory management technique
ANSWER: B""",
        "DBMS": f"""Q1: What does ACID stand for?
A. Attribute, Consistency, Index, Data
B. Atomicity, Consistency, Isolation, Durability
C. Algorithm, Cache, Index, Database
D. Architecture, Core, Input, Design
ANSWER: B

Q2: Which normal form removes partial dependencies?
A. 1NF
B. 2NF
C. 3NF
D. BCNF
ANSWER: B

Q3: What is the purpose of indexing in databases?
A. Store data
B. Speed up data retrieval
C. Encrypt data
D. Compress data
ANSWER: B

Q4: Which type of join returns all records from both tables?
A. Inner Join
B. Left Join
C. Full Outer Join
D. Cross Join
ANSWER: C

Q5: What is a foreign key used for?
A. Encrypt data
B. Create relationship between tables
C. Speed up queries
D. Compress tables
ANSWER: B"""
    }
    
    # Return fallback questions or generic template
    if topic in fallback_questions:
        return fallback_questions[topic]
    
    # Generic fallback quiz
    return f"""Q1: What is the basic concept of {topic}?
A. Concept 1
B. Concept 2
C. Concept 3
D. Concept 4
ANSWER: A

Q2: Why is {topic} important?
A. Reason 1
B. Reason 2
C. Reason 3
D. All of above
ANSWER: D

(Quiz generation requires AI service.)
"""

# ==================== Intervention Session Management ====================

def create_intervention_session(student_id, domain, difficulty_level="medium"):
    """Create a new intervention session for a student."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO intervention_sessions (student_id, domain, difficulty_level, status)
        VALUES (%s, %s, %s, 'in_progress')
        """, (student_id, domain, difficulty_level))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {"success": True, "session_id": session_id}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_intervention_sessions(student_id):
    """Get all intervention sessions for a student with their lessons."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
        SELECT 
            s.*,
            l.topic,
            l.content as lesson_content,
            l.difficulty_level
        FROM intervention_sessions s
        LEFT JOIN lessons l ON s.id = l.session_id
        WHERE s.student_id = %s 
        ORDER BY s.start_date DESC
        """, (student_id,))
        
        sessions = cursor.fetchall()
        conn.close()
        
        return {"success": True, "sessions": sessions}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_latest_lesson_for_domain(student_id, domain):
    """Get the latest lesson for a specific domain."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
        SELECT 
            s.id,
            l.topic,
            l.content,
            l.difficulty_level,
            s.start_date
        FROM intervention_sessions s
        LEFT JOIN lessons l ON s.id = l.session_id
        WHERE s.student_id = %s AND (s.domain = %s OR l.topic = %s)
        ORDER BY s.start_date DESC
        LIMIT 1
        """, (student_id, domain, domain))
        
        lesson = cursor.fetchone()
        conn.close()
        
        if lesson:
            return {"success": True, "lesson": lesson}
        else:
            return {"success": False, "lesson": None, "error": f"No lesson found for {domain}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def save_lesson(session_id, topic, content, difficulty_level):
    """Save generated lesson to database."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO lessons (session_id, topic, content, difficulty_level)
        VALUES (%s, %s, %s, %s)
        """, (session_id, topic, content, difficulty_level))
        
        lesson_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {"success": True, "lesson_id": lesson_id}
    except Exception as e:
        return {"success": False, "error": str(e)}

def submit_quiz_response(session_id, topic, questions_data, answers_data, score, total):
    """Save quiz response and calculate score."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO assessments (session_id, topic, questions, student_answers, score, total_questions)
        VALUES (%s, %s, %s, %s, %s, %s)
        """, (session_id, topic, json.dumps(questions_data), json.dumps(answers_data), score, total))
        
        assessment_id = cursor.lastrowid
        
        # Update intervention progress
        cursor.execute("""
        SELECT student_id FROM intervention_sessions WHERE id = %s
        """, (session_id,))
        
        student_id = cursor.fetchone()[0]
        
        # Get student domain
        cursor.execute("""
        SELECT domain FROM intervention_sessions WHERE id = %s
        """, (session_id,))
        
        domain = cursor.fetchone()[0]
        
        # Update or insert progress
        cursor.execute("""
        SELECT * FROM intervention_progress WHERE student_id = %s AND domain = %s
        """, (student_id, domain))
        
        if cursor.fetchone():
            cursor.execute("""
            UPDATE intervention_progress 
            SET assessments_completed = assessments_completed + 1,
                average_score = (average_score + %s) / 2
            WHERE student_id = %s AND domain = %s
            """, (score, student_id, domain))
        else:
            cursor.execute("""
            INSERT INTO intervention_progress (student_id, domain, assessments_completed, average_score)
            VALUES (%s, %s, 1, %s)
            """, (student_id, domain, score))
        
        conn.commit()
        conn.close()
        
        return {"success": True, "assessment_id": assessment_id, "score_percentage": (score/total)*100}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_student_progress(student_id):
    """Get intervention progress for a student."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
        SELECT * FROM intervention_progress 
        WHERE student_id = %s
        ORDER BY domain
        """, (student_id,))
        
        progress = cursor.fetchall()
        conn.close()
        
        return {"success": True, "progress": progress}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_available_domains():
    """Get list of available academic domains for intervention."""
    return [
        "Data Structures",
        "Algorithms",
        "Database Management Systems",
        "Operating Systems",
        "Web Development",
        "Object-Oriented Programming",
        "System Design",
        "Mathematics for CS"
    ]

# ==================== Lesson Discussion Chatbot ====================

def discuss_lesson_with_ai(lesson_topic, lesson_content, student_question):
    """Allow student to discuss lesson content with AI chatbot."""
    try:
        prompt = f"""You are an AI tutor helping a student understand a lesson.

LESSON TOPIC: {lesson_topic}

LESSON CONTENT:
{lesson_content}

STUDENT QUESTION: {student_question}

Please provide a helpful, clear answer that relates to the lesson content. 
If the question is not about the lesson, gently redirect the student."""

        response = requests.post(
            f"{InterventionConfig.OLLAMA_URL}/api/generate",
            json={
                "model": InterventionConfig.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            return {"success": True, "response": result.get("response", ""), "source": "ai"}
        else:
            # Fallback response
            fallback = get_fallback_discussion_response(lesson_topic, student_question)
            return {"success": True, "response": fallback, "source": "offline"}
            
    except (requests.Timeout, requests.ConnectionError):
        fallback = get_fallback_discussion_response(lesson_topic, student_question)
        return {"success": True, "response": fallback, "source": "offline"}
    except Exception as e:
        fallback = get_fallback_discussion_response(lesson_topic, student_question)
        return {"success": True, "response": fallback, "source": "offline"}

def get_fallback_discussion_response(topic, question):
    """Provide fallback discussion response when AI is unavailable."""
    fallback_responses = {
        "understanding": """Based on the lesson, here are some key points that might help:

1. **Review the main concepts** - Go back to the Key Concepts section
2. **Work through examples** - The practical examples in the lesson show real-world application
3. **Practice problems** - Try solving related problems to solidify your understanding
4. **Take the quiz** - The quiz will help identify which concepts need more review

💡 **Tip:** If something is still unclear, try breaking it down into smaller parts and understanding each part individually.""",
        "example": """Great question about the examples! Here's how to understand them:

1. **Identify the concept** - What lesson concept is this example showing?
2. **Trace through the steps** - Follow how the data moves through the example
3. **Understand the output** - See what result the example produces and why
4. **Connect to real-world** - Think about where you'd use this in practice

💡 **Tip:** Try modifying the example values and predicting what would change in the output.""",
        "application": """Excellent question about applying this concept! Consider:

1. **When to use this** - What problems does this concept solve?
2. **When NOT to use this** - What are the limitations?
3. **Trade-offs** - What do you gain/lose by choosing this approach?
4. **Alternatives** - Are there other ways to solve similar problems?

💡 **Tip:** Try to think of 2-3 real-world scenarios where this concept applies.""",
        "general": """That's a thoughtful question! Based on the lesson:

1. **Key concept connection** - How does this relate to the main concepts covered?
2. **Practical relevance** - Where would you encounter this in real projects?
3. **Further learning** - For deeper understanding, review the Key Takeaways section
4. **Practice** - Try the quiz to test your understanding

💡 **Tip:** Ask me specific follow-up questions about concepts that interest you!"""
    }
    
    # Determine response type based on question
    question_lower = question.lower()
    
    if any(word in question_lower for word in ['understand', 'mean', 'what is', 'explain']):
        return fallback_responses['understanding']
    elif any(word in question_lower for word in ['example', 'how', 'show']):
        return fallback_responses['example']
    elif any(word in question_lower for word in ['use', 'when', 'apply', 'practice']):
        return fallback_responses['application']
    else:
        return fallback_responses['general']
