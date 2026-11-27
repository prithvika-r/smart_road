import os
import sys

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import models first
from models import User, Panchayat
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Create minimal app for testing
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smartroad.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Import models after app creation
with app.app_context():
    # Check if table exists and its structure
    import sqlite3
    conn = sqlite3.connect('smartroad.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user';")
    table_exists = cursor.fetchone()
    
    if table_exists:
        print("User table exists")
        cursor.execute('PRAGMA table_info(user);')
        columns = cursor.fetchall()
        print("Columns in database:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
    else:
        print("User table does not exist")
    
    conn.close()
    
    # Try to create tables
    try:
        db.create_all()
        print("Tables created successfully")
        
        # Check User model structure
        print("User model columns:")
        print([col.name for col in User.__table__.columns])
        
        # Try to query users
        users = User.query.all()
        print(f"Found {len(users)} users")
        
    except Exception as e:
        print(f"Error: {e}")
