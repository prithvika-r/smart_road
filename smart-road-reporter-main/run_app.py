from app import app, db, init_db
from models import User, Panchayat

# Initialize the database first
with app.app_context():
    print("Initializing database...")
    init_db()
    print("Database initialized!")

# Now run the app
if __name__ == '__main__':
    print("Starting Flask application...")
    app.run(debug=True, host='0.0.0.0', port=5000)
