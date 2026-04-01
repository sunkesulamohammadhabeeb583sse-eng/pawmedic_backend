import MySQLdb

def check_tables():
    tables = ["daily_care_records", "activity_records"]
    try:
        db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
        cursor = db.cursor()
        with open("records_structure.txt", "w", encoding="utf-8") as f:
            for table in tables:
                cursor.execute(f"DESCRIBE {table}")
                columns = cursor.fetchall()
                f.write(f"\nTable: {table}\n")
                f.write("Column | Type | Null | Key | Default | Extra\n")
                f.write("-" * 50 + "\n")
                for col in columns:
                    f.write(f"{col[0]} | {col[1]} | {col[2]} | {col[3]} | {col[4]} | {col[5]}\n")
        db.close()
    except Exception as e:
        with open("records_structure.txt", "w", encoding="utf-8") as f:
            f.write(f"Error: {e}")

if __name__ == "__main__":
    check_tables()
