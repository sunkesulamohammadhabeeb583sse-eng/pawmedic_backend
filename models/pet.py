import base64
from models.db import get_db, commit_db


class Pet:
    """Pet model for database operations."""

    @staticmethod
    def create(user_id, name, breed, age, weight, gender, pet_image=None, dob=None):
        """Create a new pet."""
        cursor = get_db()
        try:
            # Note: max_allowed_packet has been increased GLOBALLY via configuration
            cursor.execute(
                """INSERT INTO pets (user_id, name, breed, age, gender, weight, pet_image, dob)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (user_id, name, breed, age, gender, weight, pet_image, dob)
            )
            commit_db()
            last_id = cursor.lastrowid
            return last_id
        except Exception as e:
            print(f"Error creating pet: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()

    @staticmethod
    def find_by_user(user_id):
        """Get all pets for a user."""
        cursor = get_db()
        cursor.execute("SELECT * FROM pets WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
        rows = cursor.fetchall()
        return [Pet._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(pet_id):
        """Find a pet by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM pets WHERE id = %s", (pet_id,))
        row = cursor.fetchone()
        return Pet._row_to_dict(row) if row else None

    @staticmethod
    def update(pet_id, name, breed, age, weight, gender, dob=None):
        """Update pet details."""
        cursor = get_db()
        cursor.execute(
            """UPDATE pets SET name = %s, breed = %s, age = %s, 
               weight = %s, gender = %s, dob = %s WHERE id = %s""",
            (name, breed, age, weight, gender, dob, pet_id)
        )
        commit_db()

    @staticmethod
    def update_approval_status(pet_id, status):
        """Update pet approval status."""
        cursor = get_db()
        cursor.execute(
            "UPDATE pets SET approval_status = %s WHERE id = %s",
            (status, pet_id)
        )
        commit_db()

    @staticmethod
    def delete(pet_id):
        """Delete a pet by ID."""
        cursor = get_db()
        cursor.execute("DELETE FROM pets WHERE id = %s", (pet_id,))
        commit_db()

    @staticmethod
    def delete_all_by_user(user_id):
        """Delete all pets for a user."""
        cursor = get_db()
        cursor.execute("DELETE FROM pets WHERE user_id = %s", (user_id,))
        commit_db()

    @staticmethod
    def _row_to_dict(row):
        """Convert a database row to a dictionary with base64 image."""
        if not row:
            return None
            
        image_data = row[8]
        if image_data and isinstance(image_data, (bytes, bytearray)):
            image_data = base64.b64encode(image_data).decode('utf-8')

        return {
            'id': row[0],
            'user_id': row[1],
            'name': row[2],
            'breed': row[3],
            'age': row[4],
            'dob': str(row[5]) if row[5] else None,
            'gender': row[6],
            'weight': row[7],
            'pet_image': image_data,
            'approval_status': row[9],
            'created_at': str(row[10]) if row[10] else None,
            'updated_at': str(row[11]) if row[11] else None
        }
