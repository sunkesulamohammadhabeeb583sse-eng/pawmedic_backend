import MySQLdb
try:
    db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
    cursor = db.cursor()
    print("Attempting to set GLOBAL max_allowed_packet to 64MB...")
    cursor.execute("SET GLOBAL max_allowed_packet=67108864")
    db.commit()
    cursor.execute("SHOW VARIABLES LIKE 'max_allowed_packet'")
    res = cursor.fetchone()
    print(f"New GLOBAL max_allowed_packet: {res}")
    db.close()
    print("Success! Please restart your MySQL connection (or the Flask app) for this to take effect consistently.")
except Exception as e:
    print(f"Error: {e}")
