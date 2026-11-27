from app import app, db
from models import User

with app.app_context():
    # Check database file
    print(f'Database URI: {app.config["SQLALCHEMY_DATABASE_URI"]}')
    
    # Try to query user table
    try:
        users = User.query.all()
        print(f'Found {len(users)} users')
        for user in users:
            print(f'User: {user.username}, Role: {user.role}, Panchayat: {user.panchayat_id}')
    except Exception as e:
        print(f'Error querying users: {e}')
        
        # Check table structure in actual database file
        import sqlite3
        conn = sqlite3.connect('smartroad.db')
        cursor = conn.cursor()
        cursor.execute('PRAGMA table_info(user);')
        columns = cursor.fetchall()
        print('User table columns in DB:')
        for col in columns:
            print(f'  {col[1]} ({col[2]})')
        conn.close()
