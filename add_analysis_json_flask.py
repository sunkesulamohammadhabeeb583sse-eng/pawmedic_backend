from app import create_app
from models.db import mysql

app = create_app()
with app.app_context():
    cursor = mysql.connection.cursor()
    try:
        cursor.execute("ALTER TABLE scan_reports ADD COLUMN analysis_json TEXT NULL")
        mysql.connection.commit()
        print("Success: Added analysis_json column")
    except Exception as err:
        print(f"Error or already exists: {err}")
    
    cursor.execute("DESCRIBE scan_reports")
    cols = cursor.fetchall()
    print("Columns are:", [c[0] for c in cols])
