import os
from app import app
from models import db, User, Panchayat, Report, ReportUpdate
from werkzeug.security import generate_password_hash

def init_db():
    with app.app_context():
        # Create all database tables
        print("Creating database tables...")
        db.create_all()
        
        # Create admin user if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            print("Creating admin user...")
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create a sample panchayat
            print("Creating sample panchayat...")
            panchayat = Panchayat(
                name='Sample Panchayat',
                code='SAMPLE001',
                min_lat=12.8,
                max_lat=13.2,
                min_lon=77.4,
                max_lon=77.8,
                contact_person='Panchayat Officer',
                contact_phone='+1234567890',
                contact_email='panchayat@example.com'
            )
            db.session.add(panchayat)
            
            # Create a sample report
            print("Creating sample report...")
            report = Report(
                title='Broken Road Near Main Square',
                description='Large pothole causing traffic issues',
                latitude=12.9716,
                longitude=77.5946,
                issue_type='pothole',
                severity='high',
                confidence=0.95,
                status='pending',
                reported_by=admin,
                panchayat=panchayat
            )
            db.session.add(report)
            
            # Create a sample update
            update = ReportUpdate(
                report=report,
                user=admin,
                status='in_review',
                comment='Initial review of the reported issue.'
            )
            db.session.add(update)
            
            # Commit all changes
            db.session.commit()
            print("Database initialized successfully!")
        else:
            print("Database already initialized.")

if __name__ == '__main__':
    # Create uploads directory if it doesn't exist
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER']), exist_ok=True)
    
    # Initialize the database
    init_db()
    
    print("\nYou can now run the application using:")
    print("python app.py")
