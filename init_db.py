# Database initialization script for Online Quiz System
import mysql.connector
import hashlib
import os

DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "root"
DB_NAME = "online_quiz"

def hash_password(password):
    salt = "quiz_system_salt_12345"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

def split_sql_statements(sql_text):
    statements = []
    current_statement = []
    in_single_quote = False
    in_double_quote = False
    escaped = False
    
    # We also want to skip lines starting with comments (--)
    lines = sql_text.split('\n')
    cleaned_lines = []
    for line in lines:
        if line.strip().startswith('--'):
            continue
        cleaned_lines.append(line)
    cleaned_sql = '\n'.join(cleaned_lines)
    
    for char in cleaned_sql:
        if escaped:
            current_statement.append(char)
            escaped = False
            continue
        
        if char == '\\':
            current_statement.append(char)
            escaped = True
            continue
            
        if char == "'" and not in_double_quote:
            in_single_quote = not in_single_quote
        elif char == '"' and not in_single_quote:
            in_double_quote = not in_double_quote
            
        if char == ';' and not in_single_quote and not in_double_quote:
            statements.append(''.join(current_statement).strip())
            current_statement = []
        else:
            current_statement.append(char)
            
    if current_statement:
        remainder = ''.join(current_statement).strip()
        if remainder:
            statements.append(remainder)
            
    return statements

def init_db():
    print("Connecting to MySQL server...")
    try:
        # Connect to MySQL server (without specifying DB name)
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS
        )
        cursor = conn.cursor()
        
        # Create database
        print(f"Creating database {DB_NAME} if not exists...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        conn.commit()
        cursor.close()
        conn.close()
        
        # Connect to the created database
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Read and execute schema.sql
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        print(f"Reading schema from {schema_path}...")
        with open(schema_path, "r") as f:
            schema_sql = f.read()
            
        statements = split_sql_statements(schema_sql)
        
        print(f"Executing {len(statements)} schema statements...")
        for i, statement in enumerate(statements, 1):
            trimmed = statement.strip()
            if trimmed:
                try:
                    cursor.execute(trimmed)
                except mysql.connector.Error as e:
                    print(f"Error executing statement #{i}: {trimmed[:100]}...")
                    raise e
        
        # Seed default users
        print("Seeding default users...")
        admin_pass = hash_password("admin123")
        user_pass = hash_password("user123")
        
        # Check if users already exist
        cursor.execute("SELECT id FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                ("admin", admin_pass, "admin")
            )
            print("Default admin created (username: admin, password: admin123)")
            
        cursor.execute("SELECT id FROM users WHERE username = 'user'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                ("user", user_pass, "user")
            )
            print("Default user created (username: user, password: user123)")
            
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialization completed successfully!")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    init_db()
