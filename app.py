from flask import Flask, render_template, request, redirect, session
import os, requests
from urllib.parse import quote
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import google.generativeai as genai
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg2
import psycopg2.extras

load_dotenv()

app = Flask(__name__)

app.secret_key = os.environ.get('SECRET_KEY', 'dev-fallback-key')

DATABASE_URL = os.environ.get("DATABASE_URL")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            proficiency_level TEXT DEFAULT 'Beginner',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS test_results (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL,
            proficiency_level TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

init_db()

# ===== GEMINI & PARSING =====

def generate_mcqs(topic, difficulty, num_questions):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""Generate {num_questions} MCQs about '{topic}' at {difficulty} level.

Format:
1. [Category] Question?
A) Option
B) Option
C) Option  
D) Option
ANSWER: B

2. [Category] Question?
... continue"""
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return None

def parse_mcqs(mcq_text):
    questions = []
    current_q = None
    
    for line in mcq_text.split('\n'):
        line = line.strip()
        if not line:
            continue
        
        if line and line[0].isdigit() and '.' in line:
            if current_q:
                questions.append(current_q)
            
            q_text = line.split('.', 1)[1].strip()
            category = "General"
            
            if '[' in q_text and ']' in q_text:
                start = q_text.find('[')
                end = q_text.find(']')
                category = q_text[start+1:end]
                q_text = q_text[end+1:].strip()
            
            current_q = {
                'question': q_text,
                'category': category,
                'options': {},
                'answer': None
            }
        
        elif line and line[0] in 'ABCD' and ')' in line:
            key = line[0]
            text = line.split(')', 1)[1].strip()
            if current_q:
                current_q['options'][key] = text
        
        elif 'ANSWER:' in line:
            if current_q:
                rest = line.split('ANSWER:')[1]
                for char in rest:
                    if char in 'ABCD':
                        current_q['answer'] = char
                        break
    
    if current_q:
        questions.append(current_q)
    
    return questions

def analyze_weakness(questions, user_answers):
    categories = {}
    
    for i, q in enumerate(questions):
        cat = q.get('category', 'General')
        user_ans = user_answers.get(i)
        correct_ans = q.get('answer')
        
        if cat not in categories:
            categories[cat] = {'total': 0, 'correct': 0}
        
        categories[cat]['total'] += 1
        if user_ans == correct_ans:
            categories[cat]['correct'] += 1
    
    weak = []
    strong = []
    
    for cat, data in categories.items():
        pct = (data['correct'] / data['total'] * 100) if data['total'] > 0 else 0
        
        if pct < 60:
            weak.append({'category': cat, 'percentage': round(pct, 1), 'correct': data['correct'], 'total': data['total']})
        else:
            strong.append({'category': cat, 'percentage': round(pct, 1), 'correct': data['correct'], 'total': data['total']})
    
    weak.sort(key=lambda x: x['percentage'])
    strong.sort(key=lambda x: x['percentage'], reverse=True)
    
    return {'weak_areas': weak, 'strong_areas': strong}

# ===== ROUTES =====

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")
        
        if not all([username, email, password, confirm]):
            return render_template("register.html", error="All fields required!")
        if password != confirm:
            return render_template("register.html", error="Passwords don't match!")
        if len(password) < 6:
            return render_template("register.html", error="Password min 6 chars!")
        
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                        (username, email, generate_password_hash(password)))
            conn.commit()
            cur.close()
            conn.close()
            return redirect("/login")
        except:
            conn.rollback()
            conn.close()
            return render_template("register.html", error="Username/email exists!")
    
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid credentials!")
    
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT proficiency_level FROM users WHERE id = %s", (session["user_id"],))
    user = cur.fetchone()
    cur.execute("SELECT * FROM topics WHERE user_id = %s ORDER BY id DESC", (session["user_id"],))
    topics = cur.fetchall()
    cur.close()
    conn.close()
    
    proficiency = user['proficiency_level'] if user else 'Beginner'
    return render_template("dashboard.html", topics=topics, username=session.get("username"), proficiency_level=proficiency)

@app.route("/explain", methods=["POST"])
def explain():
    if "user_id" not in session:
        return redirect("/login")
    
    topic = request.form.get("topic")
    if not topic:
        return redirect("/dashboard")
    
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""Explain '{topic}' simply:

🔹 Topic: {topic}
📘 Explanation: (2-3 lines)
🧩 Key Points: (3 bullet points)
🌍 Example: (1-2 lines)
📚 Related: (3 topics)"""
    
    try:
        response = model.generate_content(prompt)
        explanation = response.text.strip()
    except:
        explanation = f"Could not fetch info for {topic}"
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("INSERT INTO topics (user_id, name) VALUES (%s, %s)", (session["user_id"], topic))
    conn.commit()
    cur.execute("SELECT * FROM topics WHERE user_id = %s ORDER BY id DESC", (session["user_id"],))
    topics = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template("dashboard.html", topics=topics, explanation=explanation, username=session.get("username"))

@app.route("/delete_topic", methods=["POST"])
def delete_topic():
    if "user_id" not in session:
        return redirect("/login")
    
    topic_id = request.form.get("topic_id")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM topics WHERE id = %s AND user_id = %s", (topic_id, session["user_id"]))
    conn.commit()
    cur.close()
    conn.close()
    
    return redirect("/dashboard")

@app.route("/test_yourself")
def test_yourself():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("test_difficulty.html", username=session.get("username"))

@app.route("/generate_mcq", methods=["POST"])
def generate_mcq():
    if "user_id" not in session:
        return redirect("/login")
    
    topic = request.form.get("topic")
    difficulty = request.form.get("difficulty")
    timer = request.form.get("timer")
    num_q = request.form.get("num_questions")
    
    if not all([topic, difficulty, timer, num_q]):
        return redirect("/test_yourself")
    
    try:
        timer = float(timer)
        num_q = int(num_q)
    except:
        timer, num_q = 10, 5
    
    if num_q < 1 or num_q > 50:
        num_q = 5
    
    mcq_text = generate_mcqs(topic, difficulty, num_q)
    if not mcq_text:
        return render_template("test_difficulty.html", error="Failed to generate", username=session.get("username"))
    
    questions = parse_mcqs(mcq_text)
    if not questions:
        return render_template("test_difficulty.html", error="Failed to parse", username=session.get("username"))
    
    session['current_quiz'] = {
        'topic': topic,
        'difficulty': difficulty,
        'questions': questions,
        'timer_minutes': timer
    }
    
    return render_template("quiz.html", topic=topic, difficulty=difficulty, 
                         questions=questions, timer_minutes=timer, username=session.get("username"))

@app.route("/submit_test", methods=["POST"])
def submit_test():
    if "user_id" not in session or 'current_quiz' not in session:
        return redirect("/login")
    
    quiz = session['current_quiz']
    questions = quiz['questions']
    topic = quiz['topic']
    difficulty = quiz['difficulty']
    
    score = 0
    user_answers = {}
    
    for i in range(len(questions)):
        user_ans = request.form.get(f"q{i}")
        correct_ans = questions[i]['answer']
        user_answers[i] = user_ans
        
        if user_ans and correct_ans and user_ans.strip() == correct_ans.strip():
            score += 1
    
    total = len(questions)
    percentage = (score / total * 100) if total > 0 else 0
    
    if difficulty == "Easy":
        proficiency = "Beginner ✅" if percentage >= 80 else "Learning"
    elif difficulty == "Medium":
        proficiency = "Intermediate ✅" if percentage >= 80 else "Beginner"
    else:
        if percentage >= 80:
            proficiency = "Advanced ✅"
        elif percentage >= 60:
            proficiency = "Intermediate"
        else:
            proficiency = "Beginner"
    
    weakness = analyze_weakness(questions, user_answers)
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(
        "INSERT INTO test_results (user_id, topic, difficulty, score, total_questions, percentage, proficiency_level) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (session["user_id"], topic, difficulty, score, total, percentage, proficiency)
    )
    
    cur.execute("SELECT AVG(percentage) as avg FROM test_results WHERE user_id = %s", (session["user_id"],))
    avg = cur.fetchone()
    if avg and avg['avg']:
        if avg['avg'] >= 80:
            overall = "Advanced"
        elif avg['avg'] >= 70:
            overall = "Intermediate"
        else:
            overall = "Beginner"
        cur.execute("UPDATE users SET proficiency_level = %s WHERE id = %s", (overall, session["user_id"]))
    
    conn.commit()
    cur.close()
    conn.close()
    
    session.pop('current_quiz', None)
    
    return render_template("test_results.html",
                     topic=topic, difficulty=difficulty, score=score, total=total,
                     percentage=round(percentage, 2), proficiency=proficiency,
                     questions=questions, weakness_analysis=weakness, username=session.get("username"),
                     user_answers_dict=user_answers,
                     timer_minutes=0)

@app.route("/analytics")
def analytics():
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    cur.execute(
        "SELECT * FROM test_results WHERE user_id = %s ORDER BY created_at ASC",
        (session["user_id"],)
    )
    tests = cur.fetchall()
    cur.close()
    conn.close()
    
    if not tests:
        return render_template("analytics.html", 
                             username=session.get("username"),
                             no_data=True)
    
    tests_list = [dict(test) for test in tests]
    
    total_tests = len(tests_list)
    avg_score = sum([t['percentage'] for t in tests_list]) / total_tests if total_tests > 0 else 0
    
    topic_stats = {}
    for test in tests_list:
        topic = test['topic']
        if topic not in topic_stats:
            topic_stats[topic] = {'total': 0, 'avg_percentage': 0, 'count': 0}
        topic_stats[topic]['total'] += test['percentage']
        topic_stats[topic]['count'] += 1
    
    for topic in topic_stats:
        topic_stats[topic]['avg_percentage'] = round(
            topic_stats[topic]['total'] / topic_stats[topic]['count'], 1
        )
    
    best_topic = max(topic_stats.items(), key=lambda x: x[1]['avg_percentage'])[0] if topic_stats else "N/A"
    worst_topic = min(topic_stats.items(), key=lambda x: x[1]['avg_percentage'])[0] if topic_stats else "N/A"
    
    difficulty_stats = {}
    for test in tests_list:
        diff = test['difficulty']
        if diff not in difficulty_stats:
            difficulty_stats[diff] = {'total': 0, 'avg_percentage': 0, 'count': 0}
        difficulty_stats[diff]['total'] += test['percentage']
        difficulty_stats[diff]['count'] += 1
    
    for diff in difficulty_stats:
        difficulty_stats[diff]['avg_percentage'] = round(
            difficulty_stats[diff]['total'] / difficulty_stats[diff]['count'], 1
        )
    
    return render_template("analytics.html",
                         username=session.get("username"),
                         total_tests=total_tests,
                         avg_score=round(avg_score, 1),
                         best_topic=best_topic,
                         worst_topic=worst_topic,
                         tests=tests_list,
                         topic_stats=topic_stats,
                         difficulty_stats=difficulty_stats,
                         no_data=False)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=False)