import MySQLdb
try:
    db = MySQLdb.connect(host='localhost', user='root', passwd='', db='pawmedic_db')
    cursor = db.cursor()
    cursor.execute("SELECT id, full_name FROM users WHERE email = 'eswarch2004y@gmail.com'")
    user = cursor.fetchone()
    if user:
        print(f"USER_ID_FOUND: {user[0]}")
        cursor.execute("SELECT id, name FROM pets WHERE user_id = %s LIMIT 1", (user[0],))
        pet = cursor.fetchone()
        if pet:
            print(f"PET_ID_FOUND: {pet[0]} ({pet[1]})")
        else:
            print("NO_PET_FOUND")
    else:
        print("USER_NOT_FOUND")
    db.close()
except Exception as e:
    print(f"Error: {e}")
