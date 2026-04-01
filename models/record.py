from models.db import get_db, commit_db


class DailyCareRecord:
    """Daily care record model for database operations."""

    @staticmethod
    def create(user_id, pet_id, feeding_time, water_given, cleaning_done, medicine_given, record_date):
        """Create a new daily care record."""
        cursor = get_db()
        cursor.execute(
            """INSERT INTO daily_care_records 
               (user_id, pet_id, feeding_time, water_given, cleaning_done, medicine_given, record_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (user_id, pet_id, feeding_time, water_given, cleaning_done, medicine_given, record_date)
        )
        commit_db()
        return cursor.lastrowid

    @staticmethod
    def find_by_user(user_id):
        """Get all daily care records for a user, newest first."""
        cursor = get_db()
        cursor.execute(
            "SELECT * FROM daily_care_records WHERE user_id = %s ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [DailyCareRecord._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(record_id):
        """Find a daily care record by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM daily_care_records WHERE id = %s", (record_id,))
        row = cursor.fetchone()
        return DailyCareRecord._row_to_dict(row) if row else None

    @staticmethod
    def delete(record_id):
        """Delete a daily care record."""
        cursor = get_db()
        cursor.execute("DELETE FROM daily_care_records WHERE id = %s", (record_id,))
        commit_db()

    @staticmethod
    def _row_to_dict(row):
        """Convert a database row to a dictionary."""
        if not row:
            return None
        return {
            'id': row[0],
            'user_id': row[1],
            'pet_id': row[2],
            'feeding_time': row[3],
            'water_given': bool(row[4]),
            'cleaning_done': bool(row[5]),
            'medicine_given': bool(row[6]),
            'record_date': str(row[7]) if row[7] else None,
            'created_at': str(row[8]) if row[8] else None
        }


class ActivityRecord:
    """Activity & behaviour record model for database operations."""

    @staticmethod
    def create(user_id, pet_id, activity_level, walking_time, resting_time, behaviour_status, notes, record_date):
        """Create a new activity record."""
        cursor = get_db()
        cursor.execute(
            """INSERT INTO activity_records 
               (user_id, pet_id, activity_level, walking_time, resting_time, 
                behaviour_status, notes, record_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (user_id, pet_id, activity_level, walking_time, resting_time,
             behaviour_status, notes, record_date)
        )
        commit_db()
        return cursor.lastrowid

    @staticmethod
    def find_by_user(user_id):
        """Get all activity records for a user, newest first."""
        cursor = get_db()
        cursor.execute(
            "SELECT * FROM activity_records WHERE user_id = %s ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [ActivityRecord._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(record_id):
        """Find an activity record by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM activity_records WHERE id = %s", (record_id,))
        row = cursor.fetchone()
        return ActivityRecord._row_to_dict(row) if row else None

    @staticmethod
    def delete(record_id):
        """Delete an activity record."""
        cursor = get_db()
        cursor.execute("DELETE FROM activity_records WHERE id = %s", (record_id,))
        commit_db()

    @staticmethod
    def _row_to_dict(row):
        """Convert a database row to a dictionary."""
        if not row:
            return None
        return {
            'id': row[0],
            'user_id': row[1],
            'pet_id': row[2],
            'activity_level': row[3],
            'walking_time': row[4],
            'resting_time': row[5],
            'behaviour_status': row[6],
            'notes': row[7],
            'record_date': str(row[8]) if row[8] else None,
            'created_at': str(row[9]) if row[9] else None
        }
