# Database helper functions for Online Quiz System
import mysql.connector
import hashlib
import csv
import io
from decimal import Decimal

DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "root"
DB_NAME = "online_quiz"

def get_db_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        autocommit=True
    )

def hash_password(password):
    salt = "quiz_system_salt_12345"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

def register_user(username, password, role='user'):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if username exists
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return {"success": False, "message": "Username already exists"}
        
        # Insert new user
        hashed_pass = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
            (username, hashed_pass, role)
        )
        conn.commit()
        return {"success": True, "message": "Registration successful"}
    except mysql.connector.Error as err:
        return {"success": False, "message": f"Database error: {err}"}
    finally:
        cursor.close()
        conn.close()

def authenticate_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        hashed_pass = hash_password(password)
        cursor.execute(
            "SELECT id, username, role FROM users WHERE username = %s AND password_hash = %s",
            (username, hashed_pass)
        )
        user = cursor.fetchone()
        return user
    except mysql.connector.Error:
        return None
    finally:
        cursor.close()
        conn.close()

def get_categories():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, description, timer_limit, CAST(negative_marking AS DOUBLE) as negative_marking, question_limit FROM categories")
        cats = cursor.fetchall()
        for c in cats:
            c['negative_marking'] = float(c['negative_marking'])
        return cats
    except mysql.connector.Error:
        return []
    finally:
        cursor.close()
        conn.close()

def get_quiz_questions(category_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1. Fetch category's question limit config
        cursor.execute("SELECT question_limit FROM categories WHERE id = %s", (category_id,))
        cat = cursor.fetchone()
        limit = cat['question_limit'] if cat else 5
        
        # 2. Fetch random questions up to the limit (Anti-cheating / Question Randomization Engine)
        cursor.execute(
            """SELECT id, question_text, option_a, option_b, option_c, option_d, marks, CAST(negative_marks AS DOUBLE) as negative_marks 
               FROM questions WHERE category_id = %s
               ORDER BY RAND() LIMIT %s""", (category_id, limit)
        )
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error fetching questions: {err}")
        return []
    finally:
        cursor.close()
        conn.close()

def calculate_score_and_save(user_id, category_id, user_answers, plagiarism_detected=False):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1. Fetch correct answers, marks, negative marks, and explanations
        cursor.execute(
            """SELECT id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, CAST(negative_marks AS DOUBLE) as negative_marks, explanation 
               FROM questions WHERE category_id = %s""", (category_id,)
        )
        questions = cursor.fetchall()
        
        if not questions:
            return {"success": False, "message": "No questions found for this category"}
        
        total_marks = 0
        score = 0.0
        details = []
        responses_to_save = []
        
        # 2. Match user answers and apply scoring logic
        for q in questions:
            q_id = q['id']
            q_id_str = str(q_id)
            selected = user_answers.get(q_id_str)
            
            # Validation: Selected must be A, B, C, D or None/Empty
            if selected:
                selected = selected.strip().upper()
                if selected not in ['A', 'B', 'C', 'D']:
                    selected = None
            else:
                selected = None
                
            correct = q['correct_option'].strip().upper()
            is_correct = (selected == correct)
            q_marks = q['marks']
            q_neg_marks = float(q['negative_marks'])
            
            total_marks += q_marks
            
            if is_correct:
                score += q_marks
            elif selected is not None:
                # Apply Negative Marking for wrong answers
                score -= q_neg_marks
                
            details.append({
                "question_id": q_id,
                "question_text": q['question_text'],
                "option_a": q['option_a'],
                "option_b": q['option_b'],
                "option_c": q['option_c'],
                "option_d": q['option_d'],
                "selected_option": selected,
                "correct_option": correct,
                "is_correct": is_correct,
                "marks": q_marks,
                "negative_marks": q_neg_marks,
                "explanation": q['explanation']
            })
            
            responses_to_save.append((q_id, selected, is_correct))
            
        # Bound final score to 0 (cannot be negative)
        final_score = float(max(0.0, score))
        
        # 3. Save attempt to DB (using Transaction)
        conn.start_transaction()
        
        cursor.execute(
            """INSERT INTO quiz_attempts (user_id, category_id, score, total_marks, plagiarism_detected) 
               VALUES (%s, %s, %s, %s, %s)""",
            (user_id, category_id, final_score, total_marks, plagiarism_detected)
        )
        attempt_id = cursor.lastrowid
        
        # Save each question response
        for q_id, selected, is_correct in responses_to_save:
            cursor.execute(
                """INSERT INTO user_responses (attempt_id, question_id, selected_option, is_correct) 
                   VALUES (%s, %s, %s, %s)""",
                (attempt_id, q_id, selected, is_correct)
            )
            
        conn.commit()
        
        return {
            "success": True,
            "attempt_id": attempt_id,
            "score": final_score,
            "total_marks": total_marks,
            "percentage": round((final_score / total_marks) * 100, 2) if total_marks > 0 else 0,
            "plagiarism_detected": plagiarism_detected,
            "details": details
        }
        
    except mysql.connector.Error as err:
        conn.rollback()
        return {"success": False, "message": f"Database error during submission: {err}"}
    finally:
        cursor.close()
        conn.close()

def get_user_attempts(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """SELECT qa.id, qa.score, qa.total_marks, qa.attempted_at, qa.plagiarism_detected, c.name as category_name
               FROM quiz_attempts qa
               JOIN categories c ON qa.category_id = c.id
               WHERE qa.user_id = %s
               ORDER BY qa.attempted_at DESC""", (user_id,)
        )
        attempts = cursor.fetchall()
        for attempt in attempts:
            # Format datetime and score to string/float for JSON serialization
            attempt['attempted_at'] = attempt['attempted_at'].strftime("%Y-%m-%d %H:%M:%S")
            attempt['score'] = float(attempt['score'])
        return attempts
    except mysql.connector.Error:
        return []
    finally:
        cursor.close()
        conn.close()

def get_leaderboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """SELECT u.username, c.name as category_name, qa.score, qa.total_marks, 
                      ROUND((qa.score / qa.total_marks) * 100, 2) as percentage, 
                      qa.attempted_at, qa.plagiarism_detected
               FROM quiz_attempts qa
               JOIN users u ON qa.user_id = u.id
               JOIN categories c ON qa.category_id = c.id
               ORDER BY percentage DESC, qa.attempted_at DESC
               LIMIT 10"""
        )
        leaderboard = cursor.fetchall()
        for entry in leaderboard:
            entry['score'] = float(entry['score'])
            entry['percentage'] = float(entry['percentage'])
            entry['attempted_at'] = entry['attempted_at'].strftime("%Y-%m-%d %H:%M:%S")
        return leaderboard
    except mysql.connector.Error:
        return []
    finally:
        cursor.close()
        conn.close()

# --- ADMIN FUNCTIONS ---

def get_all_questions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """SELECT q.id, q.category_id, c.name as category_name, q.question_text, 
                      q.option_a, q.option_b, q.option_c, q.option_d, q.correct_option, q.marks,
                      CAST(q.negative_marks AS DOUBLE) as negative_marks, q.explanation
               FROM questions q
               JOIN categories c ON q.category_id = c.id
               ORDER BY c.name, q.id"""
        )
        questions = cursor.fetchall()
        for q in questions:
            q['negative_marks'] = float(q['negative_marks'])
        return questions
    except mysql.connector.Error:
        return []
    finally:
        cursor.close()
        conn.close()

def add_question(category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks=1, negative_marks=0.25, explanation=""):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO questions (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (category_id, question_text, option_a, option_b, option_c, option_d, correct_option.upper(), marks, negative_marks, explanation)
        )
        conn.commit()
        return {"success": True, "message": "Question added successfully", "id": cursor.lastrowid}
    except mysql.connector.Error as err:
        return {"success": False, "message": f"Database error: {err}"}
    finally:
        cursor.close()
        conn.close()

def update_question(question_id, category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks=1, negative_marks=0.25, explanation=""):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """UPDATE questions 
               SET category_id = %s, question_text = %s, option_a = %s, option_b = %s, option_c = %s, option_d = %s, correct_option = %s, marks = %s, negative_marks = %s, explanation = %s
               WHERE id = %s""",
            (category_id, question_text, option_a, option_b, option_c, option_d, correct_option.upper(), marks, negative_marks, explanation, question_id)
        )
        conn.commit()
        return {"success": True, "message": "Question updated successfully"}
    except mysql.connector.Error as err:
        return {"success": False, "message": f"Database error: {err}"}
    finally:
        cursor.close()
        conn.close()

def delete_question(question_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("DELETE FROM questions WHERE id = %s", (question_id,))
        conn.commit()
        return {"success": True, "message": "Question deleted successfully"}
    except mysql.connector.Error as err:
        return {"success": False, "message": f"Database error: {err}"}
    finally:
        cursor.close()
        conn.close()

def bulk_add_questions(category_id, csv_text):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        f = io.StringIO(csv_text.strip())
        reader = csv.reader(f)
        
        conn.start_transaction()
        count = 0
        for row in reader:
            if not row or len(row) < 6:
                continue
            
            # Skip header row if present
            if row[0].lower() in ['question', 'question_text', 'questiontext']:
                continue
                
            question_text = row[0].strip()
            option_a = row[1].strip()
            option_b = row[2].strip()
            option_c = row[3].strip()
            option_d = row[4].strip()
            correct_option = row[5].strip().upper()
            
            marks = int(row[6].strip()) if len(row) > 6 and row[6].strip() else 1
            negative_marks = float(row[7].strip()) if len(row) > 7 and row[7].strip() else 0.25
            explanation = row[8].strip() if len(row) > 8 else ""
            
            cursor.execute(
                """INSERT INTO questions (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation)
            )
            count += 1
            
        conn.commit()
        return {"success": True, "message": f"Successfully imported {count} questions."}
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"CSV parse error: {str(e)}"}
    finally:
        cursor.close()
        conn.close()
