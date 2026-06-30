<<<<<<< HEAD
# AeroQuiz - Premium Online Quiz & Assessment System

AeroQuiz is a full-stack, web-based assessment application featuring a stunning glassmorphic UI, a Python Flask API backend, and a MySQL database. It supports automatic grading, real-time timers, user history tracking, and a fully functional admin dashboard.

---

## 🌟 Key Features

### 👤 User Module
- **Self Registration & Authentication**: Secure sign-up/sign-in flows.
- **Dynamic Quiz Selection**: Interactive dashboard displaying quiz categories.
- **Real-Time Countdown Timer**: Submits the assessment automatically when the timer reaches zero.
- **Unanswered Warning**: Flags unanswered questions but allows the user to submit anyway or review.
- **Auto-Grading & Instant Feedback**: Displays an animated radial gauge score, breakdown of correct/incorrect questions, and points.
- **Performance Logs**: Tracks attempt history and displays average performance metrics on the dashboard.

### 🔑 Admin Module
- **Question Manager**: Manage assessment content directly from the UI.
- **CRUD Operations**: Add, edit, and delete questions with specific categories, option texts, correct answers, and marks.
- **Filter and Search**: Live search bar to find questions by query string instantly.

---

## 🛠️ Technology Stack

- **Frontend**: HTML5, CSS3 (Glassmorphism & animations), JavaScript (ES6+ Vanilla SPA).
- **Backend**: Python 3 (Flask, Flask-CORS).
- **Database**: MySQL Server 8.0 (`mysql-connector-python` interface).
- **Testing**: Python `unittest` framework (mocks database state for unit tests).

---

## 🚀 Setup & Execution Instructions

### 1. Database Setup
1. Ensure your MySQL server is running on `localhost:3306` with the username `root` and password `root`.
2. Run the database setup script to create the database, tables, and seed sample questions:
   ```bash
   python init_db.py
   ```

### 2. Start the Backend API
Run the Flask server:
```bash
python backend/app.py
```
The backend server will run on `http://127.0.0.1:5000`.

### 3. Launch the Frontend
Simply open `frontend/index.html` in your web browser. No NPM or build steps are required.

### 4. Running Backend Unit Tests
Execute the test suite to verify grading logic:
```bash
python -m unittest backend/tests/test_quiz.py -v
```

---

## 🧪 Default Test Accounts

- **Standard User**:
  - **Username**: `user`
  - **Password**: `user123`
- **Administrator**:
  - **Username**: `admin`
  - **Password**: `admin123`

---

## 📂 Project Structure

```
online_quiz_system/
├── init_db.py            # Automated database setup & seed script
├── schema.sql            # MySQL schema DDL & seed queries
├── README.md             # Project instruction manual (this file)
├── backend/
│   ├── app.py            # Flask main server application
│   ├── db_helper.py      # Database operations & grading logic
│   └── tests/
│       └── test_quiz.py  # Python unittest suite for score calculation & validation
└── frontend/
    ├── index.html        # Main HTML SPA structure
    ├── style.css         # Glassmorphism dark styling & animations
    └── app.js            # Frontend router, timer, and API interface
```
=======
# AeroQuiz
>>>>>>> cbc9af216e5e34ac346fbeda67ed0e7e4ba1e2f5
