import MySQLdb
import os

def migrate_database():
    try:
        # Connection details (XAMPP default)
        db = MySQLdb.connect(
            host='localhost',
            user='root',
            passwd='',
            db='pawmedic_db'
        )
        cursor = db.cursor()
        
        # Check if dob column exists in pets table
        cursor.execute("SHOW COLUMNS FROM pets LIKE 'dob'")
        result = cursor.fetchone()
        
        if not result:
            print("Adding 'dob' column to 'pets' table...")
            cursor.execute("ALTER TABLE pets ADD COLUMN dob DATE AFTER age")
            print("'dob' column added successfully.")
        else:
            print("'dob' column already exists in 'pets' table.")
            
        db.commit()
        db.close()
        print("Migration completed successfully.")
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate_database()
