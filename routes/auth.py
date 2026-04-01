import datetime
from flask import Blueprint, request, jsonify
from models.user import User
from models.db import get_db, commit_db
from utils.auth_middleware import generate_token, token_required
from utils.helpers import generate_otp, format_response, validate_email, validate_required_fields

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


# ─────────────────────────────────────────────
# POST /api/auth/register
# ─────────────────────────────────────────────
@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user."""
    data = request.get_json()

    # Validate required fields
    missing = validate_required_fields(data, ['full_name', 'email', 'password'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    full_name = data['full_name'].strip()
    email = data['email'].strip().lower()
    password = data['password']
    phone = data.get('phone', '').strip()

    # Validate email format
    if not validate_email(email):
        return format_response('error', 'Invalid email format', status_code=400)

    # Validate phone format (10 digits) if provided
    if phone and not (phone.isdigit() and len(phone) == 10):
        return format_response('error', 'Phone number must be exactly 10 digits', status_code=400)

    # Check if user already exists
    existing = User.find_by_email(email)
    if existing:
        return format_response('error', 'Email already registered', status_code=409)

    # Validate password strength
    if len(password) < 8:
        return format_response('error', 'Password must be at least 8 characters', status_code=400)

    # Create user
    user_id = User.create(full_name, email, password, mobile=phone)
    token = generate_token(user_id)
    user = User.find_by_id(user_id)

    return format_response('success', 'Registration successful', {
        'token': token,
        'user': User.to_public(user)
    }, 201)


# ─────────────────────────────────────────────
# POST /api/auth/login
# ─────────────────────────────────────────────
@auth_bp.route('/login', methods=['POST'])
def login():
    """Login with email and password."""
    data = request.get_json()

    missing = validate_required_fields(data, ['email', 'password'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    email = data['email'].strip().lower()
    password = data['password']

    # Find user
    user = User.find_by_email(email)
    if not user:
        return format_response('error', 'Invalid email or password', status_code=401)

    # Verify password
    if not User.verify_password(user['password_hash'], password):
        return format_response('error', 'Invalid email or password', status_code=401)

    # Generate token
    token = generate_token(user['id'])

    return format_response('success', 'Login successful', {
        'token': token,
        'user': User.to_public(user)
    })


# ─────────────────────────────────────────────
# POST /api/auth/forgot-password
# ─────────────────────────────────────────────
@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Send OTP for password reset."""
    data = request.get_json()

    if not data or not data.get('email'):
        return format_response('error', 'Email is required', status_code=400)

    email = data['email'].strip().lower()
    user = User.find_by_email(email)

    if not user:
        return format_response('error', 'No account found with this email', status_code=404)

    # Store request locally for reset-password authorization
    cursor = get_db()
    cursor.execute(
        """INSERT INTO otp_codes (user_id, otp_code, email, expires_at)
           VALUES (%s, %s, %s, DATE_ADD(UTC_TIMESTAMP(), INTERVAL 10 MINUTE))""",
        (user['id'], "REMOTE", email)
    )
    commit_db()

    # Generate local OTP
    from utils.helpers import generate_otp
    otp = generate_otp()

    # Store in DB
    cursor = get_db()
    cursor.execute(
        """INSERT INTO otp_codes (user_id, otp_code, email, expires_at)
           VALUES (%s, %s, %s, DATE_ADD(UTC_TIMESTAMP(), INTERVAL 10 MINUTE))""",
        (user['id'], otp, email)
    )
    commit_db()

    # Send Email
    from utils.notifier import send_otp_email
    if send_otp_email(email, otp):
        return format_response('success', f'OTP sent to {email}')
    else:
        return format_response('error', 'Failed to send OTP email', status_code=500)


# ─────────────────────────────────────────────
# POST /api/auth/verify-otp
# ─────────────────────────────────────────────
@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    """Verify the OTP code."""
    data = request.get_json()

    missing = validate_required_fields(data, ['email', 'otp'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    email = data['email'].strip().lower()
    otp = data['otp'].strip()

    # 1. Verify locally
    cursor = get_db()
    cursor.execute(
        """SELECT * FROM otp_codes 
           WHERE email = %s AND otp_code = %s AND is_verified = 0 
           AND expires_at > UTC_TIMESTAMP()
           ORDER BY created_at DESC LIMIT 1""",
        (email, otp)
    )
    code_entry = cursor.fetchone()
    
    if not code_entry:
        return format_response('error', 'Invalid or expired OTP', status_code=400)

    # 2. Update local DB to allow reset-password step
    cursor = get_db()
    cursor.execute(
        """UPDATE otp_codes SET is_verified = 1 
           WHERE email = %s AND is_verified = 0 AND otp_code = 'REMOTE'
           ORDER BY created_at DESC LIMIT 1""",
        (email,)
    )
    commit_db()

    return format_response('success', 'OTP verified successfully', {
        'email': email,
        'verified': True
    })


# ─────────────────────────────────────────────
# POST /api/auth/reset-password
# ─────────────────────────────────────────────
@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password after OTP verification."""
    data = request.get_json()

    missing = validate_required_fields(data, ['email', 'new_password'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    email = data['email'].strip().lower()
    new_password = data['new_password']

    if len(new_password) < 8:
        return format_response('error', 'Password must be at least 8 characters', status_code=400)

    # Check if OTP was verified
    cursor = get_db()
    cursor.execute(
        """SELECT * FROM otp_codes 
           WHERE email = %s AND is_verified = 1 AND otp_code = 'REMOTE'
           ORDER BY created_at DESC LIMIT 1""",
        (email,)
    )
    verified_otp = cursor.fetchone()

    if not verified_otp:
        return format_response('error', 'Please verify OTP first', status_code=400)

    # Update password
    user = User.find_by_email(email)
    if user:
        User.update_password(user['id'], new_password)

        # Clean up used OTP records
        cursor.execute("DELETE FROM otp_codes WHERE email = %s", (email,))
        commit_db()

        return format_response('success', 'Password reset successful')

    return format_response('error', 'User not found', status_code=404)


# ─────────────────────────────────────────────
# POST /api/auth/logout
# ─────────────────────────────────────────────
@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user_id):
    """Logout the user (client should discard the token)."""
    return format_response('success', 'Logged out successfully')
