import base64
from models.db import get_db, commit_db


class Scan:
    """Scan report model for database operations."""

    @staticmethod
    def create(user_id, pet_id, scan_title, confidence, severity, symptoms, scan_image=None, description=None, treatment=None, prevention=None, analysis_json=None):
        """Create a new scan report."""
        cursor = get_db()
        try:
            # Note: max_allowed_packet has been increased GLOBALLY via configuration
            cursor.execute(
                """INSERT INTO scan_reports 
                   (user_id, pet_id, scan_title, confidence, severity, symptoms, scan_image, description, treatment, prevention, analysis_json)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (user_id, pet_id, scan_title, confidence, severity, symptoms, scan_image, description, treatment, prevention, analysis_json)
            )
            commit_db()
            last_id = cursor.lastrowid
            return last_id
        except Exception as e:
            # In case of error, we want to know what happened
            print(f"Error creating scan: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()

    @staticmethod
    def find_by_user(user_id):
        """Get all scan reports for a user, newest first."""
        cursor = get_db()
        cursor.execute(
            "SELECT * FROM scan_reports WHERE user_id = %s ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [Scan._row_to_dict(row) for row in rows]

    @staticmethod
    def find_by_id(report_id):
        """Find a scan report by ID."""
        cursor = get_db()
        cursor.execute("SELECT * FROM scan_reports WHERE id = %s", (report_id,))
        row = cursor.fetchone()
        return Scan._row_to_dict(row) if row else None

    @staticmethod
    def delete(report_id):
        """Delete a scan report."""
        cursor = get_db()
        cursor.execute("DELETE FROM scan_reports WHERE id = %s", (report_id,))
        commit_db()

    @staticmethod
    def _row_to_dict(row):
        """Convert a database row to a dictionary with base64 image."""
        if not row:
            return None
            
        image_data = row[7]
        # Encoding BLOB to base64 for JSON response
        if image_data and isinstance(image_data, (bytes, bytearray)):
            image_data = base64.b64encode(image_data).decode('utf-8')

        return {
            'id': row[0],
            'user_id': row[1],
            'pet_id': row[2],
            'scan_title': row[3],
            'confidence': row[4],
            'severity': row[5],
            'symptoms': row[6],
            'scan_image': image_data,
            'scan_date': str(row[8]) if row[8] else None,
            'created_at': str(row[9]) if row[9] else None,
            'description': row[10],
            'treatment': row[11],
            'prevention': row[12],
            'analysis_json': row[13] if len(row) > 13 else None
        }
