import MySQLdb
try:
    db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
    cursor = db.cursor()
    cursor.execute("DESCRIBE pets")
    columns = cursor.fetchall()
    for col in columns:
        print(col)
    db.close()
except Exception as e:
    print(f"Error: {e}")
