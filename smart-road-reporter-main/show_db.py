#!/usr/bin/env python3
"""
Show all database entries
"""

from app import app
from models import db, User, Report, Panchayat, ReportUpdate, NotificationLog

def show_database():
    with app.app_context():
        print('=' * 60)
        print('DATABASE ENTRIES OVERVIEW')
        print('=' * 60)
        
        # USERS
        print('\n1. USERS')
        print('-' * 40)
        users = User.query.all()
        for user in users:
            print(f'ID: {user.id}')
            print(f'Username: {user.username}')
            print(f'Email: {user.email}')
            print(f'Role: {user.role}')
            phone = user.phone if user.phone else 'Not set'
            print(f'Phone: {phone}')
            print(f'Created: {user.created_at}')
            print(f'Reports Count: {len(user.reports)}')
            print('-' * 20)
        
        # PANCHAYATS
        print('\n2. PANCHAYATS')
        print('-' * 40)
        panchayats = Panchayat.query.all()
        for p in panchayats:
            print(f'ID: {p.id}')
            print(f'Name: {p.name}')
            print(f'Code: {p.code}')
            print(f'Contact: {p.contact_person}')
            print(f'Phone: {p.contact_phone}')
            print(f'Email: {p.contact_email}')
            print(f'Bounds: ({p.min_lat}, {p.min_lon}) to ({p.max_lat}, {p.max_lon})')
            print(f'Reports Count: {len(p.reports)}')
            print('-' * 20)
        
        # REPORTS
        print('\n3. REPORTS')
        print('-' * 40)
        reports = Report.query.all()
        for report in reports:
            print(f'ID: {report.id}')
            print(f'Title: {report.title}')
            desc = report.description if report.description else 'No description'
            print(f'Description: {desc}')
            print(f'Status: {report.status}')
            print(f'Type: {report.issue_type}')
            print(f'Severity: {report.severity}')
            print(f'Confidence: {report.confidence}')
            print(f'Location: {report.latitude}, {report.longitude}')
            addr = report.address if report.address else 'No address'
            print(f'Address: {addr}')
            img = report.image_filename if report.image_filename else 'No image'
            print(f'Image: {img}')
            print(f'Reported by: {report.reported_by.username} (ID: {report.reported_by_id})')
            panch = report.panchayat.name if report.panchayat else 'None'
            print(f'Panchayat: {panch}')
            print(f'Created: {report.created_at}')
            print(f'Updated: {report.updated_at}')
            print('-' * 20)
        
        # REPORT UPDATES
        print('\n4. REPORT UPDATES')
        print('-' * 40)
        updates = ReportUpdate.query.all()
        for update in updates:
            print(f'ID: {update.id}')
            print(f'Report ID: {update.report_id}')
            print(f'User: {update.user.username}')
            print(f'Status: {update.status}')
            comment = update.comment if update.comment else 'No comment'
            print(f'Comment: {comment}')
            img = update.image_filename if update.image_filename else 'No image'
            print(f'Image: {img}')
            print(f'Created: {update.created_at}')
            print('-' * 20)
        
        # NOTIFICATIONS
        print('\n5. NOTIFICATIONS')
        print('-' * 40)
        notifications = NotificationLog.query.all()
        for notif in notifications:
            print(f'ID: {notif.id}')
            print(f'Report ID: {notif.report_id}')
            print(f'Channel: {notif.channel}')
            print(f'Recipient: {notif.recipient}')
            print(f'Status: {notif.status}')
            print(f'Created: {notif.created_at}')
            print('-' * 20)
        
        print('\n' + '=' * 60)
        print('SUMMARY')
        print('=' * 60)
        print(f'Total Users: {len(users)}')
        print(f'Total Reports: {len(reports)}')
        print(f'Total Panchayats: {len(panchayats)}')
        print(f'Total Updates: {len(updates)}')
        print(f'Total Notifications: {len(notifications)}')

if __name__ == '__main__':
    show_database()
