from models.db import get_db, commit_db


class Weight:
    """Weight entry model for database operations."""

    @staticmethod
    def create(pet_id, user_id, weight, date):
        """Create a new weight entry."""
        cursor = get_db()
        cursor.execute(
            """INSERT INTO weight_entries (pet_id, user_id, weight, date)
               VALUES (%s, %s, %s, %s)""",
            (pet_id, user_id, weight, date)
        )
        commit_db()
        return cursor.lastrowid

    @staticmethod
    def find_by_pet(pet_id):
        """Get all weight entries for a pet, newest first."""
        cursor = get_db()
        cursor.execute(
            "SELECT * FROM weight_entries WHERE pet_id = %s ORDER BY created_at DESC",
            (pet_id,)
        )
        rows = cursor.fetchall()
        return [Weight._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(entry_id):
        """Find a weight entry by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM weight_entries WHERE id = %s", (entry_id,))
        row = cursor.fetchone()
        return Weight._row_to_dict(row) if row else None

    @staticmethod
    def update(entry_id, weight, date):
        """Update a weight entry."""
        cursor = get_db()
        cursor.execute(
            "UPDATE weight_entries SET weight = %s, date = %s WHERE id = %s",
            (weight, date, entry_id)
        )
        commit_db()

    @staticmethod
    def delete(entry_id):
        """Delete a weight entry."""
        cursor = get_db()
        cursor.execute("DELETE FROM weight_entries WHERE id = %s", (entry_id,))
        commit_db()

    @staticmethod
    def _row_to_dict(row):
        """Convert a database row to a dictionary."""
        if not row:
            return None
        return {
            'id': row[0],
            'pet_id': row[1],
            'user_id': row[2],
            'weight': float(row[3]),
            'date': row[4],
            'created_at': str(row[5]) if row[5] else None
        }
