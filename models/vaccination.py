from models.db import get_db, commit_db


class Vaccination:
    """Vaccination entry model for database operations."""

    @staticmethod
    def create(pet_id, user_id, name, date, status, clinic_vet, pet_name, overdue_days=0, 
               veterinarian=None, clinic=None, batch_number=None, notes=None, next_due_date=None):
        """Create a new vaccination entry."""
        cursor = get_db()
        cursor.execute(
            """INSERT INTO vaccination_entries 
               (pet_id, user_id, name, date, status, clinic_vet, pet_name, overdue_days,
                veterinarian, clinic, batch_number, notes, next_due_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (pet_id, user_id, name, date, status, clinic_vet, pet_name, overdue_days,
             veterinarian, clinic, batch_number, notes, next_due_date)
        )
        commit_db()
        return cursor.lastrowid

    @staticmethod
    def find_by_pet(pet_id):
        """Get all vaccination entries for a pet."""
        cursor = get_db()
        cursor.execute(
            "SELECT * FROM vaccination_entries WHERE pet_id = %s ORDER BY created_at DESC",
            (pet_id,)
        )
        rows = cursor.fetchall()
        return [Vaccination._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(entry_id):
        """Find a vaccination entry by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM vaccination_entries WHERE id = %s", (entry_id,))
        row = cursor.fetchone()
        return Vaccination._row_to_dict(row) if row else None

    @staticmethod
    def find_alerts(user_id):
        """Find vaccination alerts (overdue or due within 2 days)."""
        cursor = get_db()
        # Find all 'upcoming' vaccinations for the user
        cursor.execute(
            """SELECT * FROM vaccination_entries 
               WHERE user_id = %s AND status = 'upcoming' 
               ORDER BY date ASC""",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [Vaccination._row_to_dict(row) for row in rows]

    @staticmethod
    def update(entry_id, name, date, status, clinic_vet, pet_name, overdue_days=0,
               veterinarian=None, clinic=None, batch_number=None, notes=None, next_due_date=None):
        """Update a vaccination entry."""
        cursor = get_db()
        cursor.execute(
            """UPDATE vaccination_entries 
               SET name = %s, date = %s, status = %s, clinic_vet = %s, 
                   pet_name = %s, overdue_days = %s, veterinarian = %s,
                   clinic = %s, batch_number = %s, notes = %s, next_due_date = %s
               WHERE id = %s""",
            (name, date, status, clinic_vet, pet_name, overdue_days, 
             veterinarian, clinic, batch_number, notes, next_due_date, entry_id)
        )
        commit_db()

    @staticmethod
    def delete(entry_id):
        """Delete a vaccination entry."""
        cursor = get_db()
        cursor.execute("DELETE FROM vaccination_entries WHERE id = %s", (entry_id,))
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
            'name': row[3],
            'date': str(row[4]) if row[4] else None,
            'status': row[5],
            'clinic_vet': row[6],
            'pet_name': row[7],
            'overdue_days': row[8],
            'created_at': str(row[9]) if row[9] else None,
            'updated_at': str(row[10]) if row[10] else None,
            'veterinarian': row[11],
            'clinic': row[12],
            'batch_number': row[13],
            'notes': row[14],
            'next_due_date': str(row[15]) if row[15] else None
        }
