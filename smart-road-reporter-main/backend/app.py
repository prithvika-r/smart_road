import os
from flask import Flask, request, jsonify, send_from_directory, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime
import logging
from functools import wraps

# Import models and utilities
from models import db, User, Report, Panchayat, ReportUpdate, NotificationLog, report_assignments
from ai_client import analyze_image
from notifier import notifier, send_notification

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///smartroad.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db.init_app(app)

# Allowed file extensions for uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def token_required(f):
    """Decorator for routes that require authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        # In a real app, verify the JWT token here
        # For now, we'll just check if the token exists in the database
        user = User.query.filter_by(api_token=token).first()
        if not user:
            return jsonify({'message': 'Invalid token'}), 401
            
        return f(user, *args, **kwargs)
    return decorated

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})

@app.route('/api/reports', methods=['GET'])
@token_required
def get_reports(current_user):
    """Get all reports (with filtering)"""
    try:
        # Basic filtering
        status = request.args.get('status')
        issue_type = request.args.get('type')
        severity = request.args.get('severity')
        
        query = Report.query
        
        # Apply filters
        if status:
            query = query.filter(Report.status == status)
        if issue_type:
            query = query.filter(Report.issue_type == issue_type)
        if severity:
            query = query.filter(Report.severity == severity)
            
        # For officials, only show reports in their jurisdiction
        if current_user.role == 'official' and current_user.panchayat_id:
            query = query.filter(Report.panchayat_id == current_user.panchayat_id)
        # For citizens, only show their own reports
        elif current_user.role == 'citizen':
            query = query.filter(Report.reported_by_id == current_user.id)
            
        reports = query.order_by(Report.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [report.to_dict() for report in reports],
            'count': len(reports)
        })
        
    except Exception as e:
        logger.error(f"Error fetching reports: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports/<int:report_id>', methods=['GET'])
@token_required
def get_report(current_user, report_id):
    """Get a single report by ID"""
    try:
        report = Report.query.get_or_404(report_id)
        
        # Check permissions
        if current_user.role == 'citizen' and report.reported_by_id != current_user.id:
            return jsonify({'success': False, 'error': 'Not authorized'}), 403
            
        if current_user.role == 'official' and report.panchayat_id != current_user.panchayat_id:
            return jsonify({'success': False, 'error': 'Not authorized'}), 403
            
        return jsonify({
            'success': True,
            'data': report.to_dict(),
            'updates': [update.to_dict() for update in report.updates]
        })
        
    except Exception as e:
        logger.error(f"Error fetching report {report_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports', methods=['POST'])
@token_required
def create_report(current_user):
    """Create a new report"""
    try:
        # Get form data
        data = request.form.to_dict()
        
        # Validate required fields
        required_fields = ['title', 'latitude', 'longitude']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        # Handle file upload
        image_file = request.files.get('image')
        image_filename = None
        
        if image_file and allowed_file(image_file.filename):
            # Generate a secure filename
            filename = secure_filename(image_file.filename)
            image_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            image_file.save(image_path)
            
            # Analyze the image
            try:
                analysis = analyze_image(image_path)
                data.update({
                    'issue_type': analysis.get('type'),
                    'severity': analysis.get('severity'),
                    'confidence': analysis.get('confidence')
                })
            except Exception as e:
                logger.error(f"Error analyzing image: {e}")
        
        # Find the panchayat based on coordinates
        panchayat = Panchayat.query.filter(
            Panchayat.min_lat <= float(data['latitude']),
            Panchayat.max_lat >= float(data['latitude']),
            Panchayat.min_lon <= float(data['longitude']),
            Panchayat.max_lon >= float(data['longitude'])
        ).first()
        
        # Create the report
        report = Report(
            title=data['title'],
            description=data.get('description'),
            image_filename=image_filename,
            latitude=float(data['latitude']),
            longitude=float(data['longitude']),
            address=data.get('address'),
            issue_type=data.get('issue_type', 'other'),
            severity=data.get('severity', 'medium'),
            confidence=data.get('confidence'),
            reported_by_id=current_user.id,
            panchayat_id=panchayat.id if panchayat else None,
            status='pending'
        )
        
        db.session.add(report)
        db.session.commit()
        
        # Notify the panchayat if contact info is available
        if panchayat and panchayat.contact_email:
            subject = f"New Road Issue Reported: {report.title}"
            message = f"""
            A new road issue has been reported in your jurisdiction:
            
            Title: {report.title}
            Description: {report.description or 'No description provided'}
            Location: {report.latitude}, {report.longitude}
            Issue Type: {report.issue_type}
            Severity: {report.severity}
            
            Please review and take appropriate action.
            """
            
            send_notification(
                panchayat.contact_email,
                message,
                notification_type='email',
                subject=subject
            )
            
            # Log the notification
            notification = NotificationLog(
                report_id=report.id,
                panchayat_id=panchayat.id,
                channel='email',
                recipient=panchayat.contact_email,
                message=message,
                status='sent'
            )
            db.session.add(notification)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Report created successfully',
            'report_id': report.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating report: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports/<int:report_id>', methods=['PUT'])
@token_required
def update_report(current_user, report_id):
    """Update a report's status or details"""
    try:
        report = Report.query.get_or_404(report_id)
        
        # Check permissions
        if current_user.role == 'citizen' and report.reported_by_id != current_user.id:
            return jsonify({'success': False, 'error': 'Not authorized'}), 403
            
        if current_user.role == 'official' and report.panchayat_id != current_user.panchayat_id:
            return jsonify({'success': False, 'error': 'Not authorized'}), 403
        
        data = request.get_json()
        
        # Update fields if provided
        if 'status' in data:
            report.status = data['status']
            
            # Create an update entry
            update = ReportUpdate(
                report_id=report.id,
                user_id=current_user.id,
                status=data['status'],
                comment=data.get('comment')
            )
            db.session.add(update)
            
            # If status is changed to resolved, notify the reporter
            if data['status'] == 'resolved' and current_user.id != report.reported_by_id:
                reporter = User.query.get(report.reported_by_id)
                if reporter and reporter.email:
                    subject = f"Your Report Has Been Resolved: {report.title}"
                    message = f"""
                    The following road issue you reported has been marked as resolved:
                    
                    Title: {report.title}
                    Status: Resolved
                    
                    Thank you for helping improve our community!
                    """
                    
                    send_notification(
                        reporter.email,
                        message,
                        notification_type='email',
                        subject=subject
                    )
                    
                    # Log the notification
                    notification = NotificationLog(
                        report_id=report.id,
                        user_id=reporter.id,
                        channel='email',
                        recipient=reporter.email,
                        message=message,
                        status='sent'
                    )
                    db.session.add(notification)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Report updated successfully',
            'report': report.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating report {report_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/panchayats', methods=['GET'])
def get_panchayats():
    """Get all panchayats"""
    try:
        panchayats = Panchayat.query.all()
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in panchayats]
        })
    except Exception as e:
        logger.error(f"Error fetching panchayats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/panchayats/<int:panchayat_id>', methods=['GET'])
def get_panchayat(panchayat_id):
    """Get a single panchayat by ID"""
    try:
        panchayat = Panchayat.query.get_or_404(panchayat_id)
        return jsonify({
            'success': True,
            'data': panchayat.to_dict()
        })
    except Exception as e:
        logger.error(f"Error fetching panchayat {panchayat_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return jsonify({'success': False, 'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# Initialize the database
def init_db():
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            logger.info("Created default admin user")

if __name__ == '__main__':
    # Initialize the database
    init_db()
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
