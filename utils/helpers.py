import requests
import random
import string
from flask import current_app




def generate_otp(length=6):
    """Generate a random numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))


def format_response(status, message, data=None, status_code=200):
    """Standardized API response format."""
    response = {
        'status': status,
        'message': message,
    }
    if data is not None:
        response['data'] = data
    return response, status_code


def validate_email(email):
    """Basic email validation."""
    if not email or '@' not in email:
        return False
    return True


def validate_required_fields(data, fields):
    """Validate that all required fields are present and non-empty."""
    missing = []
    for field in fields:
        if field not in data or not str(data[field]).strip():
            missing.append(field)
    return missing
