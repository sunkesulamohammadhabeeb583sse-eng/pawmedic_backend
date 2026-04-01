import base64
from flask import Blueprint, request
from models.user import User
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields

users_bp = Blueprint('users', __name__, url_prefix='/api/users')

# ─────────────────────────────────────────────
# GET /api/users/profile
# ─────────────────────────────────────────────
@users_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user_id):
    """Get the current user's profile."""
    user = User.find_by_id(current_user_id)
    if not user:
        return format_response('error', 'User not found', status_code=404)

    return format_response('success', 'Profile retrieved', User.to_public(user))

# ─────────────────────────────────────────────
# PUT /api/users/profile
# ─────────────────────────────────────────────
@users_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user_id):
    """Update the current user's profile including image."""
    data = request.get_json()

    missing = validate_required_fields(data, ['full_name', 'email'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    full_name = data['full_name'].strip()
    age = data.get('age', '').strip()
    gender = data.get('gender', '').strip()
    mobile = data.get('mobile', '').strip()
    email = data['email'].strip().lower()

    profile_image = data.get('profile_image')
    if profile_image:
        try:
            if ',' in profile_image:
                profile_image = profile_image.split(',')[1]
            profile_image = base64.b64decode(profile_image)
        except Exception:
            profile_image = None

    # Check if email is being changed and already taken
    user = User.find_by_id(current_user_id)
    if email != user['email']:
        existing = User.find_by_email(email)
        if existing:
            return format_response('error', 'Email already in use', status_code=409)

    User.update_profile(current_user_id, full_name, age, gender, mobile, email, profile_image)
    updated_user = User.find_by_id(current_user_id)

    return format_response('success', 'Profile updated successfully', User.to_public(updated_user))
