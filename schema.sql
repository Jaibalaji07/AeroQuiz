-- Online Quiz System Database Schema

-- Drop tables if they exist to start fresh
DROP TABLE IF EXISTS user_responses;
DROP TABLE IF EXISTS quiz_attempts;
DROP TABLE IF EXISTS questions;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

-- Create Users Table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user' -- 'user' or 'admin'
);

-- Create Categories Table
CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    timer_limit INT NOT NULL DEFAULT 300,        -- quiz limit in seconds
    negative_marking DECIMAL(4,2) NOT NULL DEFAULT 0.25,
    question_limit INT NOT NULL DEFAULT 5
);

-- Create Questions Table
CREATE TABLE questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    question_text TEXT NOT NULL,
    option_a VARCHAR(255) NOT NULL,
    option_b VARCHAR(255) NOT NULL,
    option_c VARCHAR(255) NOT NULL,
    option_d VARCHAR(255) NOT NULL,
    correct_option CHAR(1) NOT NULL, -- 'A', 'B', 'C', 'D'
    marks INT NOT NULL DEFAULT 1,
    negative_marks DECIMAL(4,2) NOT NULL DEFAULT 0.25,
    explanation TEXT,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

-- Create Quiz Attempts Table
CREATE TABLE quiz_attempts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    score DECIMAL(6,2) NOT NULL, -- Score can be decimal due to negative marking (e.g. 3.75)
    total_marks INT NOT NULL,
    attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    plagiarism_detected BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

-- Create User Responses Table
CREATE TABLE user_responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    attempt_id INT NOT NULL,
    question_id INT NOT NULL,
    selected_option CHAR(1), -- 'A', 'B', 'C', 'D' or NULL for blank
    is_correct BOOLEAN NOT NULL,
    FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

-- Insert Categories with Custom Engine Configs
INSERT INTO categories (name, description, timer_limit, negative_marking, question_limit) VALUES
('Python Programming', 'Test your knowledge on Python basics, data structures, and functions.', 300, 0.25, 5),
('Web Development', 'HTML, CSS, and JavaScript essentials for frontend web development.', 240, 0.25, 5),
('SQL & Databases', 'Structured Query Language queries, joins, subqueries, and database concepts.', 180, 0.50, 5);

-- Insert Questions for Python Programming (Category ID: 1)
INSERT INTO questions (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation) VALUES
(1, 'What is the correct syntax to output "Hello World" in Python?', 'print("Hello World")', 'echo("Hello World")', 'p("Hello World")', 'System.out.println("Hello World")', 'A', 1, 0.25, 'Python uses the print() function to output text to the console.'),
(1, 'Which of the following data structures in Python is mutable?', 'Tuple', 'List', 'String', 'Integer', 'B', 1, 0.25, 'Lists in Python are mutable, meaning their elements can be modified. Tuples, strings, and integers are immutable.'),
(1, 'What is the correct way to start a FOR loop in Python?', 'for x in y:', 'for x to y:', 'for (x = 0; x < 10; x++)', 'foreach x in y', 'A', 1, 0.25, 'A for loop in Python iterates over a sequence and starts with "for element in iterable:".'),
(1, 'How do you insert comments in Python code?', '// This is a comment', '# This is a comment', '/* This is a comment */', '<!-- This is a comment -->', 'B', 1, 0.25, 'Python uses the hash character (#) to start a single-line comment.'),
(1, 'What does the len() function do in Python?', 'Returns the length of an object', 'Converts object to integer', 'Deletes an object', 'Finds memory address of an object', 'A', 1, 0.25, 'The len() function returns the number of items in an object, such as characters in a string or elements in a list.');

-- Insert Questions for Web Development (Category ID: 2)
INSERT INTO questions (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation) VALUES
(2, 'What does HTML stand for?', 'Hyper Text Markup Language', 'Hyperlinks and Text Markup Language', 'Home Tool Markup Language', 'Hyper Tech Markup Language', 'A', 1, 0.25, 'HTML stands for Hyper Text Markup Language, which is the standard markup language for creating web pages.'),
(2, 'Which CSS property controls the text size?', 'font-style', 'text-size', 'font-size', 'text-style', 'C', 1, 0.25, 'The CSS font-size property is used to configure the size of text.'),
(2, 'Which HTML element is used for the largest heading?', '<h6>', '<heading>', '<h1>', '<head>', 'C', 1, 0.25, '<h1> defines the most important and largest heading, while <h6> defines the least important and smallest heading.'),
(2, 'How do you write "Hello World" in an alert box using JavaScript?', 'msgBox("Hello World");', 'alert("Hello World");', 'alertBox("Hello World");', 'msg("Hello World");', 'B', 1, 0.25, 'The alert() function displays an alert box with a specified message and an OK button in JavaScript.'),
(2, 'Which CSS property is used to change the background color?', 'color', 'background-color', 'bgcolor', 'fill-color', 'B', 1, 0.25, 'The background-color property sets the background color of an element in CSS.');

-- Insert Questions for SQL & Databases (Category ID: 3)
INSERT INTO questions (category_id, question_text, option_a, option_b, option_c, option_d, correct_option, marks, negative_marks, explanation) VALUES
(3, 'What does SQL stand for?', 'Structured Query Language', 'Strong Question Language', 'Structured Question List', 'System Query Language', 'A', 1, 0.25, 'SQL stands for Structured Query Language, used to manage and query relational databases.'),
(3, 'Which SQL statement is used to extract data from a database?', 'EXTRACT', 'GET', 'SELECT', 'OPEN', 'C', 1, 0.25, 'The SELECT statement is used to select and extract data from a database.'),
(3, 'Which SQL keyword is used to sort the result-set?', 'SORT BY', 'ORDER BY', 'SORT', 'ALIGN BY', 'B', 1, 0.25, 'The ORDER BY keyword is used to sort the result-set in ascending or descending order.'),
(3, 'How do you select all the columns from a table named "Customers"?', 'SELECT Customers;', 'SELECT [all] FROM Customers;', 'SELECT * FROM Customers;', 'SELECT all Columns FROM Customers;', 'C', 1, 0.25, 'The asterisk (*) acts as a wildcard in SQL to select all columns from a table.'),
(3, 'Which SQL constraint prevents null values in a column?', 'UNIQUE', 'NOT NULL', 'PRIMARY KEY', 'DEFAULT', 'B', 1, 0.25, 'The NOT NULL constraint enforces a column to NOT accept NULL values.');
