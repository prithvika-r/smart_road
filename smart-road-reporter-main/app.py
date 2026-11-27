import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from babel.dates import format_datetime
import humanize
from functools import wraps
from models import db, User, Report, Panchayat, ReportUpdate, NotificationLog, AuditLog
from ai_client import analyze_image
import json
import os
from sqlalchemy import text

# Initialize Flask app
app = Flask(__name__)
app.config.from_pyfile('config.py')

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db.init_app(app)

# Add filters
@app.template_filter('datetimeformat')
def format_datetime_filter(value, format='medium'):
    if format == 'full':
        format="EEEE, d. MMMM y 'at' HH:mm"
    elif format == 'medium':
        format="%b %d, %Y"
    return value.strftime(format)

@app.template_filter('humanize')
def humanize_filter(value):
    return humanize.naturaltime(datetime.utcnow() - value)

# Login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You need to be an admin to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def official_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['official', 'admin']:
            flash('You need to be an official or admin to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def log_audit(action, resource_type, resource_id=None, details=None):
    """Helper function to log audit events"""
    audit_log = AuditLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=json.dumps(details) if details else None,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent', '')
    )
    db.session.add(audit_log)
    db.session.commit()

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role in ['admin', 'official']:
            reports = Report.query.order_by(Report.created_at.desc()).all()
        else:
            reports = Report.query.filter_by(reported_by_id=current_user.id).order_by(Report.created_at.desc()).all()
        
        # Calculate statistics
        stats = {
            'total': len(reports),
            'pending': len([r for r in reports if r.status == 'pending']),
            'in_progress': len([r for r in reports if r.status == 'in_progress']),
            'resolved': len([r for r in reports if r.status == 'resolved'])
        }
        
        # Get only recent reports for display
        recent_reports = reports[:5]
        
        # Get recent updates for activity feed
        if current_user.role in ['admin', 'official']:
            recent_updates = ReportUpdate.query.order_by(ReportUpdate.created_at.desc()).limit(5).all()
        else:
            # For citizens, show updates on their own reports only
            recent_updates = ReportUpdate.query.join(Report).filter(
                Report.reported_by_id == current_user.id
            ).order_by(ReportUpdate.created_at.desc()).limit(5).all()
        
        # Calculate issue type statistics for quick stats
        issue_types = {}
        for report in reports:
            issue_type = report.issue_type or 'other'
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        # Convert reports to dictionaries for JSON serialization
        reports_data = []
        for report in reports:
            reports_data.append({
                'id': report.id,
                'title': report.title,
                'status': report.status,
                'severity': report.severity,
                'latitude': report.latitude,
                'longitude': report.longitude,
                'issue_type': report.issue_type,
                'description': report.description
            })
        
        return render_template('dashboard.html', 
                             reports=recent_reports,
                             all_reports=reports_data,
                             stats=stats,
                             recent_updates=recent_updates,
                             issue_types=issue_types)
    return render_template('index.html')

@app.route('/reports')
@login_required
def view_reports():
    if current_user.role in ['admin', 'official']:
        reports = Report.query.order_by(Report.created_at.desc()).all()
    else:
        reports = Report.query.filter_by(reported_by_id=current_user.id).order_by(Report.created_at.desc()).all()
    return render_template('view_reports.html', reports=reports)

@app.route('/report', methods=['GET', 'POST'])
@login_required
def report_issue():
    if request.method == 'POST':
        # Handle form submission
        title = request.form.get('title')
        description = request.form.get('description')
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        
        if not all([title, latitude, longitude]):
            flash('Please fill in all required fields', 'danger')
            return redirect(url_for('report_issue'))
        
        # Handle file upload
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                filename = secure_filename(file.filename)
                image_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
        
        # Analyze the image
        analysis = {}
        if image_filename:
            try:
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
                analysis = analyze_image(image_path)
            except Exception as e:
                print(f"Error analyzing image: {e}")
        
        # Create report
        report = Report(
            title=title,
            description=description,
            image_filename=image_filename,
            latitude=float(latitude),
            longitude=float(longitude),
            issue_type=analysis.get('type', 'other'),
            severity=analysis.get('severity', 'medium'),
            confidence=analysis.get('confidence'),
            reported_by_id=current_user.id,
            status='pending'
        )
        
        # Find panchayat based on coordinates
        panchayat = Panchayat.query.filter(
            Panchayat.min_lat <= float(latitude),
            Panchayat.max_lat >= float(latitude),
            Panchayat.min_lon <= float(longitude),
            Panchayat.max_lon >= float(longitude)
        ).first()
        
        if panchayat:
            report.panchayat_id = panchayat.id
        
        db.session.add(report)
        db.session.commit()
        
        return redirect(url_for('report_success', report_id=report.id))
    
    return render_template('report_issue.html')

@app.route('/report/success/<int:report_id>')
def report_success(report_id):
    # Verify the report exists and belongs to the current user
    report = Report.query.get_or_404(report_id)
    if current_user.id != report.reported_by_id and current_user.role not in ['admin', 'official']:
        abort(403)
    return render_template('report_success.html', report_id=report_id)

@app.route('/report/<int:report_id>')
def view_report(report_id):
    report = Report.query.get_or_404(report_id)
    return render_template('view_report.html', report=report)

@app.route('/delete_report/<int:report_id>', methods=['POST'])
@login_required
def delete_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    # Check if user has permission to delete
    if current_user.role != 'admin' and report.reported_by_id != current_user.id:
        flash('You do not have permission to delete this report.', 'danger')
        return redirect(url_for('view_report', report_id=report_id))
    
    # Delete associated updates first
    ReportUpdate.query.filter_by(report_id=report_id).delete()
    
    # Delete the report
    db.session.delete(report)
    db.session.commit()
    
    flash('Report deleted successfully!', 'success')
    return redirect(url_for('view_reports'))

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    # Get statistics
    total_users = User.query.count()
    total_reports = Report.query.count()
    pending_reports = Report.query.filter_by(status='pending').count()
    resolved_reports = Report.query.filter_by(status='resolved').count()
    
    # Get recent reports
    recent_reports = Report.query.order_by(Report.created_at.desc()).limit(5).all()
    
    # Get recent users
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_reports=total_reports,
                         pending_reports=pending_reports,
                         resolved_reports=resolved_reports,
                         recent_reports=recent_reports,
                         recent_users=recent_users)

# User Management Routes
@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    if search:
        query = query.filter(User.username.contains(search) | User.email.contains(search))
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/users.html', users=users, search=search)

@app.route('/admin/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        # Prevent admin from editing their own role to avoid locking themselves out
        if user.id == current_user.id and request.form.get('role') != 'admin':
            flash('You cannot change your own admin role.', 'danger')
            return redirect(url_for('admin_users'))
        
        old_data = {
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'phone': user.phone
        }
        
        user.username = request.form.get('username')
        user.email = request.form.get('email')
        user.role = request.form.get('role')
        user.phone = request.form.get('phone')
        
        # Update password if provided
        if request.form.get('password'):
            user.set_password(request.form.get('password'))
        
        db.session.commit()
        
        # Log the audit
        new_data = {
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'phone': user.phone
        }
        log_audit('UPDATE', 'User', user_id, {
            'old_data': old_data,
            'new_data': new_data
        })
        
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/edit_user.html', user=user)

@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deleting themselves
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin_users'))
    
    # Log the audit before deletion
    log_audit('DELETE', 'User', user_id, {
        'username': user.username,
        'email': user.email,
        'role': user.role
    })
    
    # Delete user's reports and updates first
    ReportUpdate.query.filter(Report.reported_by_id == user_id).delete()
    Report.query.filter_by(reported_by_id=user_id).delete()
    
    # Delete the user
    db.session.delete(user)
    db.session.commit()
    
    flash('User deleted successfully!', 'success')
    return redirect(url_for('admin_users'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Redirect based on user role
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == 'official':
        return redirect(url_for('official_dashboard'))
    else:
        return redirect(url_for('customer_dashboard'))

@app.route('/customer/dashboard')
@login_required
def customer_dashboard():
    # Get user's reports
    reports = Report.query.filter_by(reported_by_id=current_user.id)\
                        .order_by(Report.created_at.desc())\
                        .limit(5).all()
    
    # Get counts for dashboard
    all_reports = Report.query.filter_by(reported_by_id=current_user.id).all()
    stats = {
        'total': len(all_reports),
        'pending': len([r for r in all_reports if r.status == 'pending']),
        'in_progress': len([r for r in all_reports if r.status == 'in_progress']),
        'resolved': len([r for r in all_reports if r.status == 'resolved'])
    }
    
    return render_template('customer/dashboard.html', reports=reports, stats=stats)

@app.route('/official/dashboard')
@login_required
@official_required
def official_dashboard():
    # Get reports for the official's panchayat
    if current_user.role == 'admin':
        reports = Report.query.order_by(Report.created_at.desc()).limit(10).all()
        officials = User.query.filter(User.role == 'official').all()
    else:
        reports = Report.query.filter_by(panchayat_id=current_user.panchayat_id)\
                            .order_by(Report.created_at.desc())\
                            .limit(10).all()
        officials = User.query.filter_by(panchayat_id=current_user.panchayat_id, role='official').all()
    
    # Get recent activity (updates)
    recent_activity = ReportUpdate.query\
        .join(Report, ReportUpdate.report_id == Report.id)\
        .filter(Report.panchayat_id == current_user.panchayat_id)\
        .order_by(ReportUpdate.created_at.desc())\
        .limit(5).all()
    
    # Get counts for dashboard
    all_reports = Report.query.filter_by(panchayat_id=current_user.panchayat_id).all()
    stats = {
        'total': len(all_reports),
        'pending': len([r for r in all_reports if r.status == 'pending']),
        'in_progress': len([r for r in all_reports if r.status == 'in_progress']),
        'resolved': len([r for r in all_reports if r.status == 'resolved'])
    }
    
    return render_template('official/dashboard.html', 
                         reports=reports, 
                         stats=stats,
                         recent_activity=recent_activity,
                         officials=officials)

@app.route('/update_status/<int:report_id>', methods=['POST'])
@login_required
@official_required
def update_status(report_id):
    report = Report.query.get_or_404(report_id)
    status = request.form.get('status')
    comment = request.form.get('comment')
    
    if status not in ['pending', 'in_review', 'in_progress', 'resolved', 'rejected']:
        flash('Invalid status', 'danger')
        return redirect(url_for('view_report', report_id=report_id))
    
    # Create update
    update = ReportUpdate(
        report_id=report.id,
        user_id=current_user.id,
        status=status,
        comment=comment
    )
    
    # Handle file upload for update
    if 'image' in request.files:
        file = request.files['image']
        if file.filename != '':
            filename = secure_filename(file.filename)
            image_filename = f"update_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
            update.image_filename = image_filename
    
    db.session.add(update)
    report.status = status
    db.session.commit()
    
    flash('Status updated successfully', 'success')
    return redirect(url_for('view_report', report_id=report_id))

@app.route('/edit_report/<int:report_id>', methods=['POST'])
@login_required
def edit_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    # Check permissions
    if current_user.role == 'citizen' and report.reported_by_id != current_user.id:
        flash('Not authorized to edit this report', 'danger')
        return redirect(url_for('view_report', report_id=report_id))
    
    # Get form data
    title = request.form.get('title')
    description = request.form.get('description')
    
    if title:
        report.title = title
    if description:
        report.description = description
    
    db.session.commit()
    flash('Report updated successfully', 'success')
    return redirect(url_for('view_report', report_id=report_id))

# Authentication# User routes
@app.route('/profile')
@login_required
def profile():
    # Get user's reports
    user_reports = Report.query.filter_by(reported_by_id=current_user.id).order_by(Report.created_at.desc()).all()
    return render_template('profile.html', user=current_user, reports=user_reports)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        # Get form data
        email = request.form.get('email')
        phone = request.form.get('phone')
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Update basic info
        if email:
            # Check if email is already used by another user
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != current_user.id:
                flash('Email is already registered by another user', 'danger')
                return redirect(url_for('edit_profile'))
            current_user.email = email
        
        if phone:
            current_user.phone = phone
        
        # Handle password change
        if current_password and new_password:
            if current_user.check_password(current_password):
                if new_password == confirm_password:
                    current_user.set_password(new_password)
                    flash('Password updated successfully', 'success')
                else:
                    flash('New passwords do not match', 'danger')
                    return redirect(url_for('edit_profile'))
            else:
                flash('Current password is incorrect', 'danger')
                return redirect(url_for('edit_profile'))
        
        # Save changes to database
        db.session.commit()
        flash('Profile updated successfully', 'success')
        return redirect(url_for('profile'))
    
    return render_template('edit_profile.html', user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        
        flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role', 'citizen')
        panchayat_id = request.form.get('panchayat_id') if role == 'official' else None
        phone = request.form.get('phone')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        
        # Only allow admin role creation for existing admins
        if role == 'admin' and (not current_user.is_authenticated or current_user.role != 'admin'):
            flash('Only admins can create admin accounts', 'danger')
            return redirect(url_for('register'))
        
        user = User(
            username=username,
            email=email,
            role=role,
            phone=phone,
            panchayat_id=panchayat_id
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Log the registration
        log_audit('CREATE', 'User', user.id, {
            'username': username,
            'email': email,
            'role': role,
            'panchayat_id': panchayat_id
        })
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    # Get panchayats for official registration
    panchayats = Panchayat.query.all()
    return render_template('register.html', panchayats=panchayats)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# API endpoints
@app.route('/api/reports')
def api_reports():
    reports = Report.query.all()
    return jsonify([{
        'id': r.id,
        'title': r.title,
        'description': r.description,
        'latitude': r.latitude,
        'longitude': r.longitude,
        'status': r.status,
        'severity': r.severity,
        'created_at': r.created_at.isoformat()
    } for r in reports])

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

def init_db():
    """Initialize database with tables and sample data"""
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Check if database needs updates
        try:
            # Test if panchayat_id column exists in user table
            db.session.execute(text("SELECT panchayat_id FROM user LIMIT 1"))
            print("Database schema is up to date")
        except Exception:
            print("Updating database schema...")
            # Add panchayat_id column if it doesn't exist
            try:
                db.session.execute(text("ALTER TABLE user ADD COLUMN panchayat_id INTEGER"))
                print("Added panchayat_id column to user table")
            except Exception as e:
                print(f"Column may already exist: {e}")
        
        # Create sample panchayat if it doesn't exist
        if not Panchayat.query.filter_by(code='SAMPLE001').first():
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
            print("Created sample panchayat")
        else:
            print("Sample panchayat already exists")
        
        # Create admin user if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Created admin user")
        else:
            print("Admin user already exists")
        
        # Create official user if it doesn't exist
        if not User.query.filter_by(username='official').first():
            # Get first panchayat for assignment
            sample_panchayat = Panchayat.query.first()
            if sample_panchayat:
                official = User(
                    username='official',
                    email='official@example.com',
                    role='official',
                    phone='+91 98765 43210',
                    panchayat_id=sample_panchayat.id
                )
                official.set_password('official123')
                db.session.add(official)
                print("Created sample official user")
            else:
                print("No panchayat available for official assignment")
        else:
            # Update existing official to have panchayat if missing
            official = User.query.filter_by(username='official').first()
            if official and not official.panchayat_id:
                sample_panchayat = Panchayat.query.first()
                if sample_panchayat:
                    official.panchayat_id = sample_panchayat.id
                    if not official.phone:
                        official.phone = '+91 98765 43210'
                    print("Updated existing official user with panchayat assignment")
        
        try:
            db.session.commit()
            print("Database initialization/updates completed successfully")
        except Exception as e:
            print(f"Error committing changes: {e}")
            db.session.rollback()

if __name__ == '__main__':
    # Initialize the database
    init_db()
    
    # Run the application (allow overriding port via PORT env)
    port = int(os.environ.get('PORT', '5000'))
    app.run(debug=True, host='0.0.0.0', port=port)
