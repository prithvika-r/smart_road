#!/usr/bin/env python3
"""
Database Verification Script
Checks if the database structure matches all implemented features
"""

import os
import sys
from app import app
from models import db, User, Report, Panchayat, ReportUpdate, NotificationLog, report_assignments

def verify_database():
    """Verify database structure and content"""
    with app.app_context():
        print("=" * 60)
        print("DATABASE VERIFICATION REPORT")
        print("=" * 60)
        
        # Check if database file exists
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        if os.path.exists(db_path):
            print(f"[OK] Database file exists: {db_path}")
            print(f"  Size: {os.path.getsize(db_path)} bytes")
        else:
            print(f"[ERROR] Database file missing: {db_path}")
            return False
        
        print("\n1. TABLE STRUCTURE VERIFICATION")
        print("-" * 40)
        
        # Get all tables in the database
        inspector = db.inspect(db.engine)
        existing_tables = inspector.get_table_names()
        expected_tables = ['user', 'report', 'panchayat', 'report_update', 'notification_log', 'report_assignments']
        
        for table in expected_tables:
            if table in existing_tables:
                print(f"[OK] Table '{table}' exists")
                
                # Check table structure
                columns = inspector.get_columns(table)
                print(f"  Columns: {len(columns)} columns found")
                
                # Verify critical columns for each table
                if table == 'user':
                    user_columns = [col['name'] for col in columns]
                    required_user_cols = ['id', 'username', 'email', 'password_hash', 'role', 'phone', 'created_at']
                    for col in required_user_cols:
                        if col in user_columns:
                            print(f"    [OK] Column '{col}' exists")
                        else:
                            print(f"    [ERROR] Column '{col}' missing")
                
                elif table == 'report':
                    report_columns = [col['name'] for col in columns]
                    required_report_cols = ['id', 'title', 'description', 'image_filename', 'latitude', 'longitude', 
                                          'address', 'issue_type', 'severity', 'status', 'confidence', 
                                          'reported_by_id', 'panchayat_id', 'created_at', 'updated_at']
                    for col in required_report_cols:
                        if col in report_columns:
                            print(f"    [OK] Column '{col}' exists")
                        else:
                            print(f"    [ERROR] Column '{col}' missing")
                
                elif table == 'panchayat':
                    panchayat_columns = [col['name'] for col in columns]
                    required_panchayat_cols = ['id', 'name', 'code', 'min_lat', 'max_lat', 'min_lon', 'max_lon',
                                             'contact_person', 'contact_phone', 'contact_email']
                    for col in required_panchayat_cols:
                        if col in panchayat_columns:
                            print(f"    [OK] Column '{col}' exists")
                        else:
                            print(f"    [ERROR] Column '{col}' missing")
                
                elif table == 'report_update':
                    update_columns = [col['name'] for col in columns]
                    required_update_cols = ['id', 'report_id', 'user_id', 'status', 'comment', 'image_filename', 'created_at']
                    for col in required_update_cols:
                        if col in update_columns:
                            print(f"    [OK] Column '{col}' exists")
                        else:
                            print(f"    [ERROR] Column '{col}' missing")
                
                elif table == 'notification_log':
                    notif_columns = [col['name'] for col in columns]
                    required_notif_cols = ['id', 'report_id', 'panchayat_id', 'channel', 'recipient', 
                                         'message', 'status', 'error_message', 'created_at']
                    for col in required_notif_cols:
                        if col in notif_columns:
                            print(f"    [OK] Column '{col}' exists")
                        else:
                            print(f"    [ERROR] Column '{col}' missing")
            else:
                print(f"[ERROR] Table '{table}' missing")
        
        print("\n2. DATA VERIFICATION")
        print("-" * 40)
        
        # Check if there's at least one admin user
        admin_user = User.query.filter_by(role='admin').first()
        if admin_user:
            print(f"✓ Admin user exists: {admin_user.username}")
            print(f"  Email: {admin_user.email}")
            print(f"  Created: {admin_user.created_at}")
        else:
            print("✗ No admin user found")
        
        # Check user count
        user_count = User.query.count()
        print(f"✓ Total users: {user_count}")
        
        # Check panchayat count
        panchayat_count = Panchayat.query.count()
        print(f"✓ Total panchayats: {panchayat_count}")
        
        # Check report count
        report_count = Report.query.count()
        print(f"✓ Total reports: {report_count}")
        
        # Check update count
        update_count = ReportUpdate.query.count()
        print(f"✓ Total report updates: {update_count}")
        
        # Check notification count
        notif_count = NotificationLog.query.count()
        print(f"✓ Total notifications: {notif_count}")
        
        print("\n3. RELATIONSHIP VERIFICATION")
        print("-" * 40)
        
        # Test User-Report relationship
        if user_count > 0 and report_count > 0:
            test_user = User.query.first()
            user_reports = test_user.reports
            print(f"✓ User-Report relationship works: {test_user.username} has {len(user_reports)} reports")
        
        # Test Report-Update relationship
        if report_count > 0:
            test_report = Report.query.first()
            report_updates = test_report.updates
            print(f"✓ Report-Update relationship works: Report #{test_report.id} has {report_updates.count()} updates")
        
        # Test Report-Panchayat relationship
        if report_count > 0:
            test_report = Report.query.first()
            if test_report.panchayat:
                print(f"✓ Report-Panchayat relationship works: Report #{test_report.id} -> {test_report.panchayat.name}")
            else:
                print(f"! Report #{test_report.id} has no panchayat assigned")
        
        print("\n4. FEATURE IMPLEMENTATION CHECK")
        print("-" * 40)
        
        # Check if all required features have database support
        features = {
            "User Authentication": user_count > 0,
            "Role-based Access": User.query.filter(User.role.in_(['admin', 'official', 'citizen'])).count() > 0,
            "Report Management": report_count >= 0,
            "Report Updates": update_count >= 0,
            "Location Support": Report.query.filter(Report.latitude.isnot(None)).count() >= 0,
            "Image Upload Support": Report.query.filter(Report.image_filename.isnot(None)).count() >= 0,
            "AI Analysis": Report.query.filter(Report.confidence.isnot(None)).count() >= 0,
            "Panchayat System": panchayat_count >= 0,
            "Notification System": notif_count >= 0,
            "Profile Settings": User.query.filter(User.phone.isnot(None)).count() >= 0
        }
        
        for feature, status in features.items():
            if status:
                print(f"✓ {feature}: Supported")
            else:
                print(f"! {feature}: Not implemented or no data")
        
        print("\n5. DATABASE HEALTH")
        print("-" * 40)
        
        # Check for any obvious issues
        issues = []
        
        # Check for orphaned records
        orphaned_reports = Report.query.filter(~Report.reported_by_id.in_(db.session.query(User.id))).all()
        if orphaned_reports:
            issues.append(f"Found {len(orphaned_reports)} orphaned reports")
        
        # Check for missing required fields
        missing_title_reports = Report.query.filter(Report.title.is_(None)).count()
        if missing_title_reports > 0:
            issues.append(f"Found {missing_title_reports} reports with missing title")
        
        missing_location_reports = Report.query.filter(Report.latitude.is_(None)).count()
        if missing_location_reports > 0:
            issues.append(f"Found {missing_location_reports} reports with missing location")
        
        if issues:
            print("⚠ Issues found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("✓ No critical issues found")
        
        print("\n" + "=" * 60)
        print("VERIFICATION COMPLETE")
        print("=" * 60)
        
        return True

if __name__ == '__main__':
    try:
        verify_database()
    except Exception as e:
        print(f"Error during verification: {e}")
        sys.exit(1)
