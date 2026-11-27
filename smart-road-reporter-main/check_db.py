import sqlite3

# Connect to database
conn = sqlite3.connect('smartroad.db')
cursor = conn.cursor()

print("DATABASE STRUCTURE CHECK")
print("=" * 50)

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f'\nTables found: {len(tables)}')

for table_name, in tables:
    print(f'\nTable: {table_name}')
    print("-" * 30)
    
    # Get table structure
    cursor.execute(f'PRAGMA table_info({table_name});')
    columns = cursor.fetchall()
    print('Columns:')
    for col in columns:
        nullable = "NULL" if col[3] == 0 else "NOT NULL"
        default = f" DEFAULT {col[4]}" if col[4] is not None else ""
        print(f'  - {col[1]} ({col[2]}) {nullable}{default}')
    
    # Count records
    cursor.execute(f'SELECT COUNT(*) FROM {table_name};')
    count = cursor.fetchone()[0]
    print(f'Records: {count}')
    
    # Show sample data for tables with few records
    if count > 0 and count <= 10:
        cursor.execute(f'SELECT * FROM {table_name} LIMIT 5;')
        rows = cursor.fetchall()
        if rows:
            print('Sample data:')
            for i, row in enumerate(rows, 1):
                print(f'  {i}. {row}')

print("\n" + "=" * 50)
print("Database check complete!")

# Check for required tables
required_tables = ['user', 'panchayat', 'report', 'report_update', 'notification_log', 'audit_log']
missing_tables = [t for t in required_tables if t not in [table[0] for table in tables]]

if missing_tables:
    print(f"ERROR: Missing tables: {missing_tables}")
else:
    print("SUCCESS: All required tables present!")

# Check for sample data
cursor.execute("SELECT COUNT(*) FROM user WHERE role='admin';")
admin_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM user WHERE role='official';")
official_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM panchayat;")
panchayat_count = cursor.fetchone()[0]

print(f"\nSample Data Status:")
print(f"  - Admin users: {admin_count}")
print(f"  - Official users: {official_count}")
print(f"  - Panchayats: {panchayat_count}")

if admin_count > 0 and official_count > 0 and panchayat_count > 0:
    print("SUCCESS: Sample data created successfully!")
else:
    print("WARNING: Some sample data may be missing")

conn.close()
