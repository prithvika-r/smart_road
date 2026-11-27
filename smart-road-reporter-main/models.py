from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

# Initialize SQLAlchemy
db = SQLAlchemy()

# Association table for many-to-many relationship between users and reports
report_assignments = db.Table('report_assignments',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('report_id', db.Integer, db.ForeignKey('report.id'), primary_key=True),
    db.Column('assigned_at', db.DateTime, default=datetime.utcnow)
)

class User(UserMixin, db.Model):
    """User model for authentication and authorization"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='citizen')  # citizen, official, admin
    phone = db.Column(db.String(20))
    panchayat_id = db.Column(db.Integer, db.ForeignKey('panchayat.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assigned_reports = db.relationship('Report', secondary=report_assignments, 
                                     backref=db.backref('assigned_officials', lazy='dynamic'))
    panchayat = db.relationship('Panchayat', backref='officials')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_official(self):
        return self.role in ['official', 'admin']

class Report(db.Model):
    """Model for road issue reports"""
    __tablename__ = 'report'
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_review', 'In Review'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected')
    ]
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image_filename = db.Column(db.String(255))
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(500))
    issue_type = db.Column(db.String(50))
    severity = db.Column(db.String(20))
    status = db.Column(db.String(20), default='pending')
    confidence = db.Column(db.Float)
    
    # Foreign keys
    reported_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    panchayat_id = db.Column(db.Integer, db.ForeignKey('panchayat.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    reported_by = db.relationship('User', backref='reports', foreign_keys=[reported_by_id])
    panchayat = db.relationship('Panchayat', backref='reports')
    updates = db.relationship('ReportUpdate', backref='report', lazy='dynamic', 
                            order_by='desc(ReportUpdate.created_at)')
    
    def to_dict(self):
        """Convert model to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image_url': f'/uploads/{self.image_filename}' if self.image_filename else None,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'issue_type': self.issue_type,
            'severity': self.severity,
            'status': self.status,
            'confidence': self.confidence,
            'reported_by': self.reported_by.username,
            'panchayat': self.panchayat.name if self.panchayat else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'updates_count': self.updates.count()
        }

class ReportUpdate(db.Model):
    """Model for tracking updates to reports"""
    __tablename__ = 'report_update'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('report.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20))
    comment = db.Column(db.Text)
    image_filename = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='report_updates')
    
    def to_dict(self):
        return {
            'id': self.id,
            'report_id': self.report_id,
            'user': self.user.username,
            'status': self.status,
            'comment': self.comment,
            'image_url': f'/uploads/{self.image_filename}' if self.image_filename else None,
            'created_at': self.created_at.isoformat()
        }

class Panchayat(db.Model):
    """Model for local administrative units"""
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
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'contact_person': self.contact_person,
            'contact_phone': self.contact_phone,
            'contact_email': self.contact_email
        }

class NotificationLog(db.Model):
    """Model for tracking notifications"""
    __tablename__ = 'notification_log'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('report.id'))
    panchayat_id = db.Column(db.Integer, db.ForeignKey('panchayat.id'))
    channel = db.Column(db.String(20))  # email, whatsapp, sms
    recipient = db.Column(db.String(200))
    message = db.Column(db.Text)
    status = db.Column(db.String(20))  # sent, failed, pending
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    report = db.relationship('Report', backref='notifications')
    panchayat = db.relationship('Panchayat', backref='notifications')
    
    def to_dict(self):
        return {
            'id': self.id,
            'report_id': self.report_id,
            'panchayat': self.panchayat.name if self.panchayat else None,
            'channel': self.channel,
            'recipient': self.recipient,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'message_preview': (self.message[:100] + '...') if self.message and len(self.message) > 100 else self.message
        }


class AuditLog(db.Model):
    """Model for tracking system audit logs"""
    __tablename__ = 'audit_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)  # CREATE, UPDATE, DELETE, LOGIN, LOGOUT, etc.
    resource_type = db.Column(db.String(50), nullable=False)  # User, Report, Panchayat, etc.
    resource_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text)  # JSON string of additional details
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='audit_logs')
    
    def to_dict(self):
        """Convert model to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else 'System',
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'timestamp': self.timestamp.isoformat()
        }
