import bcrypt
import base64
from models.db import get_db, commit_db


class User:
    """User model for database operations."""

    @staticmethod
    def create(full_name, email, password, age=None, gender=None, mobile=None):
        """Create a new user with hashed password."""
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor = get_db()
        cursor.execute(
            """INSERT INTO users (full_name, email, password_hash, age, gender, mobile)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (full_name, email, password_hash, age, gender, mobile)
        )
        commit_db()
        return cursor.lastrowid

    @staticmethod
    def find_by_email(email):
        """Find a user by email address."""
        cursor = get_db()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        row = cursor.fetchone()
        if row:
            image_data = row[7]
            if image_data and isinstance(image_data, (bytes, bytearray)):
                image_data = base64.b64encode(image_data).decode('utf-8')
            return {
                'id': row[0],
                'full_name': row[1],
                'email': row[2],
                'password_hash': row[3],
                'age': row[4],
                'gender': row[5],
                'mobile': row[6],
                'profile_image': image_data,
                'created_at': str(row[8]) if row[8] else None,
                'updated_at': str(row[9]) if row[9] else None
            }
        return None

    @staticmethod
    def find_by_id(user_id):
        """Find a user by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        row = cursor.fetchone()
        if row:
            image_data = row[7]
            if image_data and isinstance(image_data, (bytes, bytearray)):
                image_data = base64.b64encode(image_data).decode('utf-8')
            return {
                'id': row[0],
                'full_name': row[1],
                'email': row[2],
                'password_hash': row[3],
                'age': row[4],
                'gender': row[5],
                'mobile': row[6],
                'profile_image': image_data,
                'created_at': str(row[8]) if row[8] else None,
                'updated_at': str(row[9]) if row[9] else None
            }
        return None

    @staticmethod
    def update_profile(user_id, full_name, age, gender, mobile, email, profile_image=None):
        """Update user profile details including image."""
        cursor = get_db()
        try:
            # Note: max_allowed_packet has been increased GLOBALLY via configuration
            if profile_image:
                cursor.execute(
                    """UPDATE users SET full_name = %s, age = %s, gender = %s, 
                       mobile = %s, email = %s, profile_image = %s WHERE id = %s""",
                    (full_name, age, gender, mobile, email, profile_image, user_id)
                )
            else:
                cursor.execute(
                    """UPDATE users SET full_name = %s, age = %s, gender = %s, 
                       mobile = %s, email = %s WHERE id = %s""",
                    (full_name, age, gender, mobile, email, user_id)
                )
            commit_db()
        except Exception as e:
            print(f"Error updating user profile: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()

    @staticmethod
    def update_password(user_id, new_password):
        """Update user password."""
        password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor = get_db()
        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (password_hash, user_id)
        )
        commit_db()

    @staticmethod
    def verify_password(stored_hash, password):
        """Verify a password against the stored hash."""
        return bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8'))

    @staticmethod
    def to_public(user):
        """Return user data without sensitive fields."""
        if not user:
            return None
        return {
            'id': user['id'],
            'full_name': user['full_name'],
            'email': user['email'],
            'age': user['age'],
            'gender': user['gender'],
            'mobile': user['mobile'],
            'profile_image': user['profile_image'],
            'created_at': user['created_at'],
            'updated_at': user['updated_at']
        }
