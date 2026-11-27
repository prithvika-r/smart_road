from app import app, db, init_db
from models import User, Panchayat

def init_fresh_db():
    with app.app_context():
        # Drop all tables
        db.drop_all()
        print("Dropped all existing tables")
        
        # Create all tables
        db.create_all()
        print("Created all tables with fresh schema")
        
        # Verify User table structure
        user_columns = [col.name for col in User.__table__.columns]
        print(f"User table columns: {user_columns}")
        
        # Check if panchayat_id exists
        if 'panchayat_id' in user_columns:
            print("SUCCESS: panchayat_id column exists in User table")
        else:
            print("ERROR: panchayat_id column missing from User table")
        
        # Create sample data
        init_db()
        print("Database initialization complete")

if __name__ == '__main__':
    init_fresh_db()
