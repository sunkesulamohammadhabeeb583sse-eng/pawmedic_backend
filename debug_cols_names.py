import MySQLdb
try:
    db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
    cursor = db.cursor()
    cursor.execute("DESCRIBE pets")
    columns = [col[0] for col in cursor.fetchall()]
    print(", ".join(columns))
    db.close()
except Exception as e:
    print(f"Error: {e}")
