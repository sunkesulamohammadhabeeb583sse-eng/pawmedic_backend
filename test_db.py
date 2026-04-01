import MySQLdb
try:
    db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
    cursor = db.cursor()
    cursor.execute("SHOW VARIABLES LIKE 'max_allowed_packet'")
    res = cursor.fetchone()
    print(f"Current max_allowed_packet: {res}")
    db.close()
except Exception as e:
    print(f"Error: {e}")
