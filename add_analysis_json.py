import mysql.connector
import os

DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASS = os.environ.get('DB_PASS', '')
DB_NAME = os.environ.get('DB_NAME', 'pawmedic_db')

try:
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )
    cursor = conn.cursor()
    
    print("Adding analysis_json column to scan_reports...")
    try:
        cursor.execute("ALTER TABLE scan_reports ADD COLUMN analysis_json TEXT NULL")
        conn.commit()
        print("Success: Added analysis_json column")
    except mysql.connector.Error as err:
        if err.errno == 1060:
            print("Column analysis_json already exists.")
        else:
            print(f"Error: {err}")
            
    # Also update tables_structure.txt
    cursor.execute("DESCRIBE scan_reports")
    columns = cursor.fetchall()
    print("\nCurrent columns in scan_reports:")
    for col in columns:
        print(f"- {col[0]} ({col[1]})")

    cursor.close()
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
