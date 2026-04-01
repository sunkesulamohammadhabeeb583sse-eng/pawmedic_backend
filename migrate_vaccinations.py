import MySQLdb
import os

# Database configuration
host = 'localhost'
user = 'root'
password = ''
db = 'pawmedic_db'

def migrate():
    try:
        connection = MySQLdb.connect(
            host=host,
            user=user,
            passwd=password,
            db=db
        )
        with connection.cursor() as cursor:
            # Check if columns exist
            cursor.execute("DESCRIBE vaccination_entries")
            columns = [col[0] for col in cursor.fetchall()]
            
            new_columns = [
                ("veterinarian", "VARCHAR(150) DEFAULT NULL"),
                ("clinic", "VARCHAR(150) DEFAULT NULL"),
                ("batch_number", "VARCHAR(100) DEFAULT NULL"),
                ("notes", "TEXT DEFAULT NULL"),
                ("next_due_date", "VARCHAR(20) DEFAULT NULL"),
                ("pet_name", "VARCHAR(100) DEFAULT NULL"),
                ("overdue_days", "INT DEFAULT 0")
            ]
            
            for col_name, col_type in new_columns:
                if col_name not in columns:
                    print(f"Adding column {col_name}...")
                    cursor.execute(f"ALTER TABLE vaccination_entries ADD COLUMN {col_name} {col_type}")
            
            connection.commit()
            print("Migration completed successfully!")
            
    except Exception as e:
        print(f"Migration error: {e}")
        print("Note: If the database is not running or credentials differ, please update the table manually.")
    finally:
        if 'connection' in locals():
            connection.close()

if __name__ == "__main__":
    migrate()
