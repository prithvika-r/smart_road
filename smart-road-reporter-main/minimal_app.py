#!/usr/bin/env python
# -*- coding: utf-8 -*-

# Clear any cached modules
import sys
modules_to_remove = [mod for mod in sys.modules.keys() if mod.startswith('models') or mod.startswith('app')]
for mod in modules_to_remove:
    del sys.modules[mod]

# Now import fresh
import os
from flask import Flask

# Create app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smartroad.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'test-key'

# Import and initialize SQLAlchemy
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy(app)

# Now define models inline to avoid any import issues
from datetime import datetime
from werkzeug.security import generate_password_hash
from flask_login import UserMixin

class Panchayat(db.Model):
    __tablename__ = 'panchayat'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True)
    min_lat = db.Column(db.Float)
    max_lat = db.Column(db.Float)
    min_lon = db.Column(db.Float)
    max_lon = db.Column(db.Float)
    contact_person = db.Column(db.String(100))
    contact_phone = db.Column(db.String(20))
    contact_email = db.Column(db.String(120))

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='citizen')
    phone = db.Column(db.String(20))
    panchayat_id = db.Column(db.Integer, db.ForeignKey('panchayat.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    panchayat = db.relationship('Panchayat', backref='officials')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

# Initialize database
with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Create sample data
    panchayat = Panchayat(
        name='Sample Panchayat',
        code='SAMPLE001',
        min_lat=0,
        max_lat=90,
        min_lon=0,
        max_lon=180,
        contact_person='Panchayat Officer',
        contact_phone='+1234567890',
        contact_email='panchayat@example.com'
    )
    db.session.add(panchayat)
    
    admin = User(
        username='admin',
        email='admin@example.com',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    official = User(
        username='official',
        email='official@example.com',
        role='official',
        phone='+91 98765 43210',
        panchayat_id=panchayat.id
    )
    official.set_password('official123')
    db.session.add(official)
    
    db.session.commit()
    
    # Test query
    users = User.query.all()
    print(f"SUCCESS: Created {len(users)} users")
    for user in users:
        print(f"  - {user.username} ({user.role}) - Panchayat: {user.panchayat_id}")

print("Database created successfully!")
print("Starting minimal Flask app...")

@app.route('/')
def index():
    users = User.query.all()
    return f"<h1>Smart Road Reporter</h1><p>Found {len(users)} users in database</p>"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
