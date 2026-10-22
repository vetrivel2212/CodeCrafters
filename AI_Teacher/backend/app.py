from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS
import requests
import os

# 🔥 Flask App
app = Flask(__name__)
CORS(app)

# 🔥 DB PATH FIX (VERY IMPORTANT)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "../database/users.db")

# ✅ HOME
@app.route("/")
def home():
    return jsonify({"message": "AI Teacher Backend Running 🚀"})


# ✅ TEST AI (OLLAMA)
@app.route("/test-ai")
def test_ai():
    try:
        url = "http://localhost:11434/api/generate"

        data = {
            "model": "llama3",
            "prompt": "Explain arrays in simple terms",
            "stream": False
        }

        response = requests.post(url, json=data)
        result = response.json()

        return jsonify({"response": result["response"]})

    except Exception as e:
        return jsonify({"error": str(e)})


# ✅ REGISTER
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        return jsonify({"message": "User registered successfully ✅"})
    except Exception as e:
        return jsonify({"message": "User already exists ❌"})
    finally:
        conn.close()


# ✅ LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()

    conn.close()

    if user:
        return jsonify({"message": "Login successful ✅"})
    else:
        return jsonify({"message": "Invalid credentials ❌"})


# ✅ GENERATE QUESTIONS (OLLAMA)
@app.route("/generate-questions", methods=["POST"])
def generate_questions():
    try:
        data = request.json
        topic = data["topic"]

        prompt = f"""
        Generate 10 multiple choice questions about {topic}.
        Each question should have 4 options and 1 correct answer.
        Format clearly like:

        Q1: Question?
        A. Option
        B. Option
        C. Option
        D. Option
        Answer: A
        """

        url = "http://localhost:11434/api/generate"

        response = requests.post(url, json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        })

        result = response.json()

        return jsonify({"questions": result["response"]})

    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/get-lesson", methods=["POST"])
def get_lesson():
    try:
        data = request.json
        topic = data["topic"]
        level = data["level"]

        # 🔥 Smart prompt
        if level == "basic":
            difficulty = "basic beginner level"
        elif level == "medium":
            difficulty = "intermediate level with examples"
        else:
            difficulty = "advanced level with deeper explanation and real-world use"

        prompt = f"""
        Explain {topic} in {difficulty}.

        Requirements:
        - Cover important concepts clearly
        - Include examples
        - Make it useful for students
        - Not too short (at least 10-15 lines)
        - Use simple structured explanation
        """

        url = "http://localhost:11434/api/generate"

        response = requests.post(url, json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        })

        result = response.json()

        return jsonify({"lesson": result["response"]})

    except Exception as e:
        return jsonify({"error": str(e)})

# 🔥 RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)