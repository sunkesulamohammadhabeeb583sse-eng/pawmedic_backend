import MySQLdb
from datetime import datetime, timedelta
from config import Config
from utils.notifier import send_vaccination_reminder

def check_and_notify():
    """
    Daily check for vaccination reminders.
    Sends emails for vaccinations due tomorrow and today.
    Also sends alerts for missed/overdue vaccinations.
    """
    try:
        db = MySQLdb.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            passwd=Config.MYSQL_PASSWORD,
            db=Config.MYSQL_DB
        )
        cursor = db.cursor(MySQLdb.cursors.DictCursor)
        
        today = datetime.now()
        tomorrow = today + timedelta(days=1)
        
        today_str = today.strftime('%Y-%m-%d')
        tomorrow_str = tomorrow.strftime('%Y-%m-%d')
        
        # Query for upcoming vaccinations (due today or tomorrow)
        # We join with users to get the email
        query = """
            SELECT v.*, p.name as pet_name, u.email as user_email
            FROM vaccination_entries v
            JOIN pets p ON v.pet_id = p.id
            JOIN users u ON v.user_id = u.id
            WHERE v.status = 'upcoming' AND (v.date = %s OR v.date = %s)
        """
        cursor.execute(query, (today_str, tomorrow_str))
        reminders = cursor.fetchall()
        
        for r in reminders:
            is_today = r['date'] == today_str
            time_label = "today" if is_today else "tomorrow"
            print(f"🔔 Sending reminder for {r['pet_name']}'s {r['name']} due {time_label}")
            send_vaccination_reminder(
                r['user_email'], 
                r['pet_name'], 
                r['name'], 
                r['date']
            )
            
        # Query for missed vaccinations (overdue)
        # Logic: status is 'upcoming' but date is in the past
        query_overdue = """
            SELECT v.*, p.name as pet_name, u.email as user_email
            FROM vaccination_entries v
            JOIN pets p ON v.pet_id = p.id
            JOIN users u ON v.user_id = u.id
            WHERE v.status = 'upcoming' AND v.date < %s
        """
        cursor.execute(query_overdue, (today_str,))
        overdue = cursor.fetchall()
        
        for o in overdue:
            print(f"⚠️ Sending missed alert for {o['pet_name']}'s {o['name']} (was due {o['date']})")
            send_vaccination_reminder(
                o['user_email'],
                o['pet_name'],
                o['name'],
                o['date'],
                is_overdue=True
            )
            
        db.close()
        print("✅ Daily notification check completed.")
        
    except Exception as e:
        print(f"❌ Error in daily check: {e}")

if __name__ == "__main__":
    check_and_notify()
