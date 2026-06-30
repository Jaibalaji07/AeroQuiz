# Main Flask Application for Online Quiz System with JWT and Logging
from flask import Flask, request, jsonify
from flask_cors import CORS
import db_helper
import jwt
import datetime
import logging
from functools import wraps

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes (important for file:// frontends)

JWT_SECRET = "aeroquiz_jwt_secret_key_98765"

# Configure System Event Logging
logging.basicConfig(
    filename='backend/app.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# JWT Authentication Decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                
        if not token:
            logging.warning("API invocation blocked: Missing authorization token")
            return jsonify({"success": False, "message": "Token is missing"}), 401
            
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            current_user = {
                "id": data['user_id'],
                "username": data['username'],
                "role": data['role']
            }
        except jwt.ExpiredSignatureError:
            logging.warning("API invocation blocked: Token has expired")
            return jsonify({"success": False, "message": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            logging.warning("API invocation blocked: Token is invalid")
            return jsonify({"success": False, "message": "Token is invalid"}), 401
            
        return f(current_user, *args, **kwargs)
    return decorated

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"success": False, "message": "Invalid request data"}), 400
        
    username = data['username'].strip()
    password = data['password'].strip()
    
    if not username or not password:
        return jsonify({"success": False, "message": "Username and password cannot be empty"}), 400
        
    res = db_helper.register_user(username, password)
    if res['success']:
        logging.info(f"User registration success: {username}")
        return jsonify(res), 200
    else:
        logging.warning(f"User registration failed for {username}: {res['message']}")
        return jsonify(res), 400

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"success": False, "message": "Invalid request data"}), 400
        
    username = data['username'].strip()
    password = data['password'].strip()
    
    user = db_helper.authenticate_user(username, password)
    if user:
        # Generate JWT Token
        payload = {
            "user_id": user['id'],
            "username": user['username'],
            "role": user['role'],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
        
        logging.info(f"User login success: {username} (Role: {user['role']})")
        return jsonify({
            "success": True,
            "token": token,
            "user": {
                "id": user['id'],
                "username": user['username'],
                "role": user['role']
            }
        }), 200
    else:
        logging.warning(f"User login failed: Invalid credentials for username '{username}'")
        return jsonify({"success": False, "message": "Invalid username or password"}), 401

@app.route('/api/categories', methods=['GET'])
def get_categories():
    categories = db_helper.get_categories()
    return jsonify(categories), 200

@app.route('/api/quiz/<int:category_id>', methods=['GET'])
@token_required
def get_quiz(current_user, category_id):
    logging.info(f"User '{current_user['username']}' requested quiz category ID: {category_id}")
    questions = db_helper.get_quiz_questions(category_id)
    if not questions:
        return jsonify({"message": "No questions found for this category"}), 404
    return jsonify(questions), 200

@app.route('/api/quiz/submit', methods=['POST'])
@token_required
def submit_quiz(current_user):
    data = request.json
    if not data or 'categoryId' not in data or 'answers' not in data:
        return jsonify({"success": False, "message": "Invalid submission data"}), 400
        
    category_id = data['categoryId']
    answers = data['answers']  # dict: {q_id_str: option}
    plagiarism_detected = data.get('plagiarismDetected', False)
    
    res = db_helper.calculate_score_and_save(current_user['id'], category_id, answers, plagiarism_detected)
    if res['success']:
        logging.info(f"Quiz submitted: User '{current_user['username']}' scored {res['score']}/{res['total_marks']} in Category ID: {category_id}. Plagiarism Alert: {plagiarism_detected}")
        return jsonify(res), 200
    else:
        logging.error(f"Quiz submission failed for User '{current_user['username']}': {res['message']}")
        return jsonify(res), 500

@app.route('/api/attempts', methods=['GET'])
@token_required
def get_attempts(current_user):
    attempts = db_helper.get_user_attempts(current_user['id'])
    return jsonify(attempts), 200

@app.route('/api/leaderboard', methods=['GET'])
@token_required
def get_leaderboard(current_user):
    logging.info(f"User '{current_user['username']}' requested the leaderboard")
    leaderboard = db_helper.get_leaderboard()
    return jsonify(leaderboard), 200

# --- ADMIN API ENDPOINTS (Token and Admin Role Required) ---

@app.route('/api/admin/questions', methods=['GET'])
@token_required
def admin_get_questions(current_user):
    if current_user['role'] != 'admin':
        logging.warning(f"Unauthorized Admin Access: User '{current_user['username']}' tried to access questions list")
        return jsonify({"success": False, "message": "Forbidden: Admin privileges required"}), 403
        
    questions = db_helper.get_all_questions()
    return jsonify(questions), 200

@app.route('/api/admin/questions', methods=['POST'])
@token_required
def admin_add_question(current_user):
    if current_user['role'] != 'admin':
        logging.warning(f"Unauthorized Admin Access: User '{current_user['username']}' tried to add question")
        return jsonify({"success": False, "message": "Forbidden: Admin privileges required"}), 403
        
    data = request.json
    required_fields = ['categoryId', 'questionText', 'optionA', 'optionB', 'optionC', 'optionD', 'correctOption']
    if not data or not all(field in data for field in required_fields):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    category_id = data['categoryId']
    question_text = data['questionText'].strip()
    option_a = data['optionA'].strip()
    option_b = data['optionB'].strip()
    option_c = data['optionC'].strip()
    option_d = data['optionD'].strip()
    correct_option = data['correctOption'].strip().upper()
    marks = int(data.get('marks', 1))
    negative_marks = float(data.get('negativeMarks', 0.25))
    explanation = data.get('explanation', '').strip()
    
    if not question_text or not option_a or not option_b or not option_c or not option_d or correct_option not in ['A', 'B', 'C', 'D']:
        return jsonify({"success": False, "message": "Invalid inputs."}), 400
        
    res = db_helper.add_question(category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation)
    if res['success']:
        logging.info(f"Admin '{current_user['username']}' added question ID: {res['id']}")
        return jsonify(res), 201
    else:
        logging.error(f"Admin '{current_user['username']}' failed to add question: {res['message']}")
        return jsonify(res), 500

@app.route('/api/admin/questions/bulk', methods=['POST'])
@token_required
def admin_bulk_add_questions(current_user):
    if current_user['role'] != 'admin':
        logging.warning(f"Unauthorized Admin Access: User '{current_user['username']}' tried to bulk import questions")
        return jsonify({"success": False, "message": "Forbidden: Admin privileges required"}), 403
        
    data = request.json
    if not data or 'categoryId' not in data or 'csvText' not in data:
        return jsonify({"success": False, "message": "Missing required categoryId or csvText"}), 400
        
    category_id = data['categoryId']
    csv_text = data['csvText']
    
    res = db_helper.bulk_add_questions(category_id, csv_text)
    if res['success']:
        logging.info(f"Admin '{current_user['username']}' bulk added questions to category ID: {category_id}")
        return jsonify(res), 200
    else:
        logging.error(f"Admin '{current_user['username']}' failed bulk add: {res['message']}")
        return jsonify(res), 400

@app.route('/api/admin/questions/<int:question_id>', methods=['PUT'])
@token_required
def admin_update_question(current_user, question_id):
    if current_user['role'] != 'admin':
        logging.warning(f"Unauthorized Admin Access: User '{current_user['username']}' tried to update question ID: {question_id}")
        return jsonify({"success": False, "message": "Forbidden: Admin privileges required"}), 403
        
    data = request.json
    required_fields = ['categoryId', 'questionText', 'optionA', 'optionB', 'optionC', 'optionD', 'correctOption']
    if not data or not all(field in data for field in required_fields):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    category_id = data['categoryId']
    question_text = data['questionText'].strip()
    option_a = data['optionA'].strip()
    option_b = data['optionB'].strip()
    option_c = data['optionC'].strip()
    option_d = data['optionD'].strip()
    correct_option = data['correctOption'].strip().upper()
    marks = int(data.get('marks', 1))
    negative_marks = float(data.get('negativeMarks', 0.25))
    explanation = data.get('explanation', '').strip()
    
    if not question_text or not option_a or not option_b or not option_c or not option_d or correct_option not in ['A', 'B', 'C', 'D']:
        return jsonify({"success": False, "message": "Invalid inputs"}), 400
        
    res = db_helper.update_question(question_id, category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation)
    if res['success']:
        logging.info(f"Admin '{current_user['username']}' updated question ID: {question_id}")
        return jsonify(res), 200
    else:
        logging.error(f"Admin '{current_user['username']}' failed to update question ID {question_id}: {res['message']}")
        return jsonify(res), 500

@app.route('/api/admin/questions/<int:question_id>', methods=['DELETE'])
@token_required
def admin_delete_question(current_user, question_id):
    if current_user['role'] != 'admin':
        logging.warning(f"Unauthorized Admin Access: User '{current_user['username']}' tried to delete question ID: {question_id}")
        return jsonify({"success": False, "message": "Forbidden: Admin privileges required"}), 403
        
    res = db_helper.delete_question(question_id)
    if res['success']:
        logging.info(f"Admin '{current_user['username']}' deleted question ID: {question_id}")
        return jsonify(res), 200
    else:
        logging.error(f"Admin '{current_user['username']}' failed to delete question ID {question_id}: {res['message']}")
        return jsonify(res), 500

if __name__ == '__main__':
    # Running server locally on port 5000
    app.run(host='127.0.0.1', port=5000, debug=True)
